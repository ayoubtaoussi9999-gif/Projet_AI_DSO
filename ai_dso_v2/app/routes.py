# app/routes.py
"""Routes Flask - Classification des DSO (V2)."""
import time

from flask import Blueprint, request, jsonify, render_template

from datetime import datetime, timezone

from app import models
from app.database import SessionLocal
from app.core.classify_ml import classifier_dso_ml, evaluer_complexite, TYPES_DSO_V2
from app.core.extraction_llm import extraire_programmes
from app.core.programme_matcher import programme_matcher
from app.core.ot_resolver import ot_resolver

bp = Blueprint("dso", __name__)


@bp.route("/", methods=["GET"])
@bp.route("/web/classify", methods=["GET"])
def index():
    return render_template("classify.html")


@bp.route("/api/dso/classifier", methods=["POST"])
def classifier():
    payload     = request.get_json(force=True) or {}
    titre       = payload.get("titre", "")
    description = payload.get("description", "")
    commentaire = payload.get("commentaire", "")

    debut = time.time()

    resultat = classifier_dso_ml(titre, description, commentaire)

    resultat["programmes"]      = extraire_programmes(titre, description, commentaire)
    resultat["source_actuelle"] = None
    resultat["source_future"]  = None

    resultat = programme_matcher.enrichir_programmes(resultat)

    db = SessionLocal()
    try:
        sous_cas_info = ot_resolver.get_sous_cas_info(db, resultat.get("sous_type", ""))
        ots = ot_resolver.get_ots(db, resultat.get("type_dso", ""), resultat.get("sous_type", ""))
    finally:
        db.close()

    resultat["sous_cas"] = sous_cas_info
    resultat["ots"]      = ots
    resultat["nb_ots"]   = len(ots)
    if not ots:
        resultat["message_ots"] = (
            "Aucun ordre de travail n'est encore decrit pour ce cas dans le referentiel. "
            "Seul le cas K1 est instruit a ce jour."
        )

    resultat["complexite"] = evaluer_complexite(len(resultat.get("programmes", [])))

    resultat["duree_sec"]  = round(time.time() - debut, 2)
    resultat["source_llm"] = "mistral (extraction F1) + modèle supervisé (classification F2)"

    # et alimenter un futur réentraînement.
    resultat["log_id"] = _journaliser(titre, description, commentaire, resultat)

    return jsonify(resultat)


def _journaliser(titre, description, commentaire, resultat):
    """Enregistre la prédiction."""
    db = SessionLocal()
    try:
        entree = models.LogPrediction(
            horodatage        = datetime.now(timezone.utc),
            titre             = titre,
            description       = description,
            commentaire       = commentaire,
            cas_predit        = resultat.get("cas_predit_v2"),
            type_dso_predit   = resultat.get("type_dso"),
            confiance         = resultat.get("confiance"),
            complexite        = resultat.get("complexite"),
            niveau_validation = resultat.get("niveau_validation"),
            nb_programmes     = len(resultat.get("programmes", [])),
            nb_ots            = resultat.get("nb_ots", 0),
            duree_sec         = int(round(resultat.get("duree_sec", 0))),
            corrige_par_humain = False,
        )
        db.add(entree)
        db.commit()
        return entree.id
    except Exception as e:
        db.rollback()
        print(f"[journalisation] Enregistrement impossible : {e}")
        return None
    finally:
        db.close()


@bp.route("/api/dso/corriger", methods=["POST"])
def corriger():
    """Enregistre la correction apportée par l'utilisateur à une prédiction."""
    payload = request.get_json(force=True) or {}
    log_id  = payload.get("log_id")
    if not log_id:
        return jsonify({"ok": False, "erreur": "log_id manquant"}), 400

    db = SessionLocal()
    try:
        entree = db.get(models.LogPrediction, int(log_id))
        if entree is None:
            return jsonify({"ok": False, "erreur": "prédiction introuvable"}), 404

        entree.cas_corrige        = payload.get("cas_corrige")
        entree.type_dso_corrige   = payload.get("type_dso_corrige")
        entree.sous_type_choisi   = payload.get("sous_type_choisi")
        entree.corrige_par_humain = bool(
            payload.get("type_dso_corrige")
            and payload.get("type_dso_corrige") != entree.type_dso_predit
        )
        entree.date_correction    = datetime.now(timezone.utc)
        db.commit()
        return jsonify({"ok": True, "corrige_par_humain": entree.corrige_par_humain})
    finally:
        db.close()


@bp.route("/api/dso/statistiques", methods=["GET"])
def statistiques():
    """Indicateurs d'exploitation calculés depuis le journal des prédictions."""
    db = SessionLocal()
    try:
        total = db.query(models.LogPrediction).count()
        if total == 0:
            return jsonify({"total": 0, "message": "Aucune prédiction journalisée."})

        corrigees = (
            db.query(models.LogPrediction)
            .filter(models.LogPrediction.corrige_par_humain == True)  # noqa: E712
            .count()
        )
        validees = (
            db.query(models.LogPrediction)
            .filter(models.LogPrediction.date_correction.isnot(None))
            .count()
        )
        duree_moyenne = (
            db.query(models.LogPrediction)
            .with_entities(models.LogPrediction.duree_sec)
            .all()
        )
        durees = [d[0] for d in duree_moyenne if d[0] is not None]

        return jsonify({
            "total_predictions": total,
            "total_validees": validees,
            "total_corrigees": corrigees,
            "taux_acceptation_sans_correction": (
                round((validees - corrigees) / validees * 100, 1) if validees else None
            ),
            "duree_moyenne_sec": round(sum(durees) / len(durees), 2) if durees else None,
        })
    finally:
        db.close()


@bp.route("/api/dso/types", methods=["GET"])
def get_types():
    return jsonify(TYPES_DSO_V2)


@bp.route("/api/dso/sous_cas", methods=["GET"])
def get_sous_cas():
    type_dso  = request.args.get("type_dso", "")
    sous_type = request.args.get("sous_type", "")

    db = SessionLocal()
    try:
        sous_cas_info = ot_resolver.get_sous_cas_info(db, sous_type)
        ots = ot_resolver.get_ots(db, type_dso, sous_type)
    finally:
        db.close()

    return jsonify({"sous_cas": sous_cas_info, "ots": ots, "nb_ots": len(ots)})


@bp.route("/api/dso/match_programme", methods=["POST"])
def match_programme():
    payload = request.get_json(force=True) or {}
    nom = payload.get("nom", "")

    programme = {"nom": nom, "variantes": [], "confiance": 100}
    resultat  = programme_matcher.enrichir_programmes({"programmes": [programme]})
    return jsonify(resultat["programmes"][0])


@bp.route("/api/dso/search_services", methods=["GET"])
def search_services():
    q = request.args.get("q", "")
    return jsonify(programme_matcher.rechercher_services(q))
