# AI DSO

Classification automatique des demandes de service et d'operation (DSO) et
generation des ordres de travail associes.

Projet de these professionnelle, Mastere 2 Data et IA, Nexa Digital School.
Alternance chez Globecast France, fevrier a aout 2026. Ayoub TAOUSSI.


## Note sur les donnees

Les donnees reelles utilisees pendant le projet appartiennent a Globecast et
n'ont pas ete autorisees a la diffusion. Elles ne figurent pas dans cette
archive.

Les resultats presentes dans le memoire ont ete obtenus sur le corpus reel, en
interne. Le rapport d'evaluation correspondant est reproduit ci-dessous.

Un jeu de donnees fictif est fourni pour pouvoir lancer l'application et
l'entrainement. Il reprend la structure du probleme (cinq classes, meme
repartition, meme vocabulaire metier) sans contenir aucune donnee reelle.

Ses metriques sont proches de 1,00 et n'ont aucune valeur d'evaluation : le
modele y retrouve des motifs introduits artificiellement par le generateur.
Les vrais chiffres sont ceux du corpus reel, rappeles plus bas.

## Resultats obtenus sur le corpus reel

| Methode | Accuracy | F1 macro |
|---|---|---|
| Reference, classe majoritaire | 0,473 | 0,128 |
| Reference, tirage stratifie | 0,350 | 0,236 |
| Reference, regles mots-cles | 0,591 | 0,644 |
| Regression logistique | 0,931 | 0,885 |
| Foret aleatoire (retenue) | 0,941 | 0,894 |

Intervalle de confiance a 95 % : 0,908 a 0,973, soit plus ou moins 3,2 points.
Validation croisee a cinq plis : accuracy 0,930 avec un ecart-type de 0,019,
F1 macro 0,899 avec un ecart-type de 0,030.

Detail par classe du modele retenu :

| Classe | Precision | Rappel | F1 | Effectif test |
|---|---|---|---|---|
| Arret | 0,97 | 0,97 | 0,97 | 33 |
| Autre | 0,86 | 0,94 | 0,90 | 32 |
| Changement de captation | 0,85 | 0,89 | 0,87 | 37 |
| Creation | 1,00 | 0,97 | 0,98 | 96 |
| Renommage | 1,00 | 0,60 | 0,75 | 5 |

## Contenu

Trois applications qui partagent la meme base de donnees.

| Dossier | Role | Techno | Port |
| referentiel-ot | Administration du referentiel des ordres de travail | FastAPI | 8000 |
| ai_dso | Version 1, classification par LLM local | FastAPI | 8001 |
| ai_dso_v2 | Version 2, classification par modele supervise | Flask | 8002 |

Les deux versions peuvent tourner en parallele. Elles lisent la meme base
referentiel-ot/data.db et le meme catalogue CMS_.xlsx.


## Prerequis

- Python 3.11 ou plus
- Ollama avec le modele mistral (obligatoire pour les deux versions)
- Un navigateur

Environ 6 Go d'espace disque, dont 4 Go pour le modele.


## Installation

    python -m venv .venv
    .venv\Scripts\activate          (Windows)
    source .venv/bin/activate       (Linux ou Mac)

    pip install -r referentiel-ot/requirements.txt
    pip install -r ai_dso/requirements.txt
    pip install -r ai_dso_v2/requirements.txt

Pour Ollama :

    ollama pull mistral
    ollama serve

Ollama est necessaire dans les deux versions. En V1 il fait la classification
et l'extraction, en V2 il ne fait plus que l'extraction des noms de programmes
mentionnes dans la DSO, la classification etant assuree par le modele
supervise. Sans Ollama, la V2 demarre mais aucune chaine n'est detectee.


## Lancement

Trois terminaux, environnement virtuel active dans chacun.

    cd referentiel-ot && python run.py    puis http://127.0.0.1:8000/web/ots
    cd ai_dso && python run.py            puis http://127.0.0.1:8001/
    cd ai_dso_v2 && python run.py         puis http://127.0.0.1:8002/web/classify

Les deux versions repondent aussi sur / et sur /web/classify.

Il n'y a pas d'authentification, l'application est prevue pour un usage local
sur un poste de travail. C'est une limite connue, a corriger avant tout
deploiement partage.


## Base de donnees

La base referentiel-ot/data.db est fournie remplie. Pour verifier son contenu :

    cd referentiel-ot
    python check_db.py

Pour la reconstruire depuis le dump :

    sqlite3 data.db < referentiel_ot.sql

Ou sans sqlite3 en ligne de commande :

    python -c "import sqlite3; sqlite3.connect('data.db').executescript(open('referentiel_ot.sql', encoding='utf-8').read())"


## Entrainement du modele

    cd ai_dso_v2
    python train.py

Produit dans models/ le vectoriseur, le modele final, les deux modeles
compares, les matrices de confusion et rapport_evaluation.txt.

Le rapport contient trois references naives (classe majoritaire, tirage
stratifie, regles mots-cles). Sans elles le score du modele n'est pas
interpretable.

Le modele livre est reentraine sur 100% des donnees, mais les performances
annoncees restent celles mesurees sur le jeu de test. Les deux ne doivent pas
etre confondues.


## Tests

    cd ai_dso_v2
    pytest -v

34 tests : nettoyage du texte, normalisation des libelles, chargement du
corpus, seuils de complexite et de routage, table de correspondance,
determinisme du modele, endpoints HTTP.


## Mesure de l'indexation

    cd referentiel-ot
    python benchmark_index.py

Mesure le temps de la requete de resolution des OT avec et sans index, a la
volumetrie actuelle puis a la volumetrie cible. Le gain est negligeable sur le
petit jeu et depasse 95% a l'echelle reelle. Les mesures se font sur des copies
temporaires, data.db n'est pas modifiee.


## Endpoints de la V2

| Methode | Chemin | Role |
|---|---|---|
| POST | /api/dso/classifier | Pipeline complet |
| GET | /api/dso/types | Types et sous-types |
| GET | /api/dso/sous_cas | Resolution des OT apres correction |
| POST | /api/dso/match_programme | Rapprochement catalogue |
| GET | /api/dso/search_services | Recherche dans le catalogue |
| POST | /api/dso/corriger | Enregistre une correction utilisateur |
| GET | /api/dso/statistiques | Taux d'acceptation, duree moyenne |






## 🌐 Démonstration en ligne

Les trois composants développés dans le cadre du projet sont accessibles en ligne afin de permettre de tester la solution directement depuis un navigateur, sans installation locale.

| Composant                    | Description                                                                                                                                                                                    | Accès                                                                    |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| **V1 – Approche LLM**        | Première version reposant sur un LLM exécuté localement avec Ollama. L'interface est accessible en ligne, mais le moteur LLM n'est pas disponible sur l'environnement de démonstration Render. | [Accéder à la V1](https://ai-dso-v1.onrender.com/)                       |
| **V2 – Approche supervisée** | Version basée sur un modèle de Machine Learning supervisé, avec mécanisme de repli sur le catalogue lorsque le moteur LLM n'est pas disponible.                                                | [Accéder à la V2](https://ai-dso-v2.onrender.com/)                       |
| **Référentiel métier OT**    | Interface de consultation du référentiel reliant les cas métier, sous-cas et ordres de travail (OT).                                                                                           | [Accéder au référentiel OT](https://referentiel-ot.onrender.com/web/ots) |

> **Limitation de la V1 :** la V1 s'appuie sur un modèle de langage exécuté localement via Ollama. L'hébergement de démonstration sur Render ne dispose pas de ce moteur local. L'interface V1 reste donc consultable, mais les fonctionnalités nécessitant le LLM ne sont pas opérationnelles dans cette version hébergée. Le fonctionnement complet de la V1 est présenté dans la démonstration locale du projet.




