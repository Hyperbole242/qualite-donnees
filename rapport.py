import base64
import io
import os

import matplotlib
matplotlib.use("Agg")  # pas de fenêtre, on enregistre juste des images
import matplotlib.pyplot as plt

from controles import (charger, controle_unicite, controle_validite,
                       controle_coherence)
from corrections import corriger


def figure_en_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=100)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def boxplot_avant_apres(brut, propre, colonne):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.5))
    axes[0].boxplot(brut[colonne].dropna())
    axes[0].set_title(f"{colonne} : avant")
    axes[1].boxplot(propre[colonne].dropna())
    axes[1].set_title(f"{colonne} : après")
    return figure_en_base64(fig)


def generer_rapport(brut, propre, journal):
    validite = controle_validite(brut)
    resume = {
        "Lignes (fichier brut)": len(brut),
        "Lignes (fichier corrigé)": len(propre),
        "Valeurs manquantes": int(brut.isna().sum().sum()),
        "Doublons": len(controle_unicite(brut)),
        "Âges impossibles": len(validite["age_impossible"]),
        "Salaires impossibles": len(validite["salaire_impossible"]),
        "Emails invalides": len(validite["email_invalide"]),
        "Dates incohérentes": len(controle_coherence(brut)),
        "Valeurs aberrantes plafonnées":
            int((journal["action"] == "plafonnement").sum()),
    }
    tableau_resume = "".join(
        f"<tr><td>{k}</td><td><b>{v}</b></td></tr>" for k, v in resume.items()
    )

    img_age = boxplot_avant_apres(brut, propre, "age")
    img_sal = boxplot_avant_apres(brut, propre, "salaire")

    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Rapport de qualité des données</title>
<style>
 body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 30px auto; padding: 0 15px; }}
 table {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
 th, td {{ border: 1px solid #ccc; padding: 6px 8px; text-align: left; }}
 th {{ background: #f0f0f0; }}
 img {{ max-width: 100%; }}
</style></head><body>
<h1>Rapport de qualité des données</h1>
<h2>1. Résumé</h2>
<table>{tableau_resume}</table>
<h2>2. Distribution avant / après correction</h2>
<img src="data:image/png;base64,{img_age}">
<img src="data:image/png;base64,{img_sal}">
<h2>3. Journal des corrections ({len(journal)} opérations)</h2>
{journal.to_html(index=False, border=0)}
</body></html>"""


if __name__ == "__main__":
    brut = charger()
    propre, journal = corriger(brut)
    os.makedirs("rapport", exist_ok=True)
    with open("rapport/rapport_qualite.html", "w", encoding="utf-8") as f:
        f.write(generer_rapport(brut, propre, journal))
    print("Rapport créé : rapport/rapport_qualite.html")