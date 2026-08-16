# app/models.py
from sqlalchemy import (
    Column, Integer, String, Boolean,
    Text, ForeignKey, DateTime
)
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from .database import Base


class OT(Base):
    __tablename__ = "ot"

    id              = Column(Integer, primary_key=True, index=True)
    numero_affiche  = Column(String, nullable=False)
    intitule        = Column(Text, nullable=False)
    type_objet      = Column(Text, nullable=True)
    equipe_cible    = Column(String, nullable=True)
    type_dso        = Column(String, nullable=True)
    quand_utiliser  = Column(Text, nullable=True)
    champs_variables= Column(SQLiteJSON, nullable=True)
    contenu_modele  = Column(Text, nullable=True)
    actif           = Column(Boolean, default=True)
    created_at      = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at      = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                             onupdate=lambda: datetime.now(timezone.utc))

    sous_cas = relationship("SousCasOT", back_populates="ot")


class Cas(Base):
    """Cas principal : K1, K2, K3."""
    __tablename__ = "cas"

    id          = Column(Integer, primary_key=True, index=True)
    code        = Column(String, unique=True, nullable=False)
    nom         = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    ordre       = Column(Integer, default=0)
    actif       = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    sous_cas = relationship(
        "SousCas",
        back_populates="cas",
        order_by="SousCas.ordre",
        cascade="all, delete-orphan",
    )


class SousCas(Base):
    """Sous-cas d'un cas principal."""
    __tablename__ = "sous_cas"

    id             = Column(Integer, primary_key=True, index=True)
    cas_id         = Column(Integer,
                            ForeignKey("cas.id", ondelete="CASCADE"),
                            nullable=False)
    code           = Column(String, nullable=False)
    sous_type_code = Column(String, nullable=True)
    nom            = Column(String, nullable=False)
    description    = Column(Text, nullable=True)
    ordre          = Column(Integer, default=0)
    actif          = Column(Boolean, default=True)
    created_at     = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at     = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                            onupdate=lambda: datetime.now(timezone.utc))

    cas = relationship("Cas", back_populates="sous_cas")
    ots = relationship(
        "SousCasOT",
        back_populates="sous_cas",
        order_by="SousCasOT.ordre",
        cascade="all, delete-orphan",
    )


class SousCasOT(Base):
    """Liaison entre un sous-cas et ses OTs (avec ordre)."""
    __tablename__ = "sous_cas_ot"

    id          = Column(Integer, primary_key=True, index=True)
    sous_cas_id = Column(Integer,
                         ForeignKey("sous_cas.id", ondelete="CASCADE"),
                         nullable=False)
    ot_id       = Column(Integer,
                         ForeignKey("ot.id", ondelete="CASCADE"),
                         nullable=False)
    ordre       = Column(Integer, nullable=False)
    obligatoire = Column(Boolean, default=True)
    commentaire = Column(Text, nullable=True)
    created_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    sous_cas = relationship("SousCas", back_populates="ots")
    ot       = relationship("OT", back_populates="sous_cas")


class LogPrediction(Base):
    """Journal des prédictions et des corrections apportées par l'utilisateur."""
    __tablename__ = "logs_predictions"

    id                = Column(Integer, primary_key=True, index=True)
    horodatage        = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    titre             = Column(Text, nullable=True)
    description       = Column(Text, nullable=True)
    commentaire       = Column(Text, nullable=True)

    cas_predit        = Column(String, nullable=True, index=True)
    type_dso_predit   = Column(String, nullable=True)
    confiance         = Column(Integer, nullable=True)
    complexite        = Column(String, nullable=True)
    niveau_validation = Column(String, nullable=True)
    nb_programmes     = Column(Integer, nullable=True)
    nb_ots            = Column(Integer, nullable=True)
    duree_sec         = Column(Integer, nullable=True)

    cas_corrige       = Column(String, nullable=True)
    type_dso_corrige  = Column(String, nullable=True)
    sous_type_choisi  = Column(String, nullable=True)
    corrige_par_humain = Column(Boolean, default=False, index=True)
    date_correction   = Column(DateTime, nullable=True)
