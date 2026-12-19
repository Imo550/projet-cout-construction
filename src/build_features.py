#!/usr/bin/env python3
"""
Étape 3a — Jeu d'entraînement pour la prévision + modèles de référence (baselines).

Tâche : prévoir le coût total au m² de l'année t pour chaque série
        (agglomération × type × standing), à partir des années précédentes.

1. Coût total par série et par année = somme des 7 corps de métier
   (uniquement les combinaisons complètes).
2. Variables construites SANS regarder l'année t (pas de fuite de données) :
     cout_lag1, cout_lag2     coût en t-1 et t-2
     hausse_lag1              hausse de la série entre t-2 et t-1
     hausse_region_lag1       hausse médiane de la région entre t-2 et t-1
     hausse_nationale_lag1    hausse médiane nationale entre t-2 et t-1
     niveau_vs_region_lag1    coût de la série / médiane de la région (même type×standing) en t-1
     + region, lieu, type, standing, annee
   Cibles : cout (coût en t) et hausse (cout / cout_lag1 - 1).
3. Découpage chronologique : train ≤ 2021, validation = 2022, test ≥ 2023.
4. Baselines évaluées sur validation et test :
     B0 « naïf »            coût(t) = coût(t-1)
     B1 « tendance série »  coût(t) = coût(t-1) × (1 + hausse de la série en t-1)
     B2 « tendance nationale » coût(t) = coût(t-1) × (1 + hausse nationale médiane en t-1)

Sorties :
    data/processed/features.csv
    results/baselines.json

Usage :
    .venv\\Scripts\\python.exe src\\build_features.py
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SERIE = ["region", "lieu", "type", "standing"]
N_CORPS = 7


def totals(agg: pd.DataFrame) -> pd.DataFrame:
    tot = (agg.groupby(SERIE + ["annee"])
              .agg(cout=("cout_dh", "sum"), n_corps=("cout_dh", "size"))
              .reset_index())
    tot = tot[tot["n_corps"] == N_CORPS].drop(columns="n_corps")
    return tot.sort_values(SERIE + ["annee"]).reset_index(drop=True)


def add_features(tot: pd.DataFrame) -> pd.DataFrame:
    df = tot.copy()
    g = df.groupby(SERIE, sort=False)

    # Retards : on vérifie que l'année précédente est bien t-1 (pas de trou dans la série)
    prev_year = g["annee"].shift(1)
    prev2_year = g["annee"].shift(2)
    df["cout_lag1"] = np.where(prev_year == df["annee"] - 1, g["cout"].shift(1), np.nan)
    df["cout_lag2"] = np.where(prev2_year == df["annee"] - 2, g["cout"].shift(2), np.nan)
    df["hausse_lag1"] = df["cout_lag1"] / df["cout_lag2"] - 1

    # Hausse de chaque série entre t-1 et t (utilisée seulement pour fabriquer
    # des moyennes « décalées » : la valeur de l'année t sert à prédire t+1)
    df["_hausse"] = np.where(prev_year == df["annee"] - 1, df["cout"] / g["cout"].shift(1) - 1, np.nan)

    reg = (df.groupby(["region", "annee"])["_hausse"].median()
             .rename("hausse_region_lag1").reset_index())
    reg["annee"] += 1                     # la hausse observée en t-1 est connue pour prédire t
    nat = df.groupby("annee")["_hausse"].median().rename("hausse_nationale_lag1").reset_index()
    nat["annee"] += 1
    df = df.merge(reg, on=["region", "annee"], how="left").merge(nat, on="annee", how="left")

    # Niveau relatif de la série dans sa région en t-1
    med = (df.groupby(["region", "type", "standing", "annee"])["cout"].median()
             .rename("median_region").reset_index())
    med["annee"] += 1
    df = df.merge(med, on=["region", "type", "standing", "annee"], how="left")
    df["niveau_vs_region_lag1"] = df["cout_lag1"] / df["median_region"]

    df["hausse"] = df["cout"] / df["cout_lag1"] - 1
    return df.drop(columns=["_hausse", "median_region"]).sort_values(SERIE + ["annee"])


def metrics(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    err = y_pred - y_true
    return {
        "n": int(len(y_true)),
        "MAE_DH_m2": round(float(np.mean(np.abs(err))), 2),
        "RMSE_DH_m2": round(float(np.sqrt(np.mean(err ** 2))), 2),
        "MAPE_pct": round(float(np.mean(np.abs(err) / y_true) * 100), 3),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/processed/couts_agglomerations.csv")
    p.add_argument("--train-end", type=int, default=2021)
    p.add_argument("--val-year", type=int, default=2022)
    args = p.parse_args()

    agg = pd.read_csv(args.data)
    df = add_features(totals(agg))

    # Lignes utilisables : il faut au moins t-1 et t-2
    usable = df.dropna(subset=["cout_lag1", "cout_lag2"]).copy()
    usable["split"] = np.select(
        [usable["annee"] <= args.train_end, usable["annee"] == args.val_year],
        ["train", "validation"], default="test")

    out = Path("data/processed/features.csv")
    usable.to_csv(out, index=False, encoding="utf-8-sig")

    # Résumé du découpage
    resume = usable.groupby("split").agg(lignes=("cout", "size"),
                                         annees=("annee", lambda s: sorted(s.unique().tolist())),
                                         series=("lieu", "size"))
    print("Découpage chronologique :")
    print(resume[["lignes", "annees"]].reindex(["train", "validation", "test"]).to_string())

    # Baselines
    preds = {
        "B0_naif": usable["cout_lag1"],
        "B1_tendance_serie": usable["cout_lag1"] * (1 + usable["hausse_lag1"]),
        "B2_tendance_nationale": usable["cout_lag1"] * (1 + usable["hausse_nationale_lag1"].fillna(0)),
    }
    results = {}
    for name, pred in preds.items():
        results[name] = {}
        for split in ["validation", "test"]:
            m = usable["split"] == split
            results[name][split] = metrics(usable.loc[m, "cout"], pred[m])
        # détail du test par année (les régions ne vont pas toutes jusqu'en 2024)
        results[name]["test_par_annee"] = {
            int(a): metrics(g["cout"], pred[g.index])
            for a, g in usable[usable["split"] == "test"].groupby("annee")
        }

    Path("results").mkdir(exist_ok=True)
    Path("results/baselines.json").write_text(json.dumps(results, indent=2, ensure_ascii=False),
                                              encoding="utf-8")

    print("\nModèles de référence (à battre) :")
    rows = []
    for name, r in results.items():
        for split in ["validation", "test"]:
            rows.append({"baseline": name, "jeu": split, **r[split]})
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\nÉcrit : {out}  ({len(usable)} lignes, {usable.shape[1]} colonnes)")
    print("Écrit : results/baselines.json")


if __name__ == "__main__":
    main()
