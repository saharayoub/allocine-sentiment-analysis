# CinéSentiment : analyse de sentiment des critiques Allociné

Projet de **Text Mining** en Python, réalisé selon la méthodologie **CRISP-DM** (module « Fouille de données massives »).

À partir de **200 000 critiques de films** publiées sur Allociné, le projet :
- **prédit le sentiment** (positif / négatif) d'une critique : **94,1 % d'accuracy** sur le jeu de test ;
- identifie **de quoi se plaignent les spectateurs** mécontents : **6 thèmes de plainte** (K-Means) et des **règles d'association** entre les mots (Apriori) ;
- propose une **interface web** qui explique chaque prédiction.

![Interface CinéSentiment](docs/interface.png)

## Résultats principaux

| Étape | Résultat |
|---|---|
| Meilleur modèle | TF-IDF (mots + bigrammes) + Régression Logistique, C = 2 |
| Accuracy sur le test | **94,1 %** (F1 = 0,939) |
| Modèles comparés | Régression Logistique, SVM linéaire, Naive Bayes, Arbre de décision, chacun avec BoW et TF-IDF |
| Thèmes de plainte | histoire sans intérêt, réalisation et personnages, jeu d'acteurs et effets spéciaux, ennui, comédies pas drôles, rejet total |
| Règles d'association | « effets spéciaux » (lift ≈ 9), « mal joué », « mauvais acteurs » |

**Le choix décisif : garder les négations.** La liste de mots vides de NLTK contient « ne » et « pas » ; les supprimer transforme « pas bon » en « bon ». En les conservant et en ajoutant les bigrammes, le modèle apprend que « mal » est négatif (coefficient −6,8) mais que « **pas mal** » est positif (+6,5), et que « **pas terrible** » est très négatif (−7,7).

## Organisation du projet

```
├── app.py                  interface web (Streamlit)
├── requirements.txt        bibliothèques Python
├── notebooks/              une phase CRISP-DM par notebook
│   ├── 01_comprehension_donnees.ipynb   exploration, qualité, fuite de données, loi de Zipf
│   ├── 02_preparation.ipynb             nettoyage, négations, nuages de mots, BoW, TF-IDF
│   ├── 03_modelisation.ipynb            4 modèles × 2 représentations, réglage de C
│   ├── 04_themes_plaintes.ipynb         K-Means, ACP, règles d'association (Apriori)
│   ├── 05_evaluation.ipynb              évaluation finale, matrice de confusion, erreurs
│   └── 06_deploiement.ipynb             pipeline de prédiction et tests
├── src/
│   ├── pretraitement.py         nettoyage du texte (avec protection des négations)
│   └── analyse_sentiment.py     pipeline : nettoyage → TF-IDF → prédiction → explication → thème
├── models/                 modèles entraînés (.joblib), inclus : l'interface marche directement
├── data/
│   ├── raw/                données brutes Kaggle (à télécharger, voir ci-dessous)
│   └── processed/          données préparées, recréées par 02_preparation.ipynb
└── docs/                   image du README
```

## Données

Les données **ne sont pas incluses** dans le dépôt (le fichier `train.csv` dépasse la limite de taille de GitHub).
Elles proviennent du jeu Kaggle **[Allociné French Movie Reviews](https://www.kaggle.com/datasets/djilax/allocine-french-movie-reviews)**.

Pour exécuter les notebooks, télécharge-le et place les trois fichiers dans `data/raw/` :
```
data/raw/train.csv
data/raw/valid.csv
data/raw/test.csv
```

L'**interface web n'a pas besoin des données** : elle utilise les modèles déjà entraînés du dossier `models/`.

## Utilisation

1. Installer les bibliothèques :
   ```
   pip install -r requirements.txt
   ```
2. Lancer l'interface web :
   ```
   python -m streamlit run app.py
   ```
3. (Optionnel) Ré-exécuter les notebooks dans l'ordre, de 01 à 06, après avoir téléchargé les données. `02_preparation.ipynb` recrée les fichiers de `data/processed/` et les vectoriseurs de `models/`.

## À propos des fichiers `.npz` et `.joblib`

- Les **`.npz`** (dans `data/processed/`) sont les matrices TF-IDF et BoW : 159 444 critiques × 50 000 termes. Elles sont **creuses** (99,87 % de zéros) : le format `.npz` ne stocke que les valeurs non nulles, soit 100 Mo au lieu d'environ 64 Go. Les notebooks 03 à 05 les rechargent en quelques secondes au lieu de refaire le nettoyage.
- Les **`.joblib`** (dans `models/`) sont les objets entraînés (vectoriseurs, Régression Logistique, K-Means), réutilisés sans réentraînement.

## Outils

Python · pandas · NLTK · scikit-learn · SciPy · mlxtend · WordCloud · Matplotlib · Seaborn · Streamlit
