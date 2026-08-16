# benchmark_index.py
"""Mesure de l'impact des index sur le temps de resolution des ordres de travail."""
import random
import shutil
import sqlite3
import tempfile
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent / "data.db"
N_MESURES = 3000
FACTEUR_DUPLICATION = 120

REQUETE = """
SELECT o.numero_affiche, o.intitule, sco.ordre
FROM sous_cas sc
JOIN sous_cas_ot sco ON sco.sous_cas_id = sc.id
JOIN ot o           ON o.id = sco.ot_id
WHERE sc.sous_type_code = ? AND sc.actif = 1
ORDER BY sco.ordre
"""

INDEX = [
    ("idx_sous_cas_code", "CREATE INDEX idx_sous_cas_code ON sous_cas(sous_type_code, actif)"),
    ("idx_scot_sous_cas", "CREATE INDEX idx_scot_sous_cas ON sous_cas_ot(sous_cas_id, ordre)"),
    ("idx_scot_ot", "CREATE INDEX idx_scot_ot ON sous_cas_ot(ot_id)"),
]


def codes_disponibles(cur):
    return [
        r[0]
        for r in cur.execute(
            "SELECT sous_type_code FROM sous_cas WHERE actif = 1 AND sous_type_code IS NOT NULL"
        )
    ]


def supprimer_index(cur):
    for nom, _ in INDEX:
        cur.execute(f"DROP INDEX IF EXISTS {nom}")


def creer_index(cur):
    for _, sql in INDEX:
        cur.execute(sql)
    cur.execute("ANALYZE")


def mesurer(cur, codes, n=N_MESURES):
    """Temps moyen d'une requête, en millisecondes."""
    random.seed(1)
    tirage = [random.choice(codes) for _ in range(n)]
    debut = time.perf_counter()
    for code in tirage:
        cur.execute(REQUETE, (code,))
        cur.fetchall()
    return (time.perf_counter() - debut) / n * 1000


def plan(cur, code):
    lignes = cur.execute("EXPLAIN QUERY PLAN " + REQUETE, (code,)).fetchall()
    return [ligne[-1] for ligne in lignes]


def volumetrie(cur):
    return {
        t: cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in ("cas", "sous_cas", "ot", "sous_cas_ot")
    }


def dupliquer(cur, facteur=FACTEUR_DUPLICATION):
    """Gonfle le référentiel jusqu'à la volumétrie cible, pour mesurer à l'échelle."""
    n_sous_cas = cur.execute("SELECT COUNT(*) FROM sous_cas").fetchone()[0]
    n_ot = cur.execute("SELECT COUNT(*) FROM ot").fetchone()[0]
    for k in range(1, facteur):
        cur.execute(
            "INSERT INTO sous_cas (cas_id, code, sous_type_code, nom, ordre, actif) "
            "SELECT cas_id, code || ?, sous_type_code || ?, nom, ordre, 1 "
            "FROM sous_cas WHERE id <= ?",
            (f"_{k}", f"_{k}", n_sous_cas),
        )
        cur.execute(
            "INSERT INTO ot (numero_affiche, intitule, actif) "
            "SELECT numero_affiche || ?, intitule, 1 FROM ot WHERE id <= ?",
            (f"_{k}", n_ot),
        )
    cur.execute(
        "INSERT INTO sous_cas_ot (sous_cas_id, ot_id, ordre, obligatoire) "
        "SELECT sc.id, o.id, (o.id % 8) + 1, 1 "
        "FROM sous_cas sc JOIN ot o ON (o.id % 40) = (sc.id % 40) "
        "WHERE sc.id > ?",
        (n_sous_cas,),
    )


def scenario(chemin_db, titre, gonfler=False):
    with tempfile.TemporaryDirectory() as tmp:
        copie = Path(tmp) / "bench.db"
        shutil.copy(chemin_db, copie)
        con = sqlite3.connect(copie)
        cur = con.cursor()

        supprimer_index(cur)
        if gonfler:
            dupliquer(cur)
            con.commit()

        vol = volumetrie(cur)
        codes = codes_disponibles(cur)

        print(f"\n{'=' * 70}\n{titre}\n{'=' * 70}")
        print("Volumétrie : " + ", ".join(f"{k}={v}" for k, v in vol.items()))

        avant = mesurer(cur, codes)
        plan_avant = plan(cur, codes[0])

        creer_index(cur)
        apres = mesurer(cur, codes)
        plan_apres = plan(cur, codes[0])

        gain = (avant - apres) / avant * 100
        facteur = avant / apres if apres else float("inf")

        print(f"\nSans index : {avant:.4f} ms par requête")
        print(f"Avec index : {apres:.4f} ms par requête")
        print(f"Gain       : {gain:.1f} %  (facteur x{facteur:.2f})")
        print("\nPlan sans index :")
        for l in plan_avant:
            print(f"   {l}")
        print("Plan avec index :")
        for l in plan_apres:
            print(f"   {l}")

        con.close()
        return {"volumetrie": vol, "avant_ms": avant, "apres_ms": apres,
                "gain_pct": gain, "facteur": facteur}


def main():
    if not BASE.exists():
        raise SystemExit(f"Base introuvable : {BASE}. Lance d'abord seed_data.py.")

    print(f"Base mesurée : {BASE}")
    print(f"Moyenne sur {N_MESURES} exécutions par configuration.")

    actuel = scenario(BASE, "1. VOLUMÉTRIE ACTUELLE DU RÉFÉRENTIEL")
    cible = scenario(BASE, "2. VOLUMÉTRIE CIBLE SIMULÉE (référentiel complet)", gonfler=True)

    print(f"\n{'=' * 70}\nSYNTHÈSE\n{'=' * 70}")
    print(f"{'Configuration':<40s} {'Sans index':>12s} {'Avec index':>12s} {'Gain':>10s}")
    for nom, r in [("Volumétrie actuelle", actuel), ("Volumétrie cible simulée", cible)]:
        liaisons = r["volumetrie"]["sous_cas_ot"]
        print(f"{nom + f' ({liaisons} liaisons)':<40s} "
              f"{r['avant_ms']:>10.4f} ms {r['apres_ms']:>10.4f} ms "
              f"{r['gain_pct']:>8.1f} %")

    print("\nLecture : l'index n'apporte presque rien à la volumétrie de démonstration,")
    print("et devient déterminant à la volumétrie réelle visée. Les index sont créés")
    print("sur des copies temporaires : la base d'origine n'est pas modifiée.")
    print("\nPour les appliquer réellement à data.db :")
    for _, sql in INDEX:
        print(f"   {sql};")


if __name__ == "__main__":
    main()
