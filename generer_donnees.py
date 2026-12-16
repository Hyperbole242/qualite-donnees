import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 500

villes = ["Brazzaville", "Pointe-Noire", "Dolisie", "Nkayi", "Ouesso"]

# 1. Données propres
debut = pd.to_datetime("2022-01-01")
inscription = debut + pd.to_timedelta(rng.integers(0, 900, N), unit="D")
derniere_commande = inscription + pd.to_timedelta(rng.integers(1, 300, N), unit="D")

df = pd.DataFrame({
    "id": range(1, N + 1),
    "nom": [f"Client{i}" for i in range(1, N + 1)],
    "age": rng.integers(18, 70, N).astype(float),
    "salaire": rng.normal(350000, 90000, N).round(0).clip(80000),
    "ville": rng.choice(villes, N),
    "email": [f"client{i}@mail.com" for i in range(1, N + 1)],
    "date_inscription": inscription,
    "date_derniere_commande": derniere_commande,
})

# 2. Valeurs manquantes
for col, n in [("age", 25), ("salaire", 30), ("ville", 20), ("email", 15)]:
    idx = rng.choice(df.index, n, replace=False)
    df.loc[idx, col] = np.nan

# 3. Valeurs impossibles
df.loc[rng.choice(df.index, 4, replace=False), "age"] = [-5, 0, 150, 250]
df.loc[rng.choice(df.index, 3, replace=False), "salaire"] = [-100000, -50000, 0]

# 4. Valeurs aberrantes (extrêmes mais possibles)
df.loc[rng.choice(df.index, 5, replace=False), "salaire"] = [4_500_000, 5_200_000, 6_000_000, 3_900_000, 7_500_000]

# 5. Emails invalides
idx = rng.choice(df.index, 8, replace=False)
df.loc[idx, "email"] = ["abc.com", "client@", "@mail.com", "client mail.com",
                        "client@mail", "###", "client@@mail.com", "plainaddress"]

# 6. Incohérences de dates (dernière commande avant l'inscription)
idx = rng.choice(df.index, 10, replace=False)
df.loc[idx, "date_derniere_commande"] = df.loc[idx, "date_inscription"] - pd.Timedelta(days=30)

# 7. Doublons
doublons = df.sample(15, random_state=1)
df = pd.concat([df, doublons], ignore_index=True)

# 8. Mélange et export
df = df.sample(frac=1, random_state=7).reset_index(drop=True)
df.to_csv("data/clients_bruts.csv", index=False)
print(f"Fichier créé : {len(df)} lignes")