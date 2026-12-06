"""Pipeline de déploiement : analyse d'une nouvelle critique de film.

Utilisé par :
- 06_deploiement.ipynb (phase 6 : démonstration et tests)
- app.py (interface web Streamlit)

Pipeline pour une critique :
    texte brut → nettoyage (pretraitement.py) → vecteur TF-IDF → Régression Logistique
    → sentiment + probabilité + mots qui ont influencé la décision
    → si négatif : thème de plainte le plus proche (K-Means)
"""

from pathlib import Path

import joblib
import pandas as pd

from pretraitement import nettoyer

MODELES = Path(__file__).resolve().parent.parent / "models"   # dossier models/ à la racine du projet

# Objets entraînés pendant les phases 3 et 4 (chargés une seule fois)
VECTORISEUR = joblib.load(MODELES / "vectorizer.joblib")         # TF-IDF (phase 3)
MODELE = joblib.load(MODELES / "modele_final.joblib")            # Régression Logistique, C = 2 (phase 4)
PLAINTES = joblib.load(MODELES / "kmeans_plaintes.joblib")       # K-Means des plaintes (phase 4, partie B)

TERMES = VECTORISEUR.get_feature_names_out()
COEFFICIENTS = MODELE.coef_[0]


def theme_plainte(texte_nettoye):
    """Renvoie le nom du thème de plainte (K-Means) le plus proche d'une critique déjà nettoyée."""
    x = PLAINTES["vectoriseur"].transform([texte_nettoye])
    if x.nnz == 0:  # aucun terme du vocabulaire des plaintes : K-Means n'aurait aucune information
        return "Thème indéterminé"
    groupe = int(PLAINTES["kmeans"].predict(x)[0])
    return PLAINTES["noms_themes"][groupe]


def analyser(critique, nb_mots=8):
    """Analyse complète d'une critique : sentiment, probabilité, mots influents et thème de plainte."""
    texte_nettoye = nettoyer(critique)                     # 1. même nettoyage qu'en phase 3
    x = VECTORISEUR.transform([texte_nettoye])             # 2. transform (jamais fit !)
    proba_positif = MODELE.predict_proba(x)[0, 1]          # 3. probabilité d'être positive
    sentiment = "Positif" if proba_positif >= 0.5 else "Négatif"

    # 4. Contribution de chaque terme = poids TF-IDF dans la critique × coefficient du modèle
    contributions = pd.Series(x.data * COEFFICIENTS[x.indices], index=TERMES[x.indices])
    contributions = contributions.reindex(contributions.abs().sort_values(ascending=False).index).head(nb_mots)

    # 5. Si la critique est négative : de quoi se plaint-elle ?
    theme = theme_plainte(texte_nettoye) if sentiment == "Négatif" else None

    return {
        "critique": critique,
        "texte_nettoye": texte_nettoye,
        "proba_positif": float(proba_positif),
        "sentiment": sentiment,
        "contributions": contributions,
        "theme": theme,
    }


def predire(critiques):
    """Analyse une liste de critiques et renvoie un tableau récapitulatif."""
    lignes = []
    for c in critiques:
        r = analyser(c)
        lignes.append({
            "Critique": c,
            "Probabilité positif": round(r["proba_positif"], 3),
            "Sentiment": "Positif 😊" if r["sentiment"] == "Positif" else "Négatif 😞",
            "Thème de plainte": r["theme"] or "",
        })
    return pd.DataFrame(lignes)
