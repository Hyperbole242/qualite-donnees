import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from controles import (charger, controle_completude, controle_unicite,
                       controle_validite, controle_coherence)
from corrections import corriger
from rapport import generer_rapport

COLONNES = ["id", "nom", "age", "salaire", "ville", "email",
            "date_inscription", "date_derniere_commande"]

st.set_page_config(page_title="Qualité des données", page_icon="🧹",
                   layout="wide")
st.title("🧹 Contrôle automatique de la qualité des données")
st.write("Charge un fichier CSV : l'application détecte les anomalies, "
         "propose des corrections et génère un rapport.")

fichier = st.file_uploader("Fichier CSV", type="csv")
utiliser_exemple = st.checkbox("Utiliser le fichier d'exemple (data/clients_bruts.csv)")

if fichier is None and not utiliser_exemple:
    st.info("Charge un fichier ou coche l'exemple pour commencer.")
    st.stop()

source = fichier if fichier is not None else "data/clients_bruts.csv"
brut = charger(source)

manquantes = [c for c in COLONNES if c not in brut.columns]
if manquantes:
    st.error(f"Colonnes manquantes dans le fichier : {manquantes}")
    st.stop()

propre, journal = corriger(brut)
v = controle_validite(brut)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lignes (brut)", len(brut))
c2.metric("Lignes (corrigé)", len(propre))
c3.metric("Doublons", len(controle_unicite(brut)))
c4.metric("Corrections", len(journal))

onglet1, onglet2, onglet3 = st.tabs(["Détection", "Corrections", "Rapport"])

with onglet1:
    st.subheader("Complétude")
    st.dataframe(controle_completude(brut))
    st.subheader("Validité")
    for nom, lignes in v.items():
        st.write(f"**{nom}** : {len(lignes)}")
        if len(lignes):
            st.dataframe(lignes, use_container_width=True)
    st.subheader("Cohérence (dates)")
    st.dataframe(controle_coherence(brut), use_container_width=True)

with onglet2:
    st.subheader("Journal des corrections")
    st.dataframe(journal, use_container_width=True)
    st.download_button("Télécharger le fichier corrigé",
                       propre.to_csv(index=False).encode("utf-8"),
                       "clients_corriges.csv", "text/csv")
    st.download_button("Télécharger le journal",
                       journal.to_csv(index=False).encode("utf-8"),
                       "journal_corrections.csv", "text/csv")

with onglet3:
    rapport_html = generer_rapport(brut, propre, journal)
    st.download_button("Télécharger le rapport HTML",
                       rapport_html.encode("utf-8"),
                       "rapport_qualite.html", "text/html")
    components.html(rapport_html, height=900, scrolling=True)