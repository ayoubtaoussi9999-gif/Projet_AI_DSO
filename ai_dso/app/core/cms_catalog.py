# app/core/cms_catalog.py
"""Catalogue CMS (Catalog G + Service ID) charge depuis l'export CMS_."""
import re
import unicodedata
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path

import pandas as pd

from config import Config

ORDRE_STATUT = {
    "IN_SERVICE": 0,
    "IN_MODIFICATION": 1,
    "IN_CREATION": 2,
    "SUSPENDED": 3,
    "STOPPED": 4,
    "ARCHIVED": 5,
}

SEUIL_CONFIANCE_FLOUE     = 0.72  # New G / Existing G : simple detection d'existence
SEUIL_SIMILARITE_SERVICES = 0.96


def normaliser(nom: str) -> str:
    if not nom:
        return ""
    nom = unicodedata.normalize("NFKD", str(nom))
    nom = "".join(c for c in nom if not unicodedata.combining(c))
    nom = nom.upper().strip()
    nom = re.sub(r"\s+", " ", nom)
    return nom


class CMSCatalog:
    """Index en memoire du catalogue CMS (programmes + services)."""

    def __init__(self):
        self._charge = False
        self.par_programme: dict[str, list[dict]] = {}
        self.nom_canonique: dict[str, str] = {}

    def _charger(self):
        chemin = Path(Config.PROGRAMMES_EXCEL)
        if not chemin.is_absolute():
            chemin = Path(__file__).resolve().parents[2] / chemin

        if not chemin.exists():
            print(f"[cms_catalog] Fichier introuvable : {chemin}")
            self._charge = True
            return

        df = pd.read_excel(chemin, sheet_name=0)
        df = df.rename(columns={
            Config.COL_SERVICE_ID:        "service_id",
            Config.COL_NOM_SERVICE:       "nom_service",
            Config.COL_NOM_SERVICE_CLIENT:"nom_service_client",
            Config.COL_ORIGINE:           "origine",
            Config.COL_DESTINATION:       "destination",
            Config.COL_NOM_PROGRAMME:     "nom_programme",
            Config.COL_PROGRAMME_ID:      "programme_id",
            Config.COL_STATUT:            "statut",
        })
        df = df.dropna(subset=["nom_programme"])

        for _, row in df.iterrows():
            nom_prog = str(row["nom_programme"]).strip()
            cle = normaliser(nom_prog)
            if not cle:
                continue

            self.nom_canonique.setdefault(cle, nom_prog)

            self.par_programme.setdefault(cle, []).append({
                "service_id":        None if pd.isna(row.get("service_id")) else int(row["service_id"]),
                "nom_service":       None if pd.isna(row.get("nom_service")) else str(row["nom_service"]),
                "nom_service_client": None if pd.isna(row.get("nom_service_client")) else str(row["nom_service_client"]),
                "programme_id":      None if pd.isna(row.get("programme_id")) else int(row["programme_id"]),
                "statut":            None if pd.isna(row.get("statut")) else str(row["statut"]),
                "origine":           None if pd.isna(row.get("origine")) else str(row["origine"]),
                "destination":       None if pd.isna(row.get("destination")) else str(row["destination"]),
            })

        self._charge = True
        print(f"[cms_catalog] {len(self.par_programme)} programmes / "
              f"{len(df)} services charges depuis {chemin.name}")

    def _assurer_charge(self):
        if not self._charge:
            self._charger()

    def chercher_programme(self, nom: str) -> dict:
        """Cherche un programme dans le catalogue."""
        self._assurer_charge()
        cle = normaliser(nom)

        if not cle:
            return {"trouve": False, "nom_trouve": None, "confiance": 0, "exact": False}

        if cle in self.par_programme:
            return {
                "trouve": True,
                "nom_trouve": self.nom_canonique[cle],
                "confiance": 100,
                "exact": True,
            }

        candidats = get_close_matches(
            cle, self.par_programme.keys(), n=1, cutoff=SEUIL_CONFIANCE_FLOUE
        )
        if candidats:
            meilleure_cle = candidats[0]
            score = SequenceMatcher(None, cle, meilleure_cle).ratio()
            return {
                "trouve": True,
                "nom_trouve": self.nom_canonique[meilleure_cle],
                "confiance": round(score * 100),
                "exact": False,
            }

        return {"trouve": False, "nom_trouve": None, "confiance": 0, "exact": False}

    def chercher_clefs_similaires(self, nom: str, seuil: float = SEUIL_SIMILARITE_SERVICES) -> list[dict]:
        self._assurer_charge()
        cle = normaliser(nom)
        if not cle:
            return []

        resultats = []
        if cle in self.par_programme:
            resultats.append({"cle": cle, "nom_trouve": self.nom_canonique[cle], "confiance": 100})

        # pas seulement les meilleures.
        candidats = get_close_matches(cle, self.par_programme.keys(), n=200, cutoff=seuil)
        for candidat_cle in candidats:
            if candidat_cle == cle:
                continue
            score = SequenceMatcher(None, cle, candidat_cle).ratio()
            resultats.append({
                "cle":        candidat_cle,
                "nom_trouve": self.nom_canonique[candidat_cle],
                "confiance":  round(score * 100),
            })

        resultats.sort(key=lambda r: -r["confiance"])
        return resultats

    def tous_services_pour_programme(self, nom: str, seuil: float = SEUIL_SIMILARITE_SERVICES) -> list[dict]:
        matches = self.chercher_clefs_similaires(nom, seuil=seuil)

        services, vus = [], set()
        for m in matches:
            for s in self.par_programme[m["cle"]]:
                if s["service_id"] in vus:
                    continue
                vus.add(s["service_id"])
                services.append({**s, "nom_programme": m["nom_trouve"], "similarite": m["confiance"]})

        services.sort(key=lambda s: (-s["similarite"], ORDRE_STATUT.get(s["statut"], 99)))
        return services

    def rechercher_services_libre(self, texte: str, limite: int = 25) -> list[dict]:
        self._assurer_charge()
        q = normaliser(texte)
        if not q or len(q) < 2:
            return []

        resultats, vus = [], set()

        for cle, services in self.par_programme.items():
            if q in cle:
                score = 100 if q == cle else 90
                for s in services:
                    if s["service_id"] in vus:
                        continue
                    vus.add(s["service_id"])
                    resultats.append({**s, "nom_programme": self.nom_canonique[cle], "similarite": score})

        if len(resultats) < limite:
            candidats = get_close_matches(q, self.par_programme.keys(), n=limite, cutoff=0.5)
            for cle in candidats:
                score = round(SequenceMatcher(None, q, cle).ratio() * 100)
                for s in self.par_programme[cle]:
                    if s["service_id"] in vus:
                        continue
                    vus.add(s["service_id"])
                    resultats.append({**s, "nom_programme": self.nom_canonique[cle], "similarite": score})

        resultats.sort(key=lambda r: (-r["similarite"], ORDRE_STATUT.get(r["statut"], 99)))
        return resultats[:limite]


cms_catalog = CMSCatalog()
