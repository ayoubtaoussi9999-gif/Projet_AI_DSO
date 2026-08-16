# preprocessing.py
"""Chargement et nettoyage de l'historique des 677 DSO annotées (V2 - thèse pro)."""
import re
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / "data" / "Historique_DSO.xlsx"

LABELS_HORS_PERIMETRE = {
    "Scrambling / Freescrambling / cryptage",
    "Mutualisation / autres clients",
    "Mutualisation / ByTel / autres clients",
    "Services retardés (time-shift DROM)",
}

# Les declinaisons IPTV et OTT relevent du sous-cas, pas du cas : elles sont
# choisies manuellement dans l'interface. Les distinguer ici creait quatre
# classes sans correspondance dans le referentiel metier.
LABELS_CREATION = {
    "Creation",
    "Creation IPTV",
    "Creation OTT",
    "Creation IPTV + OTT",
}


def nettoyer_texte(texte) -> str:
    """Retire les artefacts d'export Excel (_x000D_) et normalise les espaces."""
    if texte is None:
        return ""
    try:
        if pd.isna(texte):
            return ""
    except (TypeError, ValueError):
        pass
    texte = str(texte).replace("_x000D_", " ")
    texte = re.sub(r"\s+", " ", texte).strip()
    return texte


def nettoyer_label_cas(cas: str) -> str:
    """Normalise un label 'Cas' brut vers l'une des 5 classes cibles."""
    cas = cas.strip()
    if cas.lower() == "renommage":
        return "Renommage"
    if cas in LABELS_CREATION:
        return "Creation"
    if cas in LABELS_HORS_PERIMETRE:
        return "Autre"
    return cas


def charger_dataset() -> pd.DataFrame:
    df = pd.read_excel(DATA_PATH, sheet_name="Feuil1")
    df = df.rename(columns={
        "Reference":    "reference",
        "Titre DR":     "titre",
        "Description DR": "description",
        "Cas ":         "cas",
        "Comments":     "commentaire",
    })

    # Dédoublonnage par référence
    doublons = df[df.duplicated(subset="reference", keep=False)]
    conflits = (
        doublons.groupby("reference")["cas"]
        .nunique()
        .loc[lambda s: s > 1]
    )
    if len(conflits) > 0:
        print(f"[preprocessing] {len(conflits)} référence(s) avec label 'Cas' "
              f"en conflit (on garde la 1ère occurrence) : {list(conflits.index)}")
    df = df.drop_duplicates(subset="reference", keep="first")

    # Nettoyage texte + concaténation
    df["titre"]       = df["titre"].apply(nettoyer_texte)
    df["description"] = df["description"].apply(nettoyer_texte)
    df["commentaire"] = df["commentaire"].apply(nettoyer_texte)
    df["texte"] = (df["titre"] + " " + df["description"] + " " + df["commentaire"]).str.strip()

    # Nettoyage label
    df["cas"] = df["cas"].apply(nettoyer_label_cas)

    return df[["reference", "texte", "cas"]].reset_index(drop=True)


if __name__ == "__main__":
    d = charger_dataset()
    print(f"\n{len(d)} DSO chargées après dédoublonnage.")
    print("\nRépartition des classes :")
    print(d["cas"].value_counts())
