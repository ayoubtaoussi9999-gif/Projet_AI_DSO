# app/core/ot_resolver.py
"""Récupère les OTs associés à un sous-cas depuis le référentiel SQLite."""

from sqlalchemy.orm import Session
from app import models


class OTResolver:

    def get_ots(
        self,
        db: Session,
        type_dso: str,
        sous_type: str
    ) -> list:
        """Cherche le sous-cas correspondant à (type_dso, sous_type) et retourne ses OTs ordonnés."""

        q = db.query(models.SousCas).filter(models.SousCas.actif == True)

        if sous_type:
            sous_cas = q.filter(models.SousCas.sous_type_code == sous_type).first()
        else:
            sous_cas = (
                q.join(models.Cas)
                .filter(models.Cas.code == type_dso)
                .order_by(models.SousCas.ordre)
                .first()
            )

        if not sous_cas:
            return []

        ots = sorted(sous_cas.ots, key=lambda x: x.ordre)

        return [
            {
                "ordre":       link.ordre,
                "obligatoire": link.obligatoire,
                "commentaire": link.commentaire or "",
                "ot": {
                    "id":               link.ot.id,
                    "numero_affiche":   link.ot.numero_affiche,
                    "intitule":         link.ot.intitule,
                    "equipe_cible":     link.ot.equipe_cible or "",
                    "type_objet":       link.ot.type_objet or "",
                    "quand_utiliser":   link.ot.quand_utiliser or "",
                    "contenu_modele":   link.ot.contenu_modele or "",
                    "champs_variables": link.ot.champs_variables or [],
                },
            }
            for link in ots
        ]

    def get_sous_cas_info(
        self,
        db: Session,
        sous_type: str
    ) -> dict | None:
        """Retourne les infos du sous-cas (code, nom, description)."""
        sc = (
            db.query(models.SousCas)
            .filter(
                models.SousCas.sous_type_code == sous_type,
                models.SousCas.actif == True,
            )
            .first()
        )
        if not sc:
            return None
        return {
            "id":             sc.id,
            "code":           sc.code,
            "nom":            sc.nom,
            "description":    sc.description or "",
            "cas_code":       sc.cas.code,
            "cas_nom":        sc.cas.nom,
        }


ot_resolver = OTResolver()
