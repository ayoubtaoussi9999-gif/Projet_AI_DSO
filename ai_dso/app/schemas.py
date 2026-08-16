# app/schemas.py
from pydantic import BaseModel, field_validator
from typing   import Optional, List, Any


# Schémas DSO Classification

class ProgrammeResult(BaseModel):
    nom              : str
    variantes        : List[str]       = []
    confiance        : int             = 0
    new_g            : Optional[bool]  = None
    label_g          : Optional[str]   = None
    catalogue        : Optional[Any]   = None
    service_id       : Optional[int]   = None
    nom_service      : Optional[str]   = None
    statut_service   : Optional[str]   = None
    services_suggeres: List[Any]       = []

    @field_validator("confiance", mode="before")
    @classmethod
    def confiance_en_int(cls, v):
        try:
            return int(v)
        except (ValueError, TypeError):
            return 0


class DSOClassifyRequest(BaseModel):
    titre      : str
    description: Optional[str] = ""
    commentaire: Optional[str] = ""


class MatchProgrammeRequest(BaseModel):
    nom: str


class DSOClassifyResponse(BaseModel):
    type_dso       : str                   = "ERREUR"
    sous_type      : str                   = ""
    confiance      : int                   = 0
    complexite     : str                   = ""
    raison         : str                   = ""
    programmes     : List[ProgrammeResult] = []
    source_actuelle: Optional[str]         = None
    source_future  : Optional[str]         = None
    duree_sec      : Optional[float]       = None
    erreur         : Optional[str]         = None
    sous_cas       : Optional[Any]         = None
    ots            : List[Any]             = []
    nb_ots         : Optional[int]         = None

    @field_validator(
        "source_actuelle",
        "source_future",
        mode="before"
    )
    @classmethod
    def convertir_en_string(cls, v):
        """Le LLM peut renvoyer un dict, une liste ou une string."""
        if v is None or v == "":
            return None
        if isinstance(v, dict):
            return " | ".join(
                f"{k}: {val}" for k, val in v.items()
            )
        if isinstance(v, list):
            return " | ".join(str(i) for i in v)
        return str(v)

    @field_validator("confiance", mode="before")
    @classmethod
    def confiance_en_int(cls, v):
        try:
            return int(v)
        except (ValueError, TypeError):
            return 0

    @field_validator("programmes", mode="before")
    @classmethod
    def programmes_en_liste(cls, v):
        if not isinstance(v, list):
            return []
        return v

    @field_validator(
        "type_dso",
        "sous_type",
        "complexite",
        "raison",
        mode="before"
    )
    @classmethod
    def champ_en_string(cls, v):
        if v is None:
            return ""
        return str(v)
