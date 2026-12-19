#!/usr/bin/env python3
"""
Étape 3b — Entraînement et comparaison des modèles, suivis dans MLflow.

Cible apprise : la HAUSSE annuelle (coût(t) / coût(t-1) - 1), puis
coût prévu = coût(t-1) × (1 + hausse prévue).
Pourquoi : les arbres de décision ne savent pas extrapoler un niveau de prix
qui dépasse tout ce qu'ils ont vu ; une hausse en %, elle, reste dans la même plage.

Modèles comparés (sélection sur la VALIDATION 2022, jamais sur le test) :
  - Ridge (modèle linéaire, variables catégorielles en one-hot)
  - HistGradientBoosting (petite grille d'hyperparamètres)
  - FLAML AutoML (budget de temps, validation = 2022 : pas de mélange aléatoire)

Le meilleur est ré-entraîné sur train + validation, évalué une seule fois sur le test,
puis enregistré dans le registre MLflow sous le nom « prevision_cout_construction ».

Usage :
    .venv\\Scripts\\python.exe src\\train.py               # tout
    .venv\\Scripts\\python.exe src\\train.py --flaml-budget 60
    .venv\\Scripts\\python.exe src\\train.py --sans-flaml
Voir les résultats :
    .venv\\Scripts\\mlflow.exe ui --backend-store-uri sqlite:///mlflow.db
    puis http://127.0.0.1:5000
"""

import argparse
import json
import warnings
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore", category=UserWarning)

NUM = ["cout_lag1", "cout_lag2", "hausse_lag1", "hausse_region_lag1",
       "hausse_nationale_lag1", "niveau_vs_region_lag1"]
CAT = ["region", "type", "standing"]
EXPERIMENT = "prevision_cout_construction"
MODEL_NAME = "prevision_cout_construction"


# --------------------------------------------------------------------------- #
def metrics(y_true, y_pred, prefix="") -> dict:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    err = y_pred - y_true
    return {
        f"{prefix}MAE_DH_m2": float(np.mean(np.abs(err))),
        f"{prefix}RMSE_DH_m2": float(np.sqrt(np.mean(err ** 2))),
        f"{prefix}MAPE_pct": float(np.mean(np.abs(err) / y_true) * 100),
    }


def to_cost(df: pd.DataFrame, growth_pred) -> np.ndarray:
    return df["cout_lag1"].to_numpy() * (1 + np.asarray(growth_pred))


def prepare(df: pd.DataFrame, cat: list) -> pd.DataFrame:
    X = df[NUM + cat].copy()
    X[NUM] = X[NUM].fillna(0.0)
    for c in cat:
        X[c] = X[c].astype("category")
    return X


def ridge_pipeline(cat, alpha=1.0):
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])
    return Pipeline([("pre", pre), ("model", Ridge(alpha=alpha))])


def hgb_pipeline(cat, **params):
    pre = ColumnTransformer([
        ("num", "passthrough", NUM),
        ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), cat),
    ])
    n_num = len(NUM)
    model = HistGradientBoostingRegressor(
        categorical_features=list(range(n_num, n_num + len(cat))),
        random_state=42, **params)
    return Pipeline([("pre", pre), ("model", model)])


# --------------------------------------------------------------------------- #
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/processed/features.csv")
    p.add_argument("--flaml-budget", type=int, default=120, help="secondes pour FLAML")
    p.add_argument("--sans-flaml", action="store_true")
    p.add_argument("--avec-lieu", action="store_true",
                   help="ajouter l'agglomération comme variable (70 modalités)")
    args = p.parse_args()

    cat = CAT + (["lieu"] if args.avec_lieu else [])
    df = pd.read_csv(args.data)
    tr, va, te = (df[df["split"] == s].reset_index(drop=True)
                  for s in ("train", "validation", "test"))
    Xtr, Xva, Xte = prepare(tr, cat), prepare(va, cat), prepare(te, cat)
    ytr, yva = tr["hausse"], va["hausse"]
    print(f"train={len(tr)}  validation={len(va)}  test={len(te)}  variables={NUM + cat}")

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment(EXPERIMENT)
    data_tags = {"donnees": args.data, "n_train": len(tr), "n_val": len(va),
                 "variables_cat": ",".join(cat)}

    candidats = []   # (nom, fabrique_du_modèle, val_MAPE, run_id)

    def evaluate(name, factory, params, family):
        model = factory()
        model.fit(Xtr, ytr)
        m_val = metrics(va["cout"], to_cost(va, model.predict(Xva)), "val_")
        with mlflow.start_run(run_name=name) as run:
            mlflow.set_tags({**data_tags, "famille": family, "phase": "selection"})
            mlflow.log_params(params)
            mlflow.log_metrics(m_val)
        candidats.append((name, factory, m_val["val_MAPE_pct"], run.info.run_id, family, params))
        print(f"  {name:38s} val MAPE = {m_val['val_MAPE_pct']:.3f} %   "
              f"MAE = {m_val['val_MAE_DH_m2']:.1f} DH/m²")

    # --- Référence B1 (pour l'avoir dans MLflow à côté des modèles) ---------- #
    with mlflow.start_run(run_name="B1_tendance_serie"):
        mlflow.set_tags({**data_tags, "famille": "baseline", "phase": "selection"})
        mlflow.log_metrics(metrics(va["cout"], to_cost(va, va["hausse_lag1"].fillna(0)), "val_"))

    print("Ridge :")
    for alpha in [0.1, 1.0, 10.0]:
        evaluate(f"ridge_alpha{alpha}", lambda a=alpha: ridge_pipeline(cat, a),
                 {"alpha": alpha}, "ridge")

    print("HistGradientBoosting :")
    grid = [
        {"max_depth": d, "learning_rate": lr, "max_iter": it, "min_samples_leaf": leaf}
        for d in [3, 5] for lr in [0.05, 0.1] for it in [200] for leaf in [20, 50]
    ]
    for g in grid:
        name = "hgb_" + "_".join(f"{k}{v}" for k, v in g.items())
        evaluate(name, lambda g=g: hgb_pipeline(cat, **g), g, "hist_gradient_boosting")

    if not args.sans_flaml:
        from flaml import AutoML
        print(f"FLAML AutoML ({args.flaml_budget} s) :")
        automl = AutoML()
        automl.fit(X_train=Xtr, y_train=ytr, X_val=Xva, y_val=yva,
                   task="regression", metric="mae", time_budget=args.flaml_budget,
                   estimator_list=["lgbm", "rf", "extra_tree", "xgboost"],
                   eval_method="holdout", seed=42, verbose=0)
        best_cfg = dict(automl.best_config)
        best_est = automl.best_estimator

        def flaml_factory(est=best_est, cfg=best_cfg):
            # même modèle et mêmes hyperparamètres, ré-entraînable proprement
            return _FlamlFixed(est, cfg)

        evaluate(f"flaml_{best_est}", flaml_factory,
                 {"estimateur": best_est, **{f"cfg_{k}": v for k, v in best_cfg.items()}},
                 "flaml")

    # --- Sélection sur la validation, puis test une seule fois -------------- #
    best = min(candidats, key=lambda c: c[2])
    name, factory, val_mape, run_id, family, params = best
    b1_val = metrics(va["cout"], to_cost(va, va["hausse_lag1"].fillna(0)))["MAPE_pct"]
    print(f"\nMeilleur sur la validation : {name} ({val_mape:.3f} %)  |  référence B1 : {b1_val:.3f} %")
    if val_mape >= b1_val:
        print("⚠ Aucun modèle ne bat la référence B1 sur la validation : à dire honnêtement "
              "dans le rapport (2022 est une année de choc, absente de l'entraînement).")

    full = pd.concat([tr, va], ignore_index=True)
    final = factory()
    final.fit(prepare(full, cat), full["hausse"])
    pred_te = to_cost(te, final.predict(Xte))

    res = {"modele": name, "famille": family, "val_MAPE_pct": val_mape,
           **metrics(te["cout"], pred_te, "test_")}
    for annee, g in te.groupby("annee"):
        res.update({f"{k}_{annee}": v for k, v in
                    metrics(g["cout"], pred_te[g.index], "test_").items()})
    base = json.loads(Path("results/baselines.json").read_text(encoding="utf-8"))
    res["test_MAPE_B1_reference"] = base["B1_tendance_serie"]["test"]["MAPE_pct"]
    res["val_MAPE_B1_reference"] = b1_val

    with mlflow.start_run(run_name=f"FINAL_{name}") as run:
        mlflow.set_tags({**data_tags, "famille": family, "phase": "final",
                         "entraine_sur": "train+validation"})
        mlflow.log_params(params)
        mlflow.log_metrics({k: v for k, v in res.items() if isinstance(v, float)})
        # On enregistre l'objet FLAML lui-même (importable partout), pas notre petite enveloppe
        to_log = final._automl if isinstance(final, _FlamlFixed) else final
        X_sig = Xte.astype({c: str for c in cat})
        sig = infer_signature(X_sig, final.predict(Xte))
        mlflow.sklearn.log_model(to_log, name="model", signature=sig,
                                 input_example=X_sig.head(3),
                                 registered_model_name=MODEL_NAME,
                                 serialization_format="cloudpickle")
        mlflow.log_dict({"variables_num": NUM, "variables_cat": cat,
                         "cible": "hausse", "cout_prevu": "cout_lag1 * (1 + hausse)"},
                        "contrat_modele.json")
        # prédictions du test, pour les graphiques du rapport
        out = te[["region", "lieu", "type", "standing", "annee", "cout", "cout_lag1"]].copy()
        out["cout_prevu"] = pred_te
        out["erreur_pct"] = (out["cout_prevu"] - out["cout"]) / out["cout"] * 100
        Path("results").mkdir(exist_ok=True)
        out.to_csv("results/predictions_test.csv", index=False, encoding="utf-8-sig")
        mlflow.log_artifact("results/predictions_test.csv")
        final_run = run.info.run_id

    Path("results/modele_final.json").write_text(
        json.dumps({**res, "run_id": final_run}, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== Résultat sur le TEST (2023-2024) ===")
    print(f"  modèle retenu : {name}")
    print(f"  MAPE test     : {res['test_MAPE_pct']:.3f} %   (référence B1 : "
          f"{res['test_MAPE_B1_reference']:.3f} %)")
    print(f"  MAE test      : {res['test_MAE_DH_m2']:.1f} DH/m²")
    print("Modèle enregistré dans le registre MLflow :", MODEL_NAME)
    print("Résultats : results/modele_final.json, results/predictions_test.csv")


class _FlamlFixed:
    """Ré-entraîne l'estimateur trouvé par FLAML avec sa configuration figée."""

    def __init__(self, estimator, config):
        self.estimator, self.config = estimator, config

    def fit(self, X, y):
        from flaml import AutoML
        self._automl = AutoML()
        self._automl.fit(X_train=X, y_train=y, task="regression",
                         estimator_list=[self.estimator],
                         starting_points={self.estimator: self.config},
                         max_iter=1, eval_method="holdout", split_ratio=0.1,
                         seed=42, verbose=0)
        return self

    def predict(self, X):
        return self._automl.predict(X)

    def get_params(self, deep=True):
        return {"estimator": self.estimator, "config": self.config}


if __name__ == "__main__":
    main()
