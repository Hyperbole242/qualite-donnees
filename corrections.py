import numpy as np
import pandas as pd
from controles import charger, EMAIL_REGEX
from anomalies import classifier


def corriger(df):
    df = df.copy()
    journal = []

    def noter(idx, colonne, avant, apres, action, raison):
        journal.append({
            "id": df.at[idx, "id"],
            "colonne": colonne,
            "avant": avant,
            "apres": apres,
            "action": action,
            "raison": raison,
        })

    # 1. UNICITÉ : suppression des doublons
    dup = df.duplicated(keep="first")
    for idx in df.index[dup]:
        noter(idx, "(ligne entière)", "doublon", "supprimée",
              "suppression", "unicité : ligne en double")
    df = df[~dup].copy()

    # 2. VALIDITÉ : emails au mauvais format -> vidés
    emails = df["email"]
    invalide = emails.notna() & ~emails.str.match(EMAIL_REGEX, na=False)
    for idx in df.index[invalide]:
        noter(idx, "email", df.at[idx, "email"], np.nan,
              "mise à vide", "validité : format d'email incorrect")
    df.loc[invalide, "email"] = np.nan

    # 3. COHÉRENCE : dates incohérentes -> vidées
    incoh = df["date_derniere_commande"] < df["date_inscription"]
    for idx in df.index[incoh]:
        noter(idx, "date_derniere_commande",
              df.at[idx, "date_derniere_commande"], pd.NaT,
              "mise à vide", "cohérence : commande avant l'inscription")
    df.loc[incoh, "date_derniere_commande"] = pd.NaT

    # 4. Colonnes numériques : impossibles, aberrantes, manquantes
    for col in ["age", "salaire"]:
        classes, (bas, haut) = classifier(df, col)

        imp = classes == "impossible"
        for idx in df.index[imp]:
            noter(idx, col, df.at[idx, col], np.nan,
                  "mise à vide", "validité : valeur impossible")
        df.loc[imp, col] = np.nan

        ab = classes == "aberrante"
        for idx in df.index[ab]:
            nouvelle = min(max(df.at[idx, col], bas), haut)
            noter(idx, col, df.at[idx, col], nouvelle,
                  "plafonnement", "aberrante : ramenée à la borne de Tukey")
            df.at[idx, col] = nouvelle

        mediane = df[col].median()
        manq = df[col].isna()
        for idx in df.index[manq]:
            noter(idx, col, np.nan, mediane,
                  "imputation (médiane)", "complétude : valeur manquante")
        df.loc[manq, col] = mediane

    # 5. COMPLÉTUDE : ville manquante
    manq = df["ville"].isna()
    for idx in df.index[manq]:
        noter(idx, "ville", np.nan, "Inconnue",
              "imputation (« Inconnue »)", "complétude : valeur manquante")
    df.loc[manq, "ville"] = "Inconnue"

    return df, pd.DataFrame(journal)


if __name__ == "__main__":
    brut = charger()
    propre, journal = corriger(brut)
    propre.to_csv("data/clients_corriges.csv", index=False)
    journal.to_csv("data/journal_corrections.csv", index=False)

    print(f"Lignes : {len(brut)} -> {len(propre)}\n")
    print(journal["action"].value_counts(), "\n")
    print("Valeurs manquantes restantes :")
    print(propre.isna().sum()[propre.isna().sum() > 0])