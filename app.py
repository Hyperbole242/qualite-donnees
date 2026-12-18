import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from anomalies import classifier
from controles import (charger, controle_completude, controle_coherence,
                       controle_unicite, controle_validite)
from corrections import corriger
from rapport import generer_rapport

COLONNES = ["id", "nom", "age", "salaire", "ville", "email",
            "date_inscription", "date_derniere_commande"]
FICHIER_EXEMPLE = "data/clients_bruts.csv"

st.set_page_config(page_title="Qualité des données", page_icon="🧹",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.hero { background:linear-gradient(135deg,#1e3a8a,#3b82f6); color:white;
        padding:28px 32px; border-radius:16px; margin-bottom:22px; }
.hero h1 { margin:0; font-size:2rem; color:white; }
.hero p { margin:6px 0 0; opacity:.9; }
div[data-testid="stMetric"] { background:white; border:1px solid #e2e8f0;
        border-radius:14px; padding:14px 18px;
        box-shadow:0 2px 6px rgba(15,23,42,.06); }
.step { background:white; border:1px solid #e2e8f0; border-radius:14px;
        padding:18px; height:100%; box-shadow:0 2px 6px rgba(15,23,42,.06); }
.step b { color:#1e3a8a; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🧹 Qualité des données</h1>
  <p>Détecte automatiquement les anomalies, propose des corrections
  et génère un rapport.</p>
</div>
""", unsafe_allow_html=True)


# ---------- fonctions utiles ----------
def lignes_problematiques(df):
    """Indices des lignes qui ont au moins un problème."""
    idx = set(df.index[df.isna().any(axis=1)])
    idx |= set(controle_unicite(df).index)
    for lignes in controle_validite(df).values():
        idx |= set(lignes.index)
    idx |= set(controle_coherence(df).index)
    return idx


def score(df):
    return round(100 * (1 - len(lignes_problematiques(df)) / len(df)), 1)


@st.cache_data(show_spinner="Analyse en cours…")
def analyser(brut):
    propre, journal = corriger(brut)
    return propre, journal, generer_rapport(brut, propre, journal)


def pour_affichage(journal):
    """Évite les erreurs d'affichage (colonnes de types mélangés)."""
    j = journal.copy()
    for c in ("avant", "apres"):
        j[c] = j[c].astype(str).replace({"nan": "—", "NaT": "—"})
    return j


# ---------- barre latérale ----------
with st.sidebar:
    st.header("📂 Données")
    fichier = st.file_uploader("Charge un fichier CSV", type="csv")
    exemple = st.checkbox("Utiliser le fichier d'exemple")
    st.divider()
    st.caption("Colonnes attendues :")
    st.code(", ".join(COLONNES), language=None)

# ---------- écran d'accueil ----------
if fichier is None and not exemple:
    c1, c2, c3 = st.columns(3)
    c1.markdown("<div class='step'><b>1. Charger</b><br>Envoie un fichier CSV "
                "depuis la barre latérale, ou coche l'exemple.</div>",
                unsafe_allow_html=True)
    c2.markdown("<div class='step'><b>2. Analyser</b><br>Complétude, validité, "
                "cohérence, unicité et valeurs aberrantes.</div>",
                unsafe_allow_html=True)
    c3.markdown("<div class='step'><b>3. Corriger</b><br>Fichier corrigé, "
                "journal des corrections et rapport à télécharger.</div>",
                unsafe_allow_html=True)
    st.stop()

# ---------- chargement ----------
try:
    brut = charger(fichier if fichier is not None else FICHIER_EXEMPLE)
except Exception as e:
    st.error(f"Impossible de lire le fichier : {e}")
    st.stop()

manquantes = [c for c in COLONNES if c not in brut.columns]
if manquantes:
    st.error(f"Colonnes manquantes dans le fichier : {manquantes}")
    st.stop()

try:
    propre, journal, rapport_html = analyser(brut)
    v = controle_validite(brut)
    classes_age, _ = classifier(brut, "age")
    classes_sal, _ = classifier(brut, "salaire")
except Exception as e:
    st.error(f"Le fichier contient des valeurs que l'application ne sait pas "
             f"analyser (texte dans une colonne numérique ?). Détail : {e}")
    st.stop()

n_manq = int(brut.isna().sum().sum())
n_dup = len(controle_unicite(brut))
n_imp = len(v["age_impossible"]) + len(v["salaire_impossible"])
n_mail = len(v["email_invalide"])
n_coh = len(controle_coherence(brut))
n_abe = int((classes_age == "aberrante").sum() + (classes_sal == "aberrante").sum())
total = n_manq + n_dup + n_imp + n_mail + n_coh + n_abe

s_avant, s_apres = score(brut), score(propre)

# ---------- indicateurs ----------
m1, m2, m3, m4 = st.columns(4)
m1.metric("Lignes", len(propre), delta=len(propre) - len(brut),
          delta_color="off", help="Après suppression des doublons")
m2.metric("Qualité (lignes sans problème)", f"{s_apres} %",
          delta=f"{s_apres - s_avant:+.1f} pts", help=f"Avant : {s_avant} %")
m3.metric("Anomalies détectées", total)
m4.metric("Corrections appliquées", len(journal))
st.progress(min(max(s_apres / 100, 0.0), 1.0),
            text=f"Qualité avant correction : {s_avant} % → après : {s_apres} %")
st.caption("Les emails invalides et les dates incohérentes sont laissés vides "
           "après correction : ils comptent encore comme « à compléter ».")

onglets = st.tabs(["📊 Vue d'ensemble", "🔎 Détection", "🛠️ Corrections",
                   "📄 Rapport", "📘 Concepts"])

# ---------- vue d'ensemble ----------
with onglets[0]:
    g, d = st.columns([3, 2])
    with g:
        st.subheader("Anomalies par type")
        par_type = pd.Series({
            "Valeurs manquantes": n_manq, "Doublons": n_dup,
            "Valeurs impossibles": n_imp, "Emails invalides": n_mail,
            "Dates incohérentes": n_coh, "Valeurs aberrantes": n_abe,
        })
        st.bar_chart(par_type, color="#3b82f6")
    with d:
        st.subheader("Valeurs manquantes")
        comp = controle_completude(brut)
        if comp.empty:
            st.success("Aucune valeur manquante 🎉")
        else:
            st.dataframe(
                comp, width="stretch",
                column_config={"pourcentage": st.column_config.ProgressColumn(
                    "% manquant", min_value=0, max_value=100, format="%.1f %%")},
            )

# ---------- détection ----------
with onglets[1]:
    st.subheader("Détail des anomalies détectées")
    details = [
        ("Âges impossibles", v["age_impossible"]),
        ("Salaires impossibles", v["salaire_impossible"]),
        ("Emails invalides", v["email_invalide"]),
        ("Dates incohérentes", controle_coherence(brut)),
        ("Doublons", controle_unicite(brut)),
        ("Âges aberrants", brut[classes_age == "aberrante"]),
        ("Salaires aberrants", brut[classes_sal == "aberrante"]),
    ]
    for titre, lignes in details:
        icone = "✅" if lignes.empty else "⚠️"
        with st.expander(f"{icone} {titre} ({len(lignes)})", expanded=False):
            if lignes.empty:
                st.write("Rien à signaler.")
            else:
                st.dataframe(lignes, width="stretch")

# ---------- corrections ----------
with onglets[2]:
    st.subheader("Journal des corrections")
    if journal.empty:
        st.success("Aucune correction nécessaire.")
    else:
        f1, f2 = st.columns(2)
        actions = f1.multiselect("Action", sorted(journal["action"].unique()))
        colonnes = f2.multiselect("Colonne", sorted(journal["colonne"].unique()))
        filtre = journal
        if actions:
            filtre = filtre[filtre["action"].isin(actions)]
        if colonnes:
            filtre = filtre[filtre["colonne"].isin(colonnes)]
        st.caption(f"{len(filtre)} correction(s) affichée(s) sur {len(journal)}")
        st.dataframe(pour_affichage(filtre), width="stretch", height=380)

    st.subheader("Statistiques avant / après")
    stats = ["count", "mean", "50%", "min", "max"]
    avant = brut[["age", "salaire"]].describe().T[stats]
    apres = propre[["age", "salaire"]].describe().T[stats]
    st.dataframe(pd.concat({"Avant": avant, "Après": apres}, axis=1).round(1),
                 width="stretch")

    b1, b2 = st.columns(2)
    b1.download_button("⬇️ Fichier corrigé (CSV)",
                       propre.to_csv(index=False).encode("utf-8"),
                       "clients_corriges.csv", "text/csv", width="stretch")
    b2.download_button("⬇️ Journal des corrections (CSV)",
                       journal.to_csv(index=False).encode("utf-8"),
                       "journal_corrections.csv", "text/csv", width="stretch")

# ---------- rapport ----------
with onglets[3]:
    st.download_button("⬇️ Télécharger le rapport HTML",
                       rapport_html.encode("utf-8"),
                       "rapport_qualite.html", "text/html")
    components.html(rapport_html, height=950, scrolling=True)

# ---------- concepts ----------
with onglets[4]:
    st.subheader("Les 4 dimensions de la qualité")
    with st.expander("Complétude : rien ne manque ?"):
        st.write("Toutes les cases attendues sont remplies. "
                 "Exemple : un email ou une ville vide.")
    with st.expander("Validité : les règles sont respectées ?"):
        st.write("Les valeurs respectent les règles et les formats. "
                 "Exemple : un âge de 250 ans.")
    with st.expander("Cohérence : pas de contradiction ?"):
        st.write("Les colonnes ne se contredisent pas. "
                 "Exemple : dernière commande avant l'inscription.")
    with st.expander("Unicité : chaque ligne une seule fois ?"):
        st.write("Aucun enregistrement en double.")
    st.subheader("Impossible, aberrante ou légitime ?")
    st.markdown(
        "- **Impossible** : viole une règle métier, forcément fausse → corrigée.\n"
        "- **Aberrante** : très éloignée des autres (IQR et Z-score) → plafonnée.\n"
        "- **Légitime** : rare mais plausible → conservée."
    )