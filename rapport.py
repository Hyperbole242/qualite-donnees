import base64
import html
import io
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from controles import (charger, controle_unicite, controle_validite,
                       controle_coherence)
from corrections import corriger
from style import CSS

COULEURS_ACTIONS = {
    "suppression": "#dc2626",
    "mise à vide": "#ea580c",
    "plafonnement": "#7c3aed",
    "imputation": "#2563eb",
}


def figure_en_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def boxplot_avant_apres(brut, propre, colonne, titre):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, data, nom, couleur in [
        (axes[0], brut[colonne].dropna(), "avant", "#fca5a5"),
        (axes[1], propre[colonne].dropna(), "après", "#86efac"),
    ]:
        bp = ax.boxplot(data, patch_artist=True, widths=0.5)
        bp["boxes"][0].set_facecolor(couleur)
        bp["medians"][0].set_color("#1e293b")
        ax.set_title(f"{titre} : {nom}", fontsize=11, weight="bold")
        ax.set_xticks([])
        ax.grid(axis="y", alpha=0.3)
        for cote in ("top", "right"):
            ax.spines[cote].set_visible(False)
    fig.tight_layout()
    return figure_en_base64(fig)


def pastille(action):
    couleur = "#64748b"
    for cle, c in COULEURS_ACTIONS.items():
        if action.startswith(cle):
            couleur = c
    return f'<span class="badge" style="background:{couleur}">{html.escape(action)}</span>'


def cellule(v):
    if pd.isna(v):
        return '<span class="vide">—</span>'
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d")
    try:
        x = float(v)
        return f"{x:,.0f}".replace(",", " ") if abs(x) >= 100 else f"{x:g}"
    except (TypeError, ValueError):
        return html.escape(str(v))


def tableau_journal(journal):
    lignes = []
    for _, r in journal.iterrows():
        lignes.append(
            f"<tr><td>{int(r['id'])}</td><td>{html.escape(str(r['colonne']))}</td>"
            f"<td>{cellule(r['avant'])}</td><td>{cellule(r['apres'])}</td>"
            f"<td>{pastille(str(r['action']))}</td>"
            f"<td>{html.escape(str(r['raison']))}</td></tr>"
        )
    return ("<table class='journal'><thead><tr><th>ID</th><th>Colonne</th>"
            "<th>Avant</th><th>Après</th><th>Action</th><th>Raison</th></tr>"
            "</thead><tbody>" + "".join(lignes) + "</tbody></table>")


def carte(valeur, libelle, classe=""):
    return (f'<div class="carte {classe}"><div class="n">{valeur}</div>'
            f'<div class="l">{libelle}</div></div>')


def generer_rapport(brut, propre, journal):
    v = controle_validite(brut)
    cartes = "".join([
        carte(len(brut), "Lignes (brut)"),
        carte(len(propre), "Lignes (corrigé)", "vert"),
        carte(int(brut.isna().sum().sum()), "Valeurs manquantes", "orange"),
        carte(len(controle_unicite(brut)), "Doublons", "rouge"),
        carte(len(v["age_impossible"]) + len(v["salaire_impossible"]),
              "Valeurs impossibles", "rouge"),
        carte(len(v["email_invalide"]), "Emails invalides", "orange"),
        carte(len(controle_coherence(brut)), "Dates incohérentes", "orange"),
        carte(int((journal["action"] == "plafonnement").sum()),
              "Aberrantes plafonnées"),
    ])
    img_age = boxplot_avant_apres(brut, propre, "age", "Âge")
    img_sal = boxplot_avant_apres(brut, propre, "salaire", "Salaire")
    date = datetime.now().strftime("%d/%m/%Y à %H:%M")

    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rapport de qualité des données</title>
<style>{CSS}</style></head><body>
<header><h1>Rapport de qualité des données</h1>
<p>Détection et correction automatiques des anomalies · généré le {date}</p>
</header>
<main>
<section><h2>1. Résumé</h2><div class="cartes">{cartes}</div></section>
<section><h2>2. Distributions avant / après correction</h2>
<img src="data:image/png;base64,{img_age}" alt="Âge">
<img src="data:image/png;base64,{img_sal}" alt="Salaire"></section>
<section><h2>3. Journal des corrections ({len(journal)} opérations)</h2>
<div class="scroll">{tableau_journal(journal)}</div></section>
</main>
<footer>Projet L3-ABD · Pandas, NumPy, Matplotlib</footer>
</body></html>"""


if __name__ == "__main__":
    brut = charger()
    propre, journal = corriger(brut)
    os.makedirs("rapport", exist_ok=True)
    with open("rapport/rapport_qualite.html", "w", encoding="utf-8") as f:
        f.write(generer_rapport(brut, propre, journal))
    print("Rapport créé : rapport/rapport_qualite.html")