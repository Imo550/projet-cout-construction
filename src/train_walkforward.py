#!/usr/bin/env python3
"""
Étape 3c — Sélection du modèle par VALIDATION GLISSANTE, puis modèle final.

Pourquoi : avec une seule année de validation (2022, année de choc), le choix du modèle
n'est pas fiable. On évalue donc chaque candidat sur plusieurs « plis » :
    pli 1 : entraînement 2019-2020 → validation 2021
    pli 2 : entraînement 2019-2021 → validation 2022
et on choisit le candidat dont l'erreur MOYENNE (MAPE) est la plus faible.
Le test (2023-2024) n'est utilisé qu'une seule fois, à la fin.

Candidats :
  Références : B1 tendance série, B2 tendance nationale, B3 moyenne B1/B2
  Ridge, HistGradientBoosting
  Hybrides   : gradient boosting qui CORRIGE la tendance B1, B2 ou B3
  FLAML      : réglé sur les seules données d'entraînement de chaque pli

Le gagnant est ré-entraîné sur 2019-2022, testé une fois, enregistré dans le registre
MLflow (« prevision_cout_construction ») et reçoit l'alias « champion ».

Usage :
    .venv\\Scripts\\python.exe src\\train_walkforward.py
    .venv\\Scripts\\python.exe src\\train_walkforward.py --flaml-budget 20   # plus rapide
    .venv\\Scripts\\python.exe src\\train_walkforward.py --sans-flaml
"""

import argparse
import json
import sys
import warnings
from pathlib import Path

import mlflow
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models_custom import (  # noqa: E402
    CAT,
    NUM,
    FlamlAuto,
    HybridRegressor,
    TrendBaseline,
    metrics,
    prepare,
    to_cost,
)

warnings.filterwarnings("ignore")
EXPERIMENT = "prevision_cout_construction"
MODEL_NAME = "prevision_cout_construction"
B1, B2 = ["hausse_lag1"], ["hausse_nationale_lag1"]
B3 = B1 + B2


def hgb(**params):
    n = len(NUM)
    pre = ColumnTransformer([
        ("num", "passthrough", NUM),
        ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT),
    ])
    return Pipeline([("pre", pre), ("model", HistGradientBoostingRegressor(
        categorical_features=list(range(n, n + len(CAT))), random_state=42, **params))])


def ridge(alpha):
    pre = ColumnTransformer([("num", StandardScaler(), NUM),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    return Pipeline([("pre", pre), ("model", Ridge(alpha=alpha))])


def candidates(flaml_budget, use_flaml):
    # Gradient boosting volontairement « prudent » : peu d'années → risque de sur-apprentissage
    prudent = dict(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=50,
                   l2_regularization=1.0)
    c = {
        "B1_tendance_serie": (lambda: TrendBaseline(B1), "baseline"),
        "B2_tendance_nationale": (lambda: TrendBaseline(B2), "baseline"),
        "B3_moyenne_B1_B2": (lambda: TrendBaseline(B3), "baseline"),
        "ridge_alpha10": (lambda: ridge(10.0), "ridge"),
        "hgb": (lambda: hgb(max_depth=5, learning_rate=0.05, max_iter=200,
                            min_samples_leaf=50), "hist_gradient_boosting"),
        "hybride_B1_hgb": (lambda: HybridRegressor(hgb(**prudent), B1), "hybride"),
        "hybride_B2_hgb": (lambda: HybridRegressor(hgb(**prudent), B2), "hybride"),
        "hybride_B3_hgb": (lambda: HybridRegressor(hgb(**prudent), B3), "hybride"),
    }
    if use_flaml:
        c["flaml"] = (lambda: FlamlAuto(time_budget=flaml_budget), "flaml")
    return c


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/processed/features.csv")
    p.add_argument("--plis", default="2021,2022", help="années de validation glissante")
    p.add_argument("--test-debut", type=int, default=2023)
    p.add_argument("--flaml-budget", type=int, default=30, help="secondes par pli")
    p.add_argument("--sans-flaml", action="store_true")
    args = p.parse_args()

    df = pd.read_csv(args.data)
    plis = [int(a) for a in args.plis.split(",")]
    pre_test = df[df["annee"] < args.test_debut].reset_index(drop=True)
    test = df[df["annee"] >= args.test_debut].reset_index(drop=True)

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment(EXPERIMENT)
    cands = candidates(args.flaml_budget, not args.sans_flaml)

    print("Validation glissante (MAPE en %) :")
    print(f"  {'candidat':24s}" + "".join(f"{'val ' + str(a):>11s}" for a in plis) + f"{'moyenne':>11s}")
    scores = {}
    with mlflow.start_run(run_name="validation_glissante"):
        mlflow.set_tags({"phase": "selection", "plis": args.plis})
        for name, (factory, family) in cands.items():
            per_fold = {}
            for annee in plis:
                tr = pre_test[pre_test["annee"] < annee]
                va = pre_test[pre_test["annee"] == annee]
                model = factory().fit(prepare(tr), tr["hausse"])
                per_fold[annee] = metrics(va["cout"], to_cost(va, model.predict(prepare(va))))
            mean_mape = sum(m["MAPE_pct"] for m in per_fold.values()) / len(per_fold)
            mean_mae = sum(m["MAE_DH_m2"] for m in per_fold.values()) / len(per_fold)
            scores[name] = {"famille": family, "MAPE_moyen": mean_mape, "MAE_moyen": mean_mae,
                            "plis": {str(a): m for a, m in per_fold.items()}}
            with mlflow.start_run(run_name=name, nested=True):
                mlflow.set_tags({"famille": family, "phase": "selection"})
                for a, m in per_fold.items():
                    mlflow.log_metrics({f"val{a}_{k}": v for k, v in m.items()})
                mlflow.log_metrics({"val_MAPE_moyen": mean_mape, "val_MAE_moyen": mean_mae})
            print(f"  {name:24s}" + "".join(f"{per_fold[a]['MAPE_pct']:11.3f}" for a in plis)
                  + f"{mean_mape:11.3f}")

    best = min(scores, key=lambda k: scores[k]["MAPE_moyen"])
    print(f"\nRetenu (meilleure erreur moyenne) : {best}  ({scores[best]['MAPE_moyen']:.3f} %)")

    # --- Modèle final : entraîné sur tout ce qui précède le test, testé une fois ---- #
    factory, family = cands[best]
    final = factory().fit(prepare(pre_test), pre_test["hausse"])
    pred = to_cost(test, final.predict(prepare(test)))
    res = {"modele": best, "famille": family, **metrics(test["cout"], pred, "test_")}
    for annee, g in test.groupby("annee"):
        res.update({f"{k}_{annee}": v for k, v in metrics(g["cout"], pred[g.index], "test_").items()})
    # test des références, pour comparaison
    for ref in ["B1_tendance_serie", "B2_tendance_nationale", "B3_moyenne_B1_B2"]:
        m = cands[ref][0]().fit(None)
        res[f"test_MAPE_{ref}"] = metrics(test["cout"], to_cost(test, m.predict(test)))["MAPE_pct"]

    with mlflow.start_run(run_name=f"FINAL_{best}") as run:
        mlflow.set_tags({"phase": "final", "famille": family,
                         "selection": "validation glissante " + args.plis,
                         "entraine_sur": f"annees < {args.test_debut}"})
        mlflow.log_metrics({k: v for k, v in res.items() if isinstance(v, float)})
        Xs = prepare(test).astype({c: str for c in CAT})
        mlflow.sklearn.log_model(
            final, name="model",
            signature=infer_signature(Xs, final.predict(prepare(test))),
            input_example=Xs.head(3), registered_model_name=MODEL_NAME,
            serialization_format="cloudpickle",
            code_paths=[str(Path(__file__).resolve().parent / "models_custom.py")])
        mlflow.log_dict({"variables_num": NUM, "variables_cat": CAT, "cible": "hausse",
                         "cout_prevu": "cout_lag1 * (1 + hausse)"}, "contrat_modele.json")
        out = test[["region", "lieu", "type", "standing", "annee", "cout", "cout_lag1"]].copy()
        out["cout_prevu"] = pred
        out["erreur_pct"] = (out["cout_prevu"] - out["cout"]) / out["cout"] * 100
        Path("results").mkdir(exist_ok=True)
        out.to_csv("results/predictions_test.csv", index=False, encoding="utf-8-sig")
        mlflow.log_artifact("results/predictions_test.csv")
        run_id = run.info.run_id

    # alias « champion » sur la version qui vient d'être créée
    client = MlflowClient()
    version = max(int(v.version) for v in client.search_model_versions(
        f"name='{MODEL_NAME}'") if v.run_id == run_id)
    client.set_registered_model_alias(MODEL_NAME, "champion", str(version))

    Path("results/validation_glissante.json").write_text(
        json.dumps(scores, indent=2, ensure_ascii=False), encoding="utf-8")
    Path("results/modele_final.json").write_text(
        json.dumps({**res, "run_id": run_id, "version_registre": version}, indent=2,
                   ensure_ascii=False), encoding="utf-8")

    print("\n=== TEST (2023-2024), évalué une seule fois ===")
    print(f"  {best:24s} MAPE = {res['test_MAPE_pct']:.3f} %   MAE = {res['test_MAE_DH_m2']:.1f} DH/m²")
    for ref in ["B1_tendance_serie", "B2_tendance_nationale", "B3_moyenne_B1_B2"]:
        print(f"  {ref:24s} MAPE = {res[f'test_MAPE_{ref}']:.3f} %")
    for annee in sorted(test["annee"].unique()):
        print(f"  détail {annee} : MAPE = {res[f'test_MAPE_pct_{annee}']:.3f} %")
    print(f"\nRegistre MLflow : {MODEL_NAME} version {version}, alias « champion »")


if __name__ == "__main__":
    main()
