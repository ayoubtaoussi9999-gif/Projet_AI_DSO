# app/core/extraction_llm.py
"""F1 - Extraction des noms de programmes via le modele de langage local."""
import json

from app.core.extraction_catalogue import extraire_par_catalogue
from app.core.llm_client import client
from config import Config

PROMPT_EXTRACTION = """Tu es un extracteur d'informations pour Globecast (diffusion TV/radio).

Ta seule tâche : identifier le ou les noms de chaîne/programme TV mentionnés
dans le texte d'une DSO (Demande de Service et d'Opération). Tu ne dois PAS
classifier la demande, seulement extraire les noms de chaînes.

Réponds UNIQUEMENT en JSON valide, sans texte avant ou après, au format :
{
  "programmes": [
    {"nom": "NOM CHAINE EN MAJUSCULES", "variantes": ["HD"], "confiance": 95}
  ]
}

Règles :
- "nom" : nom de la chaîne SANS les variantes de qualité (HD/SD/4K), en majuscules.
- "variantes" : liste des variantes mentionnées (HD, SD, 4K...), tableau vide si aucune.
- "confiance" : entier 0-100.
- Si plusieurs chaînes sont mentionnées (DSO collective), les lister toutes.
- Si aucune chaîne identifiable, retourne {"programmes": []}.
- JAMAIS de texte, commentaire ou markdown avant/après le JSON.
"""


def extraire_programmes(titre: str, description: str = "", commentaire: str = "") -> list[dict]:
    """Retourne la liste des programmes extraits (nom, variantes, confiance)."""
    message = f"TITRE : {titre}\nDESCRIPTION : {description}\nCOMMENTAIRE : {commentaire}"

    try:
        reponse = client.chat.completions.create(
            model=Config.MODELE,
            messages=[
                {"role": "system", "content": PROMPT_EXTRACTION},
                {"role": "user",   "content": message},
            ],
            temperature=Config.TEMPERATURE,
            max_tokens=300,
        )
        contenu = reponse.choices[0].message.content.strip()

        if "```" in contenu:
            contenu = contenu.split("```")[1]
            if contenu.startswith("json"):
                contenu = contenu[4:]
        contenu = contenu.strip()

        data = json.loads(contenu)
        programmes = data.get("programmes", [])
        if not isinstance(programmes, list):
            return []

        propre = []
        for p in programmes:
            if not isinstance(p, dict):
                continue
            confiance = p.get("confiance", 0)
            try:
                confiance = int(confiance)
            except (ValueError, TypeError):
                confiance = 0
            propre.append({
                "nom":       str(p.get("nom", "INCONNU")),
                "variantes": p.get("variantes", []) if isinstance(p.get("variantes"), list) else [],
                "confiance": confiance,
            })
        return propre

    except Exception as e:
        print(f"[extraction_llm] Moteur de langage indisponible ({e}), repli sur le catalogue")
        return extraire_par_catalogue(titre, description, commentaire)
