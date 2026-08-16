# tests/test_ai_dso.py
"""Tests automatisés de la V2."""
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from preprocessing import nettoyer_texte, nettoyer_label_cas, charger_dataset  # noqa: E402

MODELE_PRESENT = (RACINE / "models" / "modele_final.joblib").exists()
besoin_modele = pytest.mark.skipif(
    not MODELE_PRESENT, reason="Modèle absent : lancer `python train.py` d'abord."
)


# Nettoyage du texte
class TestNettoyageTexte:

    def test_supprime_artefact_export_excel(self):
        """L'artefact _x000D_ pollue 667 lignes sur 677 de l'export."""
        assert "_x000D_" not in nettoyer_texte("Arrêt_x000D_ du service")

    def test_normalise_espaces_multiples(self):
        assert nettoyer_texte("AZUR TV     HD   IPTV") == "AZUR TV HD IPTV"

    def test_supprime_espaces_en_bordure(self):
        assert nettoyer_texte("   AZUR TV HD   ") == "AZUR TV HD"

    def test_valeur_nulle_donne_chaine_vide(self):
        """Le champ Comments est vide dans 40 % des lignes."""
        assert nettoyer_texte(None) == ""

    def test_valeur_manquante_pandas_donne_chaine_vide(self):
        import pandas as pd
        assert nettoyer_texte(pd.NA if hasattr(pd, "NA") else float("nan")) == ""

    def test_nombre_converti_en_chaine(self):
        assert nettoyer_texte(12345) == "12345"

    def test_texte_deja_propre_inchange(self):
        assert nettoyer_texte("Renommage de AZUR TV HD") == "Renommage de AZUR TV HD"


# Normalisation des libellés de classe
class TestNettoyageLabel:

    def test_fusion_des_variantes_de_casse(self):
        """L'historique contient 'renommage' (13) et 'Renommage' (5)."""
        assert nettoyer_label_cas("renommage") == "Renommage"
        assert nettoyer_label_cas("Renommage") == "Renommage"

    @pytest.mark.parametrize("libelle", [
        "Scrambling / Freescrambling / cryptage",
        "Mutualisation / ByTel / autres clients",
        "Services retardés (time-shift DROM)",
    ])
    def test_categories_hors_perimetre_regroupees(self, libelle):
        """Périmètre arbitré avec le commanditaire : ces cas restent manuels."""
        assert nettoyer_label_cas(libelle) == "Autre"

    def test_declinaisons_creation_fusionnees(self):
        """IPTV et OTT relevent du sous-cas, pas du cas."""
        for libelle in ["Creation", "Creation IPTV", "Creation OTT", "Creation IPTV + OTT"]:
            assert nettoyer_label_cas(libelle) == "Creation"

    def test_classe_du_perimetre_conservee(self):
        assert nettoyer_label_cas("Changement de captation") == "Changement de captation"

    def test_espaces_parasites_supprimes(self):
        assert nettoyer_label_cas("  Arrêt  ") == "Arrêt"


# Chargement du corpus
class TestChargementCorpus:

    @pytest.fixture(scope="class")
    def corpus(cls):
        return charger_dataset()

    def test_dedoublonnage_effectif(self, corpus):
        """677 lignes brutes, 3 références en double -> 674 attendues."""
        assert len(corpus) == 674
        assert corpus["reference"].is_unique

    def test_huit_classes_apres_normalisation(self, corpus):
        """Libellés bruts normalisés en 5 classes cibles."""
        assert corpus["cas"].nunique() == 5

    def test_aucune_variante_de_casse_residuelle(self, corpus):
        assert "renommage" not in set(corpus["cas"])

    def test_colonnes_attendues(self, corpus):
        assert list(corpus.columns) == ["reference", "texte", "cas"]

    def test_aucun_texte_vide(self, corpus):
        assert (corpus["texte"].str.len() > 0).all()

    def test_aucun_artefact_residuel(self, corpus):
        assert not corpus["texte"].str.contains("_x000D_").any()


# Complexité et routage par seuils de confiance
@besoin_modele
class TestComplexiteEtRoutage:

    def test_seuils_de_complexite(self):
        from app.core.classify_ml import evaluer_complexite
        assert evaluer_complexite(0) == "SIMPLE"
        assert evaluer_complexite(1) == "SIMPLE"
        assert evaluer_complexite(2) == "MOYENNE"
        assert evaluer_complexite(4) == "MOYENNE"
        assert evaluer_complexite(5) == "COMPLEXE"
        assert evaluer_complexite(24) == "COMPLEXE"

    def test_texte_illisible_confiance_nulle(self):
        """Un texte hors vocabulaire ne doit pas produire de confiance."""
        from app.core.classify_ml import classifier_dso_ml
        r = classifier_dso_ml("azerty qwerty", "zxcvbn poiuyt")
        assert r["confiance"] == 0
        assert r["texte_exploitable"] is False

    def test_insensibilite_aux_accents(self):
        """Le vectoriseur doit reconnaitre les mots sans accent."""
        from app.core.classify_ml import classifier_dso_ml
        a = classifier_dso_ml("Arret de la chaine", "Arret definitif de la diffusion")
        b = classifier_dso_ml("Arrêt de la chaîne", "Arrêt définitif de la diffusion")
        assert a["cas_predit_v2"] == b["cas_predit_v2"]
        assert a["termes_reconnus"] > 0

    def test_seuils_de_routage(self):
        from app.core.classify_ml import niveau_validation
        assert niveau_validation(95) == "VALIDATION_LEGERE"
        assert niveau_validation(90) == "VALIDATION_LEGERE"
        assert niveau_validation(80) == "VERIFICATION_HUMAINE"
        assert niveau_validation(70) == "VERIFICATION_HUMAINE"
        assert niveau_validation(69) == "EXPERT_REQUIS"
        assert niveau_validation(0) == "EXPERT_REQUIS"


# Table de correspondance vers le référentiel
@besoin_modele
class TestCorrespondanceReferentiel:

    def test_toutes_les_classes_ont_une_correspondance(self):
        from app.core.classify_ml import MAPPING_CAS_VERS_TYPE_DSO
        attendues = {"Arrêt", "Autre", "Changement de captation", "Creation", "Renommage"}
        assert attendues.issubset(set(MAPPING_CAS_VERS_TYPE_DSO))

    def test_correspondances_fiables(self):
        """Seules ces deux correspondances sont univoques (cf. chapitre 7)."""
        from app.core.classify_ml import MAPPING_CAS_VERS_TYPE_DSO
        assert MAPPING_CAS_VERS_TYPE_DSO["Changement de captation"] == "K1"
        assert MAPPING_CAS_VERS_TYPE_DSO["Creation"] == "K2"
        assert MAPPING_CAS_VERS_TYPE_DSO["Arrêt"] == "K4"
        assert MAPPING_CAS_VERS_TYPE_DSO["Renommage"] == "K6"

    def test_types_cibles_existent_dans_le_referentiel(self):
        from app.core.classify_ml import MAPPING_CAS_VERS_TYPE_DSO, TYPES_DSO_V2
        for type_dso in set(MAPPING_CAS_VERS_TYPE_DSO.values()):
            assert type_dso in TYPES_DSO_V2, f"{type_dso} absent du referentiel"
            assert "nom" in TYPES_DSO_V2[type_dso]
            assert "sous_types" in TYPES_DSO_V2[type_dso]

    def test_resolution_ots_sur_cas_instruit(self):
        """Le cas K1 est le seul instruit, il doit remonter ses OTs."""
        from app.core.ot_resolver import ot_resolver
        from app.database import SessionLocal
        db = SessionLocal()
        try:
            ots = ot_resolver.get_ots(db, "K1", "SAT_TO_IP")
            assert len(ots) > 0
            assert all("ot" in o and "ordre" in o for o in ots)
        finally:
            db.close()


# Prédiction du modèle
@besoin_modele
class TestPrediction:

    def test_sortie_conforme_au_contrat(self):
        from app.core.classify_ml import classifier_dso_ml
        r = classifier_dso_ml("[DISTRIB-A-IPTV-CRE] Création AZUR TV HD", "Création IPTV métropole")
        for champ in ("type_dso", "sous_type", "confiance", "niveau_validation",
                      "raison", "cas_predit_v2"):
            assert champ in r

    def test_confiance_dans_les_bornes(self):
        from app.core.classify_ml import classifier_dso_ml
        r = classifier_dso_ml("Arrêt définitif du service", "Arrêt de diffusion")
        assert 0 <= r["confiance"] <= 100

    def test_aucune_hallucination_possible(self):
        from app.core.classify_ml import classifier_dso_ml, MAPPING_CAS_VERS_TYPE_DSO
        r = classifier_dso_ml("azerty qwerty texte sans aucun sens metier", "xyz")
        assert r["cas_predit_v2"] in MAPPING_CAS_VERS_TYPE_DSO

    def test_deterministe(self):
        """Pour un même texte, la sortie est toujours identique."""
        from app.core.classify_ml import classifier_dso_ml
        a = classifier_dso_ml("Arrêt de la chaîne AZUR TV HD", "Arrêt définitif")
        b = classifier_dso_ml("Arrêt de la chaîne AZUR TV HD", "Arrêt définitif")
        assert a["cas_predit_v2"] == b["cas_predit_v2"]
        assert a["confiance"] == b["confiance"]

    def test_sous_type_toujours_vide(self):
        from app.core.classify_ml import classifier_dso_ml
        r = classifier_dso_ml("Renommage OCEAN TV KIDS en OCEAN TV JUNIOR", "Renommage IPTV")
        assert r["sous_type"] == ""


# Intégration : point d'entrée HTTP
@besoin_modele
class TestIntegrationAPI:

    @pytest.fixture(scope="class")
    def client(cls):
        from app.main import creer_app
        application = creer_app()
        application.config.update(TESTING=True)
        return application.test_client()

    def test_liste_des_types(self, client):
        r = client.get("/api/dso/types")
        assert r.status_code == 200
        assert "K1" in r.get_json()

    def test_classification_complete(self, client):
        r = client.post("/api/dso/classifier", json={
            "titre": "[DISTRIB-A-IPTV-CRE] Création de la chaîne AZUR TV HD",
            "description": "Création d'un service IPTV pour AZUR TV HD en métropole.",
            "commentaire": "",
        })
        assert r.status_code == 200
        d = r.get_json()
        for champ in ("type_dso", "confiance", "complexite", "niveau_validation",
                      "programmes", "ots", "nb_ots", "duree_sec"):
            assert champ in d, f"champ {champ} absent de la réponse"

    def test_journalisation_effective(self, client):
        """Chaque classification doit produire une entrée de journal."""
        r = client.post("/api/dso/classifier", json={
            "titre": "Arrêt du service SPORT ARENA",
            "description": "Arrêt définitif de la diffusion.",
            "commentaire": "",
        })
        assert r.get_json().get("log_id") is not None

    def test_correction_sans_identifiant_refusee(self, client):
        r = client.post("/api/dso/corriger", json={})
        assert r.status_code == 400

    def test_statistiques_disponibles(self, client):
        r = client.get("/api/dso/statistiques")
        assert r.status_code == 200
