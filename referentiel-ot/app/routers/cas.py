# app/routers/cas.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import SessionLocal
from .. import models, schemas

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=List[schemas.CasOut])
def list_cas(db: Session = Depends(get_db)):
    return db.query(models.Cas).order_by(models.Cas.ordre).all()


@router.get("/{cas_id}", response_model=schemas.CasOut)
def get_cas(cas_id: int, db: Session = Depends(get_db)):
    cas = db.query(models.Cas).filter(models.Cas.id == cas_id).first()
    if not cas:
        raise HTTPException(status_code=404, detail="Cas non trouvé")
    return cas
