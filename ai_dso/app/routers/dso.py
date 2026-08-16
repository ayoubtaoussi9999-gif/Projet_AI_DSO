# app/routers/dso.py
"""Router FastAPI - Classification des DSO."""
from fastapi        import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database               import get_db
from app.schemas                import (
    DSOClassifyRequest, DSOClassifyResponse,
    MatchProgrammeRequest, ProgrammeResult,
)
from app.core.classify          import classifier_dso, TYPES_DSO
from app.core.programme_matcher import programme_matcher
from app.core.ot_resolver       import ot_resolver

router = APIRouter()


@router.post(
    "/classifier",
    response_model=DSOClassifyResponse,
    summary="Classifier une DSO",
)
def classifier(
    request: DSOClassifyRequest,
    db: Session = Depends(get_db),
):
    # 1. Classification LLM
    resultat = classifier_dso(
        titre       = request.titre,
        description = request.description or "",
        commentaire = request.commentaire or "",
    )

    resultat = programme_matcher.enrichir_programmes(resultat)

    sous_cas_info = ot_resolver.get_sous_cas_info(db, resultat.get("sous_type", ""))
    ots = ot_resolver.get_ots(db, resultat.get("type_dso", ""), resultat.get("sous_type", ""))

    resultat["sous_cas"] = sous_cas_info
    resultat["ots"]      = ots
    resultat["nb_ots"]   = len(ots)

    return resultat


@router.get(
    "/types",
    summary="Liste des types et sous-types DSO",
)
def get_types():
    """Retourne tous les types et sous-types disponibles."""
    return TYPES_DSO


@router.get(
    "/sous_cas",
    summary="Résout le sous-cas référentiel + les OTs pour un (type_dso, sous_type) donné",
)
def get_sous_cas(type_dso: str, sous_type: str, db: Session = Depends(get_db)):
    """Ré-exécute uniquement la résolution référentiel (F4), sans repasser par le LLM."""
    sous_cas_info = ot_resolver.get_sous_cas_info(db, sous_type)
    ots = ot_resolver.get_ots(db, type_dso, sous_type)
    return {
        "sous_cas": sous_cas_info,
        "ots":      ots,
        "nb_ots":   len(ots),
    }


@router.post(
    "/match_programme",
    response_model=ProgrammeResult,
    summary="Ré-exécute F1 (New G / Existing G) et F3 (Service ID CMS) pour un nom de programme corrigé",
)
def match_programme(request: MatchProgrammeRequest):
    programme = {"nom": request.nom, "variantes": [], "confiance": 100}
    resultat  = programme_matcher.enrichir_programmes({"programmes": [programme]})
    return resultat["programmes"][0]


@router.get(
    "/search_services",
    summary="Recherche libre de Service ID CMS dans le catalogue (ajout manuel)",
)
def search_services(q: str):
    return programme_matcher.rechercher_services(q)
