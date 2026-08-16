# app/main.py
from pathlib import Path

from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import Base, engine, SessionLocal
from .routers import ot, cas
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Référentiel OTs & Cas")

app.include_router(ot.router, prefix="/api/ots", tags=["ots"])
app.include_router(cas.router, prefix="/api/cas", tags=["cas"])

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# OTs : vues web

@app.get("/web/ots")
def web_ots_list(request: Request, db: Session = Depends(get_db)):
    ots = db.query(models.OT).order_by(models.OT.numero_affiche).all()
    return templates.TemplateResponse(
        request,
        "ots_list.html",
        {"ots": ots},
    )


@app.get("/web/ots/new")
def web_ot_new(request: Request):
    return templates.TemplateResponse(
        request,
        "ot_form.html",
        {
            "ot": None,
            "action": "/web/ots/new",
            "title": "Créer un nouvel OT",
        },
    )


@app.post("/web/ots/new")
def web_ot_create(
    request: Request,
    numero_affiche: str = Form(...),
    intitule: str = Form(...),
    type_objet: str = Form(""),
    equipe_cible: str = Form(""),
    type_dso: str = Form(""),
    quand_utiliser: str = Form(""),
    contenu_modele: str = Form(""),
    db: Session = Depends(get_db),
):
    ot = models.OT(
        numero_affiche=numero_affiche,
        intitule=intitule,
        type_objet=type_objet,
        equipe_cible=equipe_cible,
        type_dso=type_dso,
        quand_utiliser=quand_utiliser,
        contenu_modele=contenu_modele or None,
        actif=True,
    )
    db.add(ot)
    db.commit()
    return RedirectResponse(url="/web/ots", status_code=303)


@app.get("/web/ots/{ot_id}")
def web_ot_edit(ot_id: int, request: Request, db: Session = Depends(get_db)):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")
    return templates.TemplateResponse(
        request,
        "ot_form.html",
        {
            "ot": ot,
            "action": f"/web/ots/{ot_id}",
            "title": f"Modifier OT {ot.numero_affiche}",
        },
    )


@app.post("/web/ots/{ot_id}")
def web_ot_update(
    ot_id: int,
    numero_affiche: str = Form(...),
    intitule: str = Form(...),
    type_objet: str = Form(""),
    equipe_cible: str = Form(""),
    type_dso: str = Form(""),
    quand_utiliser: str = Form(""),
    contenu_modele: str = Form(""),
    actif: str = Form("on"),
    db: Session = Depends(get_db),
):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")

    ot.numero_affiche = numero_affiche
    ot.intitule = intitule
    ot.type_objet = type_objet
    ot.equipe_cible = equipe_cible
    ot.type_dso = type_dso
    ot.quand_utiliser = quand_utiliser
    ot.contenu_modele = contenu_modele or None
    ot.actif = (actif == "on")

    db.commit()
    return RedirectResponse(url="/web/ots", status_code=303)


@app.post("/web/ots/{ot_id}/delete")
def web_ot_delete(ot_id: int, db: Session = Depends(get_db)):
    ot = db.query(models.OT).filter(models.OT.id == ot_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="OT non trouvé")
    db.delete(ot)
    db.commit()
    return RedirectResponse(url="/web/ots", status_code=303)


# Cas : vues web

@app.get("/web/cas")
def web_cas_list(request: Request, db: Session = Depends(get_db)):
    cas_list = db.query(models.Cas).order_by(models.Cas.ordre).all()
    return templates.TemplateResponse(
        request,
        "cas_list.html",
        {"cas_list": cas_list},
    )


@app.get("/web/cas/{cas_id}")
def web_cas_detail(cas_id: int, request: Request, db: Session = Depends(get_db)):
    cas = db.query(models.Cas).filter(models.Cas.id == cas_id).first()
    if not cas:
        raise HTTPException(status_code=404, detail="Cas non trouvé")
    return templates.TemplateResponse(
        request,
        "cas_detail.html",
        {"cas": cas},
    )


@app.post("/web/cas/new")
def web_cas_create(
    code: str = Form(...),
    nom: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    max_ordre = db.query(models.Cas).count()
    cas = models.Cas(
        code=code,
        nom=nom,
        description=description or None,
        ordre=max_ordre + 1,
        actif=True,
    )
    db.add(cas)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse(url="/web/cas?error=code_existe", status_code=303)
    return RedirectResponse(url="/web/cas", status_code=303)


@app.post("/web/cas/{cas_id}/delete")
def web_cas_delete(cas_id: int, db: Session = Depends(get_db)):
    cas = db.query(models.Cas).filter(models.Cas.id == cas_id).first()
    if not cas:
        raise HTTPException(status_code=404, detail="Cas non trouvé")
    db.delete(cas)
    db.commit()
    return RedirectResponse(url="/web/cas", status_code=303)


# Sous-cas : vues web

@app.post("/web/cas/{cas_id}/add_sous_cas")
def web_sous_cas_create(
    cas_id: int,
    code: str = Form(...),
    sous_type_code: str = Form(""),
    nom: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    cas = db.query(models.Cas).filter(models.Cas.id == cas_id).first()
    if not cas:
        raise HTTPException(status_code=404, detail="Cas non trouvé")

    max_ordre = max((sc.ordre for sc in cas.sous_cas), default=0)

    sc = models.SousCas(
        cas_id=cas_id,
        code=code,
        sous_type_code=sous_type_code or None,
        nom=nom,
        description=description or None,
        ordre=max_ordre + 1,
        actif=True,
    )
    db.add(sc)
    db.commit()
    return RedirectResponse(url=f"/web/cas/{cas_id}", status_code=303)


@app.post("/web/sous_cas/{sous_cas_id}/delete")
def web_sous_cas_delete(sous_cas_id: int, db: Session = Depends(get_db)):
    sc = db.query(models.SousCas).filter(models.SousCas.id == sous_cas_id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Sous-cas non trouvé")
    cas_id = sc.cas_id
    db.delete(sc)
    db.commit()
    return RedirectResponse(url=f"/web/cas/{cas_id}", status_code=303)

@app.get("/web/sous_cas/{sous_cas_id}")
def web_sous_cas_detail(sous_cas_id: int, request: Request, db: Session = Depends(get_db)):
    sc = db.query(models.SousCas).filter(models.SousCas.id == sous_cas_id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Sous-cas non trouvé")
    all_ots = db.query(models.OT).order_by(models.OT.numero_affiche).all()
    return templates.TemplateResponse(
        request,
        "sous_cas_detail.html",
        {"sc": sc, "all_ots": all_ots},
    )


@app.post("/web/sous_cas/{sous_cas_id}/add_ot")
def web_sous_cas_add_ot(
    sous_cas_id: int,
    ot_id: int = Form(...),
    db: Session = Depends(get_db),
):
    sc = db.query(models.SousCas).filter(models.SousCas.id == sous_cas_id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Sous-cas non trouvé")

    max_ordre = max((s.ordre for s in sc.ots), default=0)

    link = models.SousCasOT(
        sous_cas_id=sous_cas_id,
        ot_id=ot_id,
        ordre=max_ordre + 1,
        obligatoire=True,
        commentaire="",
    )
    db.add(link)
    db.commit()
    return RedirectResponse(url=f"/web/sous_cas/{sous_cas_id}", status_code=303)


@app.post("/web/sous_cas/{sous_cas_id}/remove_ot/{link_id}")
def web_sous_cas_remove_ot(
    sous_cas_id: int,
    link_id: int,
    db: Session = Depends(get_db),
):
    link = db.query(models.SousCasOT).filter(
        models.SousCasOT.id == link_id,
        models.SousCasOT.sous_cas_id == sous_cas_id,
    ).first()
    if not link:
        raise HTTPException(status_code=404, detail="Lien non trouvé")
    db.delete(link)
    db.commit()
    return RedirectResponse(url=f"/web/sous_cas/{sous_cas_id}", status_code=303)


@app.post("/web/sous_cas/{sous_cas_id}/move_ot/{link_id}")
def web_sous_cas_move_ot(
    sous_cas_id: int,
    link_id: int,
    direction: str = Form(...),
    db: Session = Depends(get_db),
):
    sc = db.query(models.SousCas).filter(models.SousCas.id == sous_cas_id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Sous-cas non trouvé")

    links = sorted(sc.ots, key=lambda x: x.ordre)
    current = next((l for l in links if l.id == link_id), None)
    if not current:
        raise HTTPException(status_code=404, detail="Lien non trouvé")

    idx = links.index(current)

    if direction == "up" and idx > 0:
        other = links[idx - 1]
        current.ordre, other.ordre = other.ordre, current.ordre
    elif direction == "down" and idx < len(links) - 1:
        other = links[idx + 1]
        current.ordre, other.ordre = other.ordre, current.ordre

    db.commit()
    return RedirectResponse(url=f"/web/sous_cas/{sous_cas_id}", status_code=303)
