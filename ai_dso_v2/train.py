# train.py
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score, f1_score, classification_report,
    confusion_matrix, ConfusionMatrixDisplay,
)
from sklearn.model_selection import (
    train_test_split, GridSearchCV, cross_val_score, StratifiedKFold,
)
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
import numpy as np
import re

from preprocessing import charger_dataset

MODELS_DIR = Path(__file__).resolve().parent / "models"
MODELS_DIR.mkdir(exist_ok=True)


REGLES = [
    (r"renomm|devient|chang\w* de nom",                              "Renommage"),
    (r"arr[\u00eae]t|stop|cessation|d[\u00e9e]sactiv|fin de diffusion",    "Arr\u00eat"),
    (r"captation|reprise du signal|transpondeur|changement de source", "Changement de captation"),
    (r"scrambl|cryptage|mutualis|time.?shift|drom|retard",            "Autre"),
    (r"cr[\u00e9e]ation|cr[\u00e9e]er|ouverture|mise en service|nouveau service", "Creation"),
]


def predire_par_regles(textes):
    """Classifieur a base de regles, utilise comme reference de comparaison."""
    sorties = []
    for texte in textes:
        t = str(texte).lower()
        trouve = "Creation"
        for motif, classe in REGLES:
            if re.search(motif, t):
                trouve = classe
                break
        sorties.append(trouve)
    return sorties


def evaluer_references(x_train_vec, y_train, x_test_vec, y_test, x_test_brut):
    """Établit trois références naives avant tout modèle appris."""
    resultats = {}

    for strategie, libelle in [
        ("most_frequent", "Référence - classe majoritaire"),
        ("stratified",    "Référence - tirage stratifié"),
    ]:
        modele = DummyClassifier(strategy=strategie, random_state=42)
        modele.fit(x_train_vec, y_train)
        y_pred = modele.predict(x_test_vec)
        resultats[libelle] = {
            "accuracy": accuracy_score(y_test, y_pred),
            "f1_macro": f1_score(y_test, y_pred, average="macro", zero_division=0),
        }

    y_pred = predire_par_regles(x_test_brut)
    resultats["Référence - règles mots-clés"] = {
        "accuracy": accuracy_score(y_test, y_pred),
        "f1_macro": f1_score(y_test, y_pred, average="macro", zero_division=0),
    }
    return resultats


def intervalle_confiance(accuracy, n, z=1.96):
    marge = z * np.sqrt(accuracy * (1 - accuracy) / n)
    return max(0.0, accuracy - marge), min(1.0, accuracy + marge), marge


def validation_croisee(x_brut, y, n_plis=5):
    """Validation croisée à n plis sur l'ensemble du corpus."""
    pipeline = make_pipeline(
        TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=2,
                                strip_accents="unicode", lowercase=True),
        LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42),
    )
    plis = StratifiedKFold(n_splits=n_plis, shuffle=True, random_state=42)
    acc = cross_val_score(pipeline, x_brut, y, cv=plis, scoring="accuracy")
    f1m = cross_val_score(pipeline, x_brut, y, cv=plis, scoring="f1_macro")
    return {
        "accuracy_moyenne": acc.mean(), "accuracy_ecart_type": acc.std(),
        "accuracy_min": acc.min(), "accuracy_max": acc.max(),
        "f1_macro_moyenne": f1m.mean(), "f1_macro_ecart_type": f1m.std(),
        "n_plis": n_plis,
    }


def entrainer_random_forest(x_train, y_train):
    grille = {
        "n_estimators":     [200, 400],
        "max_depth":        [None, 20, 40],
        "min_samples_leaf": [1, 2],
    }
    rf = RandomForestClassifier(class_weight="balanced", random_state=42)
    recherche = GridSearchCV(rf, grille, cv=3, scoring="f1_macro", n_jobs=-1)
    recherche.fit(x_train, y_train)
    print(f"[Random Forest] Meilleurs hyperparamètres : {recherche.best_params_}")
    return recherche.best_estimator_


def entrainer_logistic_regression(x_train, y_train):
    lr = LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42)
    lr.fit(x_train, y_train)
    return lr


def evaluer(nom, modele, x_test, y_test, classes):
    y_pred = modele.predict(x_test)
    acc         = accuracy_score(y_test, y_pred)
    f1_macro    = f1_score(y_test, y_pred, average="macro", zero_division=0)
    f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    rapport     = classification_report(y_test, y_pred, zero_division=0)

    print(f"\n{'='*60}\n{nom}\n{'='*60}")
    print(f"Accuracy       : {acc:.3f}")
    print(f"F1-score macro : {f1_macro:.3f}")
    print(f"F1-score pondéré : {f1_weighted:.3f}")
    print(rapport)

    cm = confusion_matrix(y_test, y_pred, labels=classes)
    fig, ax = plt.subplots(figsize=(9, 8))
    ConfusionMatrixDisplay(cm, display_labels=classes).plot(
        ax=ax, xticks_rotation=45, cmap="Greens", colorbar=False
    )
    plt.title(f"Matrice de confusion - {nom}")
    plt.tight_layout()
    chemin_fig = MODELS_DIR / f"matrice_confusion_{nom.lower().replace(' ', '_')}.png"
    plt.savefig(chemin_fig, dpi=150)
    plt.close(fig)

    return {
        "accuracy": acc, "f1_macro": f1_macro, "f1_weighted": f1_weighted,
        "rapport": rapport, "figure": chemin_fig.name,
    }


def main():
    df = charger_dataset()
    classes = sorted(df["cas"].unique())
    print(f"{len(df)} DSO - {len(classes)} classes : {classes}")

    x_train, x_test, y_train, y_test = train_test_split(
        df["texte"], df["cas"],
        test_size=0.3, random_state=42, stratify=df["cas"],
    )
    print(f"Train : {len(x_train)} | Test : {len(x_test)}")

    vectorizer  = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=2,
                                strip_accents="unicode", lowercase=True)
    x_train_vec = vectorizer.fit_transform(x_train)
    x_test_vec  = vectorizer.transform(x_test)

    references = evaluer_references(x_train_vec, y_train, x_test_vec, y_test, x_test)
    print("\nRéférences naives (jeu de test)")
    for nom, r in references.items():
        print(f"  {nom:35s} accuracy={r['accuracy']:.3f}  F1 macro={r['f1_macro']:.3f}")

    rf = entrainer_random_forest(x_train_vec, y_train)
    lr = entrainer_logistic_regression(x_train_vec, y_train)

    resultats = {}
    resultats["Random Forest"]       = evaluer("Random Forest", rf, x_test_vec, y_test, classes)
    resultats["Logistic Regression"] = evaluer("Logistic Regression", lr, x_test_vec, y_test, classes)

    meilleur_nom = max(resultats, key=lambda k: resultats[k]["f1_macro"])
    print(f"\nMeilleur modèle (F1 macro) : {meilleur_nom}")

    # qu'il serait fautif de taire.
    acc_best = resultats[meilleur_nom]["accuracy"]
    borne_basse, borne_haute, marge = intervalle_confiance(acc_best, len(y_test))
    print(f"Accuracy {acc_best:.3f} sur {len(y_test)} observations "
          f"-> IC 95% [{borne_basse:.3f} ; {borne_haute:.3f}] (+/- {marge*100:.1f} points)")

    print("\nValidation croisée à 5 plis en cours...")
    cv = validation_croisee(df["texte"], df["cas"])
    print(f"  Accuracy : {cv['accuracy_moyenne']:.3f} +/- {cv['accuracy_ecart_type']:.3f} "
          f"(min {cv['accuracy_min']:.3f}, max {cv['accuracy_max']:.3f})")
    print(f"  F1 macro : {cv['f1_macro_moyenne']:.3f} +/- {cv['f1_macro_ecart_type']:.3f}")

    vectorizer_prod  = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=2,
                                strip_accents="unicode", lowercase=True)
    x_full_vec       = vectorizer_prod.fit_transform(df["texte"])
    meilleur_modele  = rf if meilleur_nom == "Random Forest" else lr
    ModeleClasse     = type(meilleur_modele)
    modele_prod      = ModeleClasse(**meilleur_modele.get_params())
    modele_prod.fit(x_full_vec, df["cas"])

    joblib.dump(vectorizer_prod, MODELS_DIR / "tfidf_vectorizer.joblib")
    joblib.dump(modele_prod,     MODELS_DIR / "modele_final.joblib")
    joblib.dump(rf,              MODELS_DIR / "random_forest.joblib")
    joblib.dump(lr,              MODELS_DIR / "logistic_regression.joblib")

    with open(MODELS_DIR / "rapport_evaluation.txt", "w", encoding="utf-8") as f:
        f.write(f"Dataset : {len(df)} DSO - {len(classes)} classes\n")
        f.write(f"Train : {len(x_train)} | Test : {len(x_test)}\n\n")

        f.write(f"{'='*60}\nRÉFÉRENCES NAIVES (jeu de test)\n{'='*60}\n")
        f.write("Point de comparaison obligatoire : sans elles, l'accuracy du\n")
        f.write("modèle appris n'est pas interprétable.\n\n")
        f.write(f"{'Méthode':38s} {'Accuracy':>9s} {'F1 macro':>9s}\n")
        for nom, r in references.items():
            f.write(f"{nom:38s} {r['accuracy']:>9.3f} {r['f1_macro']:>9.3f}\n")
        for nom, res in resultats.items():
            f.write(f"{nom:38s} {res['accuracy']:>9.3f} {res['f1_macro']:>9.3f}\n")
        f.write("\n")
        for nom, res in resultats.items():
            f.write(f"{'='*60}\n{nom}\n{'='*60}\n")
            f.write(f"Accuracy         : {res['accuracy']:.3f}\n")
            f.write(f"F1-score macro   : {res['f1_macro']:.3f}\n")
            f.write(f"F1-score pondéré : {res['f1_weighted']:.3f}\n\n")
            f.write(res["rapport"])
            f.write("\n\n")
        f.write(f"{'='*60}\nROBUSTESSE DU RÉSULTAT\n{'='*60}\n")
        f.write(f"Accuracy sur le jeu de test : {acc_best:.3f} (n = {len(y_test)})\n")
        f.write(f"Intervalle de confiance 95% : [{borne_basse:.3f} ; {borne_haute:.3f}] "
                f"soit +/- {marge*100:.1f} points\n\n")
        f.write(f"Validation croisée à {cv['n_plis']} plis sur l'ensemble du corpus :\n")
        f.write(f"  Accuracy : moyenne {cv['accuracy_moyenne']:.3f}, "
                f"écart-type {cv['accuracy_ecart_type']:.3f}, "
                f"min {cv['accuracy_min']:.3f}, max {cv['accuracy_max']:.3f}\n")
        f.write(f"  F1 macro : moyenne {cv['f1_macro_moyenne']:.3f}, "
                f"écart-type {cv['f1_macro_ecart_type']:.3f}\n\n")

        f.write(f"Modèle retenu (meilleur F1 macro) : {meilleur_nom}\n")
        f.write("Modèle de production (models/modele_final.joblib) réentraîné sur 100% des données.\n")
        f.write("Les métriques ci-dessus sont celles du modèle évalué sur le jeu de test,\n")
        f.write("PAS celles du modèle de production (qui a vu toutes les données).\n")

    print(f"\nArtefacts sauvegardés dans {MODELS_DIR}")


if __name__ == "__main__":
    main()
