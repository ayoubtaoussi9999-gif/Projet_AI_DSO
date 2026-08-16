# referentiel-ot/check_db.py
from app.database import SessionLocal
from app import models

def check():
    db = SessionLocal()
    try:
        print("\n--- Cas ---")
        cas_list = db.query(models.Cas).all()
        if not cas_list:
            print("  Aucun Cas -> lance python seed_data.py")
        for c in cas_list:
            print(f"  {c.code} - {c.nom}")

        print("\n--- Sous-cas ---")
        sc_list = db.query(models.SousCas).all()
        for sc in sc_list:
            print(f"  {sc.code} | {sc.sous_type_code}")

        print("\n--- OTs ---")
        ot_list = db.query(models.OT).all()
        if not ot_list:
            print("  Aucun OT -> crée via le formulaire")
        for ot in ot_list:
            print(f"  #{ot.numero_affiche} - {ot.intitule[:50]}")

        print("\n--- Liaisons SousCas <-> OT ---")
        liens = db.query(models.SousCasOT).all()
        if not liens:
            print("  Aucune liaison !")
        for l in liens:
            sc = db.query(models.SousCas).get(l.sous_cas_id)
            ot = db.query(models.OT).get(l.ot_id)
            print(
                f"  {sc.code if sc else '?'} "
                f"<-> OT#{ot.numero_affiche if ot else '?'}"
            )

        print("\n--- Résumé ---")
        print(f"  Cas      : {len(cas_list)}")
        print(f"  Sous-cas : {len(sc_list)}")
        print(f"  OTs      : {len(ot_list)}")
        print(f"  Liaisons : {len(liens)}")

    finally:
        db.close()

if __name__ == "__main__":
    check()
