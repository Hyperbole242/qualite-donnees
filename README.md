# Qualité des données : détection et correction d'anomalies

Application Python qui examine un fichier de données, détecte
automatiquement les anomalies et produit un rapport de qualité.

## Fonctionnalités
- Contrôle de complétude, unicité, validité et cohérence
- Détection des valeurs aberrantes (IQR/Tukey, Z-score)
- Corrections proposées et rapport des erreurs
- Interface web Streamlit

## Technologies
Python, Pandas, NumPy, Matplotlib, Streamlit

## Installation
git clone <https://github.com/Hyperbole242/qualite-donnees.git>
cd qualite-donnees
python -m venv venv
source venv/bin/activate   # Windows : venv\Scripts\activate
pip install -r requirements.txt

## Auteur
Osias MIERE, LP-ABD, ESGAE