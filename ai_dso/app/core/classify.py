# app/core/classifier.py
"""Logique de classification des DSO via Ollama."""
import json
import re
from datetime import datetime

def _message_erreur(e) -> str:
    """Traduit les erreurs techniques en message exploitable par l'utilisateur."""
    txt = str(e)
    if "Connection" in txt or "connect" in txt.lower():
        return ("Moteur de langage local injoignable. Lancer 'ollama serve' "
                "puis reessayer. La V1 en depend entierement.")
    return txt



from app.core.llm_client     import client
from app.core.prompt_builder import PROMPT_SYSTEME, build_user_message
from config                  import Config

# Types et sous-types valides
TYPES_DSO = {
    "CHANGEMENT_CAPTATION": [
        "SAT_TO_SAT", "SAT_TO_IP", "SAT_TO_GCXN",
        "IP_TO_IP",   "GCXN_TO_IP",
    ],
    "CREATE1_NEW_G": [
        "IPTV_SIMPLE", "ACQ_IP", "ACQ_GCXN", "ACQ_SAT",
    ],
    "CREATE2_EXISTING_G": [
        "IPTV_SIMPLE", "ACQ_SANS_REUSE",
        "ACQ_IP",      "ACQ_GCXN", "ACQ_SAT",
    ],
    "STOP1_END_G":     ["DEFAULT"],
    "STOP2_G_REMAINS": ["STOP_ACQ_IP", "STOP_ACQ_GCXN", "STOP_ACQ_SAT"],
    "RENAME":          ["DEFAULT"],
    "AUTRE":           ["NON_CLASSIFIABLE"],
}

MAX_TENTATIVES = 2  # 1 essai + 1 retry si JSON invalide


def _normaliser_code(valeur) -> str:
    """Normalise un code renvoyé par le LLM (casse, espaces, tirets)."""
    if not valeur:
        return ""
    return re.sub(r"[\s\-]+", "_", str(valeur).strip().upper())


def _extraire_json(texte: str) -> str:
    texte = texte.strip()

    if "```" in texte:
        for bloc in texte.split("```")[1:]:
            candidat = bloc[4:].strip() if bloc.lower().startswith("json") else bloc.strip()
            if candidat.startswith("{"):
                texte = candidat
                break

    if not texte.startswith("{"):
        debut, fin = texte.find("{"), texte.rfind("}")
        if debut != -1 and fin != -1 and fin > debut:
            texte = texte[debut:fin + 1]

    return texte.strip()


def _nettoyer_resultat(resultat: dict) -> dict:

    for champ in ("source_actuelle", "source_future"):
        valeur = resultat.get(champ)
        if valeur is None or valeur == "":
            resultat[champ] = None
        elif isinstance(valeur, dict):
            resultat[champ] = " | ".join(
                f"{k}: {v}" for k, v in valeur.items()
            )
        elif isinstance(valeur, list):
            resultat[champ] = " | ".join(str(i) for i in valeur)
        else:
            resultat[champ] = str(valeur)

    try:
        resultat["confiance"] = int(resultat.get("confiance", 0))
    except (ValueError, TypeError):
        resultat["confiance"] = 0

    if not isinstance(resultat.get("complexite"), str):
        resultat["complexite"] = "SIMPLE"

    if not isinstance(resultat.get("raison"), str):
        resultat["raison"] = str(resultat.get("raison", ""))

    programmes = resultat.get("programmes", [])
    if not isinstance(programmes, list):
        programmes = []

    programmes_propres = []
    for p in programmes:
        if not isinstance(p, dict):
            continue
        programmes_propres.append({
            "nom"      : str(p.get("nom", "INCONNU")),
            "variantes": p.get("variantes", [])
                         if isinstance(p.get("variantes"), list)
                         else [],
            "confiance": int(p.get("confiance", 0)),
        })
    resultat["programmes"] = programmes_propres

    return resultat


def _appeler_llm(messages: list) -> tuple[str, float]:
    debut = datetime.now()
    reponse = client.chat.completions.create(
        model=Config.MODELE,
        messages=messages,
        temperature=Config.TEMPERATURE,
        max_tokens=700,
    )
    duree = (datetime.now() - debut).total_seconds()
    return reponse.choices[0].message.content.strip(), duree


def classifier_dso(
    titre: str,
    description: str = "",
    commentaire: str = "",
) -> dict:
    """Classifie une DSO via Ollama."""
    message_user = build_user_message(titre, description, commentaire)
    messages = [
        {"role": "system", "content": PROMPT_SYSTEME},
        {"role": "user",   "content": message_user},
    ]

    resultat, duree, derniere_erreur = None, 0.0, None

    for _ in range(MAX_TENTATIVES):
        try:
            contenu, duree = _appeler_llm(messages)
            resultat = json.loads(_extraire_json(contenu))
            break
        except json.JSONDecodeError as e:
            derniere_erreur = f"Réponse LLM non parsable en JSON : {e}"
            messages = [
                {"role": "system", "content": PROMPT_SYSTEME},
                {"role": "user", "content": (
                    message_user +
                    "\n\nRappel : réponds UNIQUEMENT avec un objet JSON valide, "
                    "sans texte avant/après, sans bloc markdown."
                )},
            ]
        except Exception as e:
            return _erreur(_message_erreur(e))

    if resultat is None:
        return _erreur(derniere_erreur or "Échec de classification après plusieurs tentatives")

    type_normalise = _normaliser_code(resultat.get("type_dso"))
    if type_normalise in TYPES_DSO:
        resultat["type_dso"] = type_normalise
    else:
        type_original = resultat.get("type_dso")
        resultat["type_dso"]  = "AUTRE"
        resultat["sous_type"] = "NON_CLASSIFIABLE"
        resultat["confiance"] = 0
        resultat["raison"] = (
            f"Type DSO renvoyé par l'IA non reconnu ('{type_original}') "
            "- classé en AUTRE par sécurité."
        )

    # Cohérence sous_type <-> type_dso
    sous_types_valides  = TYPES_DSO[resultat["type_dso"]]
    sous_type_normalise = _normaliser_code(resultat.get("sous_type"))
    if sous_type_normalise in sous_types_valides:
        resultat["sous_type"] = sous_type_normalise
    elif sous_types_valides:
        sous_type_original    = resultat.get("sous_type") or "(vide)"
        resultat["sous_type"] = sous_types_valides[0]
        resultat["confiance"] = min(int(resultat.get("confiance") or 0), 40)
        resultat["raison"] = (
            f"{resultat.get('raison', '')} "
            f"[sous-type IA non reconnu ('{sous_type_original}'), repli sur "
            f"{sous_types_valides[0]} - à valider manuellement]"
        ).strip()

    resultat.setdefault("programmes",      [])
    resultat.setdefault("source_actuelle", None)
    resultat.setdefault("source_future",   None)
    resultat.setdefault("complexite",      "SIMPLE")
    resultat.setdefault("raison",          "")
    resultat["duree_sec"] = round(duree, 2)

    return _nettoyer_resultat(resultat)


def _erreur(message: str) -> dict:
    """Retourne un dict d'erreur standardisé."""
    return {
        "type_dso"       : "ERREUR",
        "sous_type"      : "",
        "confiance"      : 0,
        "complexite"     : "",
        "raison"         : message,
        "programmes"     : [],
        "source_actuelle": None,
        "source_future"  : None,
        "duree_sec"      : 0,
        "erreur"         : message,
    }
