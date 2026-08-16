"""Extraction de secours : recherche des noms de chaines directement dans le catalogue."""
import re

from app.core.cms_catalog import cms_catalog

VARIANTES = ["UHD", "4K", "HD+1", "HD", "SD"]


def _normaliser(texte: str) -> str:
    return re.sub(r"[^A-Z0-9 ]", " ", (texte or "").upper())


def extraire_par_catalogue(titre: str, description: str = "", commentaire: str = "") -> list[dict]:
    """Cherche dans le texte les noms de programmes connus du catalogue CMS.

    Utilise quand le moteur de langage local n'est pas joignable. Moins souple
    qu'un modele de langage : ne reconnait que les chaines deja au catalogue et
    ne rattrape pas les fautes de frappe.
    """
    cms_catalog._assurer_charge()
    texte = _normaliser(" ".join(t for t in [titre, description, commentaire] if t))
    texte_espace = f" {re.sub(r'  +', ' ', texte)} "

    # Noms de base du catalogue, sans les variantes de qualite, du plus long au plus court
    bases = set()
    for nom in cms_catalog.par_programme:
        base = nom.upper()
        for v in VARIANTES:
            base = re.sub(rf"\s+{re.escape(v)}$", "", base)
        if len(base) >= 3:
            bases.add(base.strip())

    trouves, deja_vus = [], set()
    for base in sorted(bases, key=len, reverse=True):
        if f" {base} " not in texte_espace:
            continue
        if any(base in v for v in deja_vus):
            continue

        # Variante de qualite mentionnee juste apres le nom
        variantes = []
        suite = texte_espace.split(f" {base} ", 1)[1] if f" {base} " in texte_espace else ""
        premier_mot = suite.strip().split(" ")[0] if suite.strip() else ""
        if premier_mot in VARIANTES:
            variantes = [premier_mot]

        trouves.append({"nom": base, "variantes": variantes, "confiance": 90})
        deja_vus.add(base)

    return trouves
