import pandas as pd

EMAIL_REGEX = r"^[\w\.\-]+@[\w\-]+\.[a-zA-Z]{2,}$"


def charger(chemin="data/clients_bruts.csv"):
    return pd.read_csv(
        chemin,
        parse_dates=["date_inscription", "date_derniere_commande"],
    )


# 1. COMPLÉTUDE : valeurs manquantes
def controle_completude(df):
    manquants = df.isna().sum()
    resume = pd.DataFrame({
        "manquants": manquants,
        "pourcentage": (manquants / len(df) * 100).round(2),
    })
    return resume[resume["manquants"] > 0]


# 2. UNICITÉ : doublons (lignes identiques, hors première occurrence)
def controle_unicite(df):
    return df[df.duplicated(keep="first")]


# 3. VALIDITÉ : valeurs impossibles selon des règles métier
def controle_validite(df):
    age_invalide = df[(df["age"] < 0) | (df["age"] > 120)]
    salaire_invalide = df[df["salaire"] <= 0]
    emails = df["email"].dropna()
    email_invalide = df.loc[emails[~emails.str.match(EMAIL_REGEX)].index]
    return {
        "age_impossible": age_invalide,
        "salaire_impossible": salaire_invalide,
        "email_invalide": email_invalide,
    }


# 4. COHÉRENCE : relations logiques entre colonnes
def controle_coherence(df):
    return df[df["date_derniere_commande"] < df["date_inscription"]]


if __name__ == "__main__":
    df = charger()
    print(f"Lignes : {len(df)}\n")
    print("--- Complétude ---")
    print(controle_completude(df), "\n")
    print("--- Unicité ---")
    print("Doublons :", len(controle_unicite(df)), "\n")
    print("--- Validité ---")
    for nom, lignes in controle_validite(df).items():
        print(f"{nom} : {len(lignes)}")
    print("\n--- Cohérence ---")
    print("Dates incohérentes :", len(controle_coherence(df)))