"""
Briques partagées par l'entraînement et l'API : variables, préparation, métriques,
et les modèles « maison » (tendance, hybride, FLAML).

Ce fichier est joint au modèle enregistré dans MLflow (code_paths), pour que le
modèle se recharge partout, y compris dans l'API.
"""

import numpy as np
import pandas as pd

NUM = ["cout_lag1", "cout_lag2", "hausse_lag1", "hausse_region_lag1",
       "hausse_nationale_lag1", "niveau_vs_region_lag1"]
CAT = ["region", "type", "standing"]


def prepare(df: pd.DataFrame, cat=CAT) -> pd.DataFrame:
    """Sélectionne les variables ; manquants numériques → 0 ; catégories typées."""
    X = df[NUM + list(cat)].copy()
    X[NUM] = X[NUM].astype(float).fillna(0.0)
    for c in cat:
        X[c] = X[c].astype(str).astype("category")
    return X


def to_cost(df: pd.DataFrame, growth_pred) -> np.ndarray:
    """coût prévu = coût de l'année précédente × (1 + hausse prévue)."""
    return df["cout_lag1"].to_numpy(dtype=float) * (1 + np.asarray(growth_pred, dtype=float))


def metrics(y_true, y_pred, prefix="") -> dict:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    err = y_pred - y_true
    return {
        f"{prefix}MAE_DH_m2": float(np.mean(np.abs(err))),
        f"{prefix}RMSE_DH_m2": float(np.sqrt(np.mean(err ** 2))),
        f"{prefix}MAPE_pct": float(np.mean(np.abs(err) / y_true) * 100),
    }


class TrendBaseline:
    """Référence sans apprentissage : hausse prévue = moyenne des colonnes de tendance."""

    def __init__(self, cols):
        self.cols = list(cols)

    def fit(self, X, y=None):
        return self

    def predict(self, X):
        return X[self.cols].astype(float).fillna(0.0).mean(axis=1).to_numpy()

    def get_params(self, deep=True):
        return {"cols": self.cols}


class HybridRegressor:
    """Le modèle ML apprend seulement la CORRECTION à apporter à une tendance de référence :
    hausse prévue = tendance + correction prévue."""

    def __init__(self, estimator, base_cols):
        self.estimator, self.base_cols = estimator, list(base_cols)

    def _base(self, X):
        return X[self.base_cols].astype(float).fillna(0.0).mean(axis=1).to_numpy()

    def fit(self, X, y):
        self.estimator.fit(X, np.asarray(y, float) - self._base(X))
        return self

    def predict(self, X):
        return self._base(X) + self.estimator.predict(X)

    def get_params(self, deep=True):
        return {"estimator": self.estimator, "base_cols": self.base_cols}


class FlamlAuto:
    """FLAML qui se règle UNIQUEMENT sur les données d'entraînement reçues
    (holdout interne), pour pouvoir être évalué honnêtement en validation glissante."""

    def __init__(self, time_budget=30, estimators=("lgbm", "xgboost", "rf", "extra_tree"), seed=42):
        self.time_budget, self.estimators, self.seed = time_budget, list(estimators), seed

    def fit(self, X, y):
        from flaml import AutoML
        self.automl_ = AutoML()
        self.automl_.fit(X_train=X, y_train=y, task="regression", metric="mae",
                         time_budget=self.time_budget, estimator_list=self.estimators,
                         eval_method="holdout", split_ratio=0.2, seed=self.seed, verbose=0,
                         mlflow_logging=False)  # c'est notre script qui gère MLflow
        self.best_estimator_ = self.automl_.best_estimator
        return self

    def predict(self, X):
        return self.automl_.predict(X)

    def get_params(self, deep=True):
        return {"time_budget": self.time_budget, "estimators": self.estimators}
