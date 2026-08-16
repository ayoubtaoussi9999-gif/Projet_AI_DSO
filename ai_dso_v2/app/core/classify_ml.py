# app/core/classify_ml.py
"""F2 - Classification de la DSO ("Cas") via le modèle supervisé entraîné (train."""
from pathlib import Path

import joblib

MODELS_DIR = Path(__file__).resolve().parents[2] / "models"

_vectorizer = joblib.load(MODELS_DIR / "tfidf_vectorizer.joblib")
_modele     = joblib.load(MODELS_DIR / "modele_final.joblib")

MAPPING_CAS_VERS_TYPE_DSO = {
    "Changement de captation": "K1",
    "Creation":                "K2",
    "Arrêt":                   "K4",
    "Renommage":               "K6",
    "Autre":                   "K1",
}

# périmètre K1-K6).
def charger_types_dso():
    """Lit les cas et sous-cas actifs du referentiel."""
    from app.database import SessionLocal
    from app import models

    db = SessionLocal()
    try:
        types = {}
        for cas in db.query(models.Cas).filter(models.Cas.actif == True).order_by(models.Cas.code):
            types[cas.code] = {
                "nom": cas.nom,
                "sous_types": [
                    {"code": sc.sous_type_code, "nom": sc.nom or sc.sous_type_code}
                    for sc in sorted(cas.sous_cas, key=lambda x: x.ordre or 0)
                    if sc.actif and sc.sous_type_code
                ],
            }
        return types
    except Exception as e:
        print(f"[classify_ml] Referentiel illisible : {e}")
        return {}
    finally:
        db.close()


TYPES_DSO_V2 = charger_types_dso()


# vérification attendu avant validation.
SEUIL_CONFIANCE_HAUTE = 90
SEUIL_CONFIANCE_MOYENNE = 70

NIVEAUX_VALIDATION = {
    "VALIDATION_LEGERE": "Confiance élevée : vérification rapide suffisante.",
    "VERIFICATION_HUMAINE": "Confiance moyenne : vérifier le cas et le sous-type avant validation.",
    "EXPERT_REQUIS": "Confiance faible : traitement manuel recommandé, avis expert requis.",
}


def niveau_validation(confiance: int) -> str:
    if confiance >= SEUIL_CONFIANCE_HAUTE:
        return "VALIDATION_LEGERE"
    if confiance >= SEUIL_CONFIANCE_MOYENNE:
        return "VERIFICATION_HUMAINE"
    return "EXPERT_REQUIS"


def evaluer_complexite(nb_programmes: int) -> str:
    if nb_programmes <= 1:
        return "SIMPLE"
    if nb_programmes <= 4:
        return "MOYENNE"
    return "COMPLEXE"


SEUIL_TERMES_RECONNUS = 3


def classifier_dso_ml(titre: str, description: str = "", commentaire: str = "") -> dict:
    texte = " ".join(t for t in [titre, description, commentaire] if t).strip()
    x = _vectorizer.transform([texte])
    termes_reconnus = int(x.nnz)

    cas_predit = str(_modele.predict(x)[0])

    confiance = 0
    if hasattr(_modele, "predict_proba"):
        probas  = _modele.predict_proba(x)[0]
        classes = list(_modele.classes_)
        if cas_predit in classes:
            confiance = round(float(probas[classes.index(cas_predit)]) * 100)

    # Sous ce seuil, le texte ne partage presque aucun terme avec le corpus
    # d'apprentissage : la prediction n'est pas exploitable.
    texte_exploitable = termes_reconnus >= SEUIL_TERMES_RECONNUS
    if not texte_exploitable:
        confiance = 0

    type_dso = MAPPING_CAS_VERS_TYPE_DSO.get(cas_predit, "AUTRE")
    niveau = niveau_validation(confiance)

    message = NIVEAUX_VALIDATION[niveau]
    if not texte_exploitable:
        message = (
            "Texte trop court ou vocabulaire inconnu du modele : "
            f"{termes_reconnus} terme(s) reconnu(s). La proposition n'est pas exploitable, "
            "traitement manuel requis."
        )

    return {
        "type_dso":  type_dso,
        "sous_type": "",
        "confiance": confiance,
        "termes_reconnus": termes_reconnus,
        "texte_exploitable": texte_exploitable,
        "niveau_validation": niveau,
        "message_validation": message,
        "complexite": "",
        "raison": (
            f"Modèle supervisé (entraîné sur 674 DSO annotées) : classe prédite "
            f"\"{cas_predit}\" -> proposé comme {type_dso}. "
            f"Sous-type à choisir manuellement (non annoté dans l'historique)."
        ),
        "cas_predit_v2": cas_predit,
    }
