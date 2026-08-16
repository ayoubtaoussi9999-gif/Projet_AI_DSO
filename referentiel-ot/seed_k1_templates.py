# seed_k1_templates.py
import collections
import re
from pathlib import Path

import openpyxl

from app.database import SessionLocal
from app import models

EXCEL_PATH = Path(__file__).resolve().parent.parent / "structure_templates_version_finale.xlsx"

SOUS_TYPE_PAR_LIBELLE = {
    "SAT => GCxN": "SAT_TO_GCXN",
    "SAT => SAT":  "SAT_TO_SAT",
    "SAT => IP":   "SAT_TO_IP",
    "GCXN => IP":  "GCXN_TO_IP",
    "IP => IP":    "IP_TO_IP",
}

PLACEHOLDER_RE = re.compile(r"\[([^\[\]]{1,60})\]")


def lire_lignes_excel() -> list[dict]:
    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    ws = wb["Feuil1"]

    lignes = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        (sujet, cas_k, sous_cas, numero_ot, equipe, sujet_ot,
         infos_fournies, outputs, template) = row
        if sous_cas is None or template is None:
            continue
        lignes.append({
            "cas_k":           str(cas_k).strip(),
            "sous_cas":        str(sous_cas).strip(),
            "numero_ot":       int(numero_ot),
            "equipe":          str(equipe).strip() if equipe else None,
            "sujet_ot":        str(sujet_ot).strip() if sujet_ot else "",
            "infos_fournies":  str(infos_fournies).strip() if infos_fournies else "",
            "outputs":         str(outputs).strip() if outputs else "",
            "template":        str(template).strip(),
        })
    return lignes


def regrouper_par_contenu(lignes: list[dict]) -> list[dict]:
    par_template = collections.defaultdict(list)
    for ligne in lignes:
        par_template[ligne["template"]].append(ligne)

    groupes = sorted(
        par_template.values(),
        key=lambda occs: min(o["numero_ot"] for o in occs),
    )

    canoniques = []
    for occs in groupes:
        sujets  = collections.Counter(o["sujet_ot"] for o in occs)
        equipes = collections.Counter(o["equipe"] for o in occs)

        sujet_canonique = max(
            sujets.items(), key=lambda kv: (kv[1], len(kv[0]))
        )[0]
        equipe_canonique = equipes.most_common(1)[0][0]

        infos   = max((o["infos_fournies"] for o in occs), key=len, default="")
        outputs = max((o["outputs"] for o in occs), key=len, default="")

        canoniques.append({
            "sujet_ot":       sujet_canonique,
            "equipe":         equipe_canonique,
            "template":       occs[0]["template"],
            "infos_fournies": infos,
            "outputs":        outputs,
            "occurrences":    occs,  # pour les liaisons SousCasOT
        })

    return canoniques


def extraire_champs_variables(texte: str) -> list[str]:
    vus = []
    for m in PLACEHOLDER_RE.findall(texte):
        m = m.strip()
        if m and m not in vus:
            vus.append(m)
    return vus


def nettoyer_ots_existants(db):
    nb_liens = db.query(models.SousCasOT).delete()
    nb_ots   = db.query(models.OT).delete()
    db.commit()
    print(f"Nettoyage : {nb_ots} OT et {nb_liens} liaison(s) supprimés.")


def seed():
    db = SessionLocal()
    try:
        nettoyer_ots_existants(db)

        cas_k1 = db.query(models.Cas).filter(models.Cas.code == "K1").first()
        if not cas_k1:
            raise RuntimeError("Cas K1 introuvable - lance d'abord seed_data.py")

        sous_cas_par_code = {
            sc.sous_type_code: sc
            for sc in db.query(models.SousCas).filter(models.SousCas.cas_id == cas_k1.id)
        }
        manquants = set(SOUS_TYPE_PAR_LIBELLE.values()) - set(sous_cas_par_code)
        if manquants:
            raise RuntimeError(f"Sous-cas manquants en base : {manquants}")

        lignes     = lire_lignes_excel()
        canoniques = regrouper_par_contenu(lignes)

        nb_ots_crees, nb_liens_crees = 0, 0

        for i, canon in enumerate(canoniques, start=1):
            ot = models.OT(
                numero_affiche = f"K1-{i:02d}",
                intitule       = canon["sujet_ot"],
                equipe_cible   = canon["equipe"],
                type_dso       = "K1",
                quand_utiliser = (
                    f"Infos à fournir : {canon['infos_fournies']}\n"
                    f"Sortie attendue : {canon['outputs']}"
                ),
                champs_variables = extraire_champs_variables(canon["template"]),
                contenu_modele   = canon["template"],
                actif            = True,
            )
            db.add(ot)
            db.flush()  # récupère ot.id
            nb_ots_crees += 1

            occs_par_sous_cas = collections.defaultdict(list)
            for occ in canon["occurrences"]:
                occs_par_sous_cas[occ["sous_cas"]].append(occ)

            for libelle_sous_cas, occs in occs_par_sous_cas.items():
                sous_type_code = SOUS_TYPE_PAR_LIBELLE.get(libelle_sous_cas)
                if not sous_type_code:
                    print(f"  Sous-cas inconnu ignoré : {libelle_sous_cas}")
                    continue
                sous_cas = sous_cas_par_code[sous_type_code]

                numeros_du_sous_cas = sorted(
                    l["numero_ot"] for l in lignes if l["sous_cas"] == libelle_sous_cas
                )
                ordre = numeros_du_sous_cas.index(occs[0]["numero_ot"]) + 1

                lien = models.SousCasOT(
                    sous_cas_id = sous_cas.id,
                    ot_id       = ot.id,
                    ordre       = ordre,
                    obligatoire = True,
                )
                db.add(lien)
                nb_liens_crees += 1

        db.commit()
        print(f"Import terminé : {nb_ots_crees} OT créés, {nb_liens_crees} liaison(s) créées.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
