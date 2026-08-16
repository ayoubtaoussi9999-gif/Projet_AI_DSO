# app/schemas.py
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


# OT
class OTBase(BaseModel):
    numero_affiche: str
    intitule: str
    type_objet: Optional[str] = None
    equipe_cible: Optional[str] = None
    type_dso: Optional[str] = None
    quand_utiliser: Optional[str] = None
    champs_variables: Optional[list] = None
    contenu_modele: Optional[str] = None
    actif: bool = True


class OTCreate(OTBase):
    pass


class OTUpdate(OTBase):
    pass


class OTOut(OTBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


# SOUS CAS OT (liaison)
class SousCasOTBase(BaseModel):
    ot_id: int
    ordre: int
    obligatoire: bool = True
    commentaire: Optional[str] = None


class SousCasOTCreate(SousCasOTBase):
    pass


class SousCasOTUpdate(BaseModel):
    ordre: Optional[int] = None
    obligatoire: Optional[bool] = None
    commentaire: Optional[str] = None


class SousCasOTOut(SousCasOTBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ot: OTOut


# SOUS CAS
class SousCasBase(BaseModel):
    code: str
    sous_type_code: Optional[str] = None
    nom: str
    description: Optional[str] = None
    ordre: int = 0
    actif: bool = True


class SousCasCreate(SousCasBase):
    pass


class SousCasUpdate(SousCasBase):
    pass


class SousCasOut(SousCasBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cas_id: int
    ots: List[SousCasOTOut] = []


# CAS
class CasBase(BaseModel):
    code: str
    nom: str
    description: Optional[str] = None
    ordre: int = 0
    actif: bool = True


class CasCreate(CasBase):
    pass


class CasUpdate(CasBase):
    pass


class CasOut(CasBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sous_cas: List[SousCasOut] = []
