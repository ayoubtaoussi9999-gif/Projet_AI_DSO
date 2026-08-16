# seed_data.py
"""Seed initial : - K1 : Changement de captation - K1."""

from app.database import SessionLocal, engine, Base
from app import models


def reset_db():
    print("Reset complet de la base...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Structure recréée.")


def seed_cas(db):
    print("Insertion de K1 et ses sous-cas...")

    k1 = models.Cas(
        code="K1",
        nom="Changement de captation",
        description="Migration de la source de captation d'un ou plusieurs services.",
        ordre=1,
        actif=True,
    )
    db.add(k1)
    db.commit()
    db.refresh(k1)

    sous_cas_k1 = [
        {
            "code": "K1.1",
            "sous_type_code": "SAT_TO_SAT",
            "nom": "Satellite -> Satellite",
            "description": "Migration d'un satellite vers un autre satellite.",
            "ordre": 1,
        },
        {
            "code": "K1.2",
            "sous_type_code": "SAT_TO_GCXN",
            "nom": "Satellite -> GCxN",
            "description": "Migration depuis un satellite vers le réseau interne Globecast (GCxN).",
            "ordre": 2,
        },
        {
            "code": "K1.3",
            "sous_type_code": "SAT_TO_IP",
            "nom": "Satellite -> IP",
            "description": "Migration depuis un satellite vers un flux IP Internet.",
            "ordre": 3,
        },
        {
            "code": "K1.4",
            "sous_type_code": "GCXN_TO_IP",
            "nom": "GCxN -> IP",
            "description": "Migration depuis le réseau interne GCxN vers un flux IP Internet.",
            "ordre": 4,
        },
        {
            "code": "K1.5",
            "sous_type_code": "IP_TO_IP",
            "nom": "IP -> IP",
            "description": "Changement de fournisseur IP.",
            "ordre": 5,
        },
    ]

    for sc_def in sous_cas_k1:
        sc = models.SousCas(
            cas_id=k1.id,
            code=sc_def["code"],
            sous_type_code=sc_def["sous_type_code"],
            nom=sc_def["nom"],
            description=sc_def["description"],
            ordre=sc_def["ordre"],
            actif=True,
        )
        db.add(sc)

    db.commit()
    print(f"K1 inséré avec {len(sous_cas_k1)} sous-cas.")


def main():
    reset_db()
    db = SessionLocal()
    try:
        seed_cas(db)
    finally:
        db.close()
    print("Seed terminé.")


if __name__ == "__main__":
    main()
