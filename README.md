# 🧹 Qualité des données : détection et correction d'anomalies

Application Python qui examine un fichier de données, détecte automatiquement
les anomalies, propose des corrections et produit un rapport de qualité.

🔗 **Application en ligne :** https://qualite-donnees-4yibxojrknwnnujxt8kivr.streamlit.app

> Projet réalisé dans le cadre du devoir L3-ABD, Sujet 2 :
> *Développement d'un système intelligent de détection et de correction des
> anomalies dans une base de données.*

---

## 1. Concepts de qualité des données

La **qualité des données** mesure à quel point un jeu de données est fiable
et utilisable pour des analyses et des décisions. Quatre dimensions sont contrôlées :

| Dimension | Question posée | Exemple dans le projet |
|---|---|---|
| **Complétude** | Les valeurs attendues sont-elles présentes ? | Âge, salaire, ville ou email manquants |
| **Validité** | Les valeurs respectent-elles les règles et formats ? | Âge de 250 ans, salaire négatif, email mal formé |
| **Cohérence** | Les données ne se contredisent-elles pas entre elles ? | Dernière commande antérieure à l'inscription |
| **Unicité** | Chaque enregistrement n'apparaît-il qu'une fois ? | Lignes en double |

## 2. Valeur impossible, aberrante ou légitime

- **Impossible** : viole une règle métier, quelle que soit la distribution
  (âge de −5 ou 250 ans, salaire négatif). C'est forcément une erreur.
- **Aberrante** : très éloignée du reste des données, signalée à la fois par
  l'IQR et par le Z-score (par exemple un salaire de 7 millions). Elle est
  suspecte, mais pas forcément fausse.
- **Légitime** : plausible, même si elle est élevée ou basse. Un salaire élevé
  n'est pas une erreur en soi : il ne doit pas être supprimé automatiquement.

## 3. Techniques de détection

- **Règle de Tukey (IQR)** : une valeur est suspecte si elle sort de
  `[Q1 − 1,5 × IQR ; Q3 + 1,5 × IQR]`. Méthode robuste aux valeurs extrêmes.
- **Z-score** : une valeur est suspecte si `|z| > 3`, c'est-à-dire à plus de
  3 écarts-types de la moyenne. Sensible aux extrêmes, qui gonflent l'écart-type.
- **Règles de validation** : bornes métier (âge entre 1 et 120, salaire > 0),
  expression régulière pour les emails, comparaison de dates.
- Les statistiques sont calculées **sans** les valeurs impossibles, pour ne pas
  fausser les bornes.

## 4. Stratégie de correction

| Problème | Correction | Justification |
|---|---|---|
| Doublon | Suppression | Sans risque |
| Valeur impossible | Mise à vide puis imputation par la médiane | La vraie valeur est inconnue |
| Valeur aberrante | Plafonnement à la borne de Tukey | On garde la ligne en limitant son effet |
| Valeur manquante (numérique) | Imputation par la médiane | Moins sensible aux extrêmes que la moyenne |
| Ville manquante | Remplacée par « Inconnue » | Valeur catégorielle |
| Email invalide, date incohérente | Mise à vide | Impossible de deviner la bonne valeur |

Le fichier brut n'est **jamais modifié** : chaque correction est notée dans un
**journal** (avant, après, action, raison).

## 5. Fonctionnalités

- Génération d'un jeu de données avec erreurs volontaires
- Contrôles de complétude, validité, cohérence et unicité
- Détection des valeurs aberrantes (IQR/Tukey et Z-score)
- Corrections automatiques avec journal détaillé
- Rapport HTML avec graphiques avant/après
- Application web Streamlit : chargement d'un CSV, résultats, téléchargements

## 6. Structure du projet

```
qualite-donnees/
├── app.py                 # Application Streamlit
├── controles.py           # Contrôles de qualité
├── anomalies.py           # Détection et classification (IQR, Z-score)
├── corrections.py         # Règles de correction et journal
├── rapport.py             # Génération du rapport HTML
├── generer_donnees.py     # Création du jeu de données avec erreurs
├── data/
│   ├── clients_bruts.csv
│   ├── clients_corriges.csv
│   └── journal_corrections.csv
├── rapport/
│   └── rapport_qualite.html
├── requirements.txt
└── README.md
```

## 7. Installation et utilisation

```bash
git clone <url-du-depot>
cd qualite-donnees
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / Mac
pip install -r requirements.txt
```

Lancer chaque étape :

```bash
python generer_donnees.py      # crée data/clients_bruts.csv
python controles.py            # affiche les contrôles
python anomalies.py            # classe les valeurs numériques
python corrections.py          # produit le fichier corrigé et le journal
python rapport.py              # génère rapport/rapport_qualite.html
streamlit run app.py           # lance l'application web
```

## 8. Limites et pistes d'amélioration

- L'application attend les colonnes du fichier d'exemple
  (`id, nom, age, salaire, ville, email, date_inscription, date_derniere_commande`).
- Les règles de validation sont écrites en dur ; elles pourraient être rendues
  configurables depuis l'interface.
- Le Z-score est sensible aux valeurs extrêmes ; une variante robuste
  (Z-score modifié avec la médiane) pourrait être ajoutée.

## 9. Technologies

Python · Pandas · NumPy · Matplotlib · Streamlit · Git/GitHub

## 10. Auteur

**Osias MIERE**, LP-ABD, ESGAE (Brazzaville)