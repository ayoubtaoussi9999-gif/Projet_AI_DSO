# app/core/programme_matcher.py
from app.core.cms_catalog import cms_catalog


class ProgrammeMatcher:

    def verifier_new_g(self, nom_programme: str) -> dict:
        resultat = cms_catalog.chercher_programme(nom_programme)
        return {
            "new_g":    not resultat["trouve"],
            "label":    "EXISTING_G" if resultat["trouve"] else "NEW_G",
            "catalogue": {
                "nom":       resultat["nom_trouve"],
                "confiance": resultat["confiance"],
                "exact":     resultat["exact"],
            } if resultat["trouve"] else None,
        }

    def suggerer_service_ids(self, nom_programme: str, seuil: float = 0.96) -> list[dict]:
        return cms_catalog.tous_services_pour_programme(nom_programme, seuil=seuil)

    def rechercher_services(self, texte: str) -> list[dict]:
        return cms_catalog.rechercher_services_libre(texte)

    def _nom_complet(self, programme: dict) -> str:
        """Recompose le nom catalogue a partir du nom de base et des variantes."""
        nom = (programme.get("nom") or "").strip()
        variantes = [str(v).strip() for v in programme.get("variantes") or [] if str(v).strip()]
        return " ".join([nom] + variantes).strip() if variantes else nom

    def enrichir_programmes(self, resultat: dict) -> dict:
        for programme in resultat.get("programmes", []):
            nom = programme.get("nom", "")
            nom_complet = self._nom_complet(programme)

            info = self.verifier_new_g(nom_complet)
            if not info["new_g"] is False and nom_complet != nom:
                info = self.verifier_new_g(nom)
            programme["new_g"]     = info["new_g"]
            programme["label_g"]   = info["label"]
            programme["catalogue"] = info["catalogue"]

            # Le catalogue distingue les qualites : AZUR TV HD et AZUR TV SD sont
            # deux programmes. On cherche donc avec la variante, puis sans.
            services = self.suggerer_service_ids(nom_complet)
            if not services and nom_complet != nom:
                services = self.suggerer_service_ids(nom)
            if not services and info["catalogue"]:
                services = self.suggerer_service_ids(info["catalogue"]["nom"])
            if services:
                meilleur = services[0]
                programme["service_id"]     = meilleur["service_id"]
                programme["nom_service"]    = meilleur["nom_service"]
                programme["statut_service"] = meilleur["statut"]
            else:
                programme["service_id"]     = None
                programme["nom_service"]    = None
                programme["statut_service"] = None
            programme["services_suggeres"] = services

        return resultat


programme_matcher = ProgrammeMatcher()
