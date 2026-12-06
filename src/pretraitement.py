"""Fonctions de prétraitement du texte, partagées entre les notebooks.

Utilisé par :
- 02_preparation.ipynb (phase 3 : nettoyage des critiques du jeu de données)
- 05_deploiement.ipynb (phase 6 : nettoyage des nouvelles critiques avant prédiction)

Les nouvelles critiques doivent être nettoyées EXACTEMENT comme les données
d'entraînement, sinon le vectoriseur TF-IDF ne reconnaîtrait pas les mêmes termes.
"""

import re

import nltk
from nltk.corpus import stopwords
from nltk.stem.snowball import FrenchStemmer

nltk.download("stopwords", quiet=True)

# Mots de négation : ils inversent le sens d'une phrase ("bon" / "pas bon"),
# on ne doit donc PAS les supprimer, même s'ils sont dans la liste NLTK.
negations = {"ne", "pas", "ni", "plus", "jamais", "rien", "aucun", "aucune", "sans", "personne"}

# Mots vides français de NLTK, privés des négations
stop_fr = set(stopwords.words("french")) - negations

# Raciniseur français (créé une seule fois, réutilisé pour chaque mot)
stemmer = FrenchStemmer()


def nettoyer(texte):
    """Nettoie une critique et renvoie une chaîne de racines séparées par des espaces."""
    texte = texte.lower()                                     # 1. minuscules
    texte = re.sub(r"http\S+|www\.\S+", " ", texte)           # 2. supprimer les URL
    texte = re.sub(r"<.*?>", " ", texte)                      # 3. supprimer les balises HTML
    texte = re.sub(r"\bn['’]", "ne ", texte)                  # 4. "n'est" → "ne est" (garder la négation)
    texte = re.sub(r"[^a-zàâäçéèêëîïôöûùüÿœæ\s]", " ", texte)  # 5. garder seulement les lettres
    mots = texte.split()                                      # 6. découper en mots (tokenisation)
    mots = [stemmer.stem(m) for m in mots                     # 7. racinisation
            if m not in stop_fr and len(m) > 1]               #    + retrait des mots vides et des lettres isolées
    return " ".join(mots)
