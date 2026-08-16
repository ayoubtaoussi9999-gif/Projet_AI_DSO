# app/routers/ot.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import SessionLocal
from .. import models, schemas

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=List[schemas.OTOut])
def list_ots(
    actif: Optional[bool] = None,
    type_dso: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.OT)
    if actif is not None:
        query = query.filter(models.OT.actif == actif)
    if type_dso:
        query = query.filter(models.OT.type_dso == type_dso)
    return query.order_by(models.OT.numero_affiche).all()


@router.get("/{ot_id}", response_model=schemas.OTOut)
def get_ot(ot_id: int, db: Session = Depends(get_db)):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")
    return ot


@router.post("/", response_model=schemas.OTOut)
def create_ot(ot_in: schemas.OTCreate, db: Session = Depends(get_db)):
    ot = models.OT(**ot_in.dict())
    db.add(ot)
    db.commit()
    db.refresh(ot)
    return ot


@router.put("/{ot_id}", response_model=schemas.OTOut)
def update_ot(ot_id: int, ot_in: schemas.OTUpdate, db: Session = Depends(get_db)):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")
    for field, value in ot_in.dict(exclude_unset=True).items():
        setattr(ot, field, value)
    db.commit()
    db.refresh(ot)
    return ot


@router.delete("/{ot_id}")
def delete_ot(ot_id: int, db: Session = Depends(get_db)):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")
    db.delete(ot)
    db.commit()
    return {"detail": "OT supprimé"}
