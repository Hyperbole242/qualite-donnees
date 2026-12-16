import pandas as pd
from controles import charger

# Règles métier : ce qui est IMPOSSIBLE
REGLES = {
    "age": lambda s: s.between(1, 120),
    "salaire": lambda s: s > 0,
}


def bornes_tukey(serie, k=1.5):
    q1, q3 = serie.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


def classifier(df, colonne, seuil_z=3):
    """Classe chaque valeur : impossible, aberrante,
    extrême mais plausible, légitime ou manquante."""
    v = df[colonne]
    impossible = v.notna() & ~REGLES[colonne](v)

    # Les statistiques sont calculées sur les valeurs possibles uniquement
    valeurs = v[v.notna() & ~impossible]
    bas, haut = bornes_tukey(valeurs)
    z = (v - valeurs.mean()) / valeurs.std()

    base = v.notna() & ~impossible
    hors_iqr = base & ((v < bas) | (v > haut))
    hors_z = base & (z.abs() > seuil_z)

    res = pd.Series("légitime", index=df.index)
    res[v.isna()] = "manquante"
    res[hors_iqr | hors_z] = "extrême mais plausible"
    res[hors_iqr & hors_z] = "aberrante"
    res[impossible] = "impossible"
    return res, (bas, haut)


if __name__ == "__main__":
    df = charger()
    for col in ["age", "salaire"]:
        res, (bas, haut) = classifier(df, col)
        print(f"--- {col} ---")
        print(f"Bornes de Tukey : [{bas:.0f} ; {haut:.0f}]")
        print(res.value_counts(), "\n")