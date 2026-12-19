#!/usr/bin/env python3
"""
Étape 5a — Exporte le modèle « production » de MLflow vers api/model/ pour l'API.

Pourquoi un export ? Le registre MLflow (mlflow.db) contient des chemins propres à ton PC ;
dans un conteneur Docker ils n'existent pas. On copie donc dans api/model/ :
  - model/             le modèle au format MLflow (MLmodel + fichiers + models_custom.py)
  - reference.csv      pour chaque série (ville × type × standing) : les variables nécessaires
                       pour prévoir l'année suivante + la répartition par corps de métier
  - metadata.json      version, modèle retenu, erreur de test, date de l'export

Usage :
    python src/export_model.py
    python src/export_model.py --alias champion      # exporter un autre alias
"""

import argparse
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import mlflow
import pandas as pd
from mlflow import MlflowClient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_features import SERIE, add_features, totals  # noqa: E402
from models_custom import NUM  # noqa: E402

MODEL_NAME = "prevision_cout_construction"


def reference_table(agg: pd.DataFrame) -> pd.DataFrame:
    """Variables pour prévoir l'année (dernière année publiée + 1) de chaque série."""
    tot = totals(agg)
    last = tot.groupby(SERIE, as_index=False)["annee"].max()
    nxt = last.assign(annee=last["annee"] + 1, cout=float("nan"))     # ligne « à prévoir »
    feats = add_features(pd.concat([tot, nxt], ignore_index=True))
    ref = feats[feats["cout"].isna()].drop(columns=["cout", "hausse"]).rename(
        columns={"annee": "annee_prevue"})
    ref = ref.dropna(subset=["cout_lag1"])          # il faut au moins la dernière année publiée
    ref["derniere_annee"] = ref["annee_prevue"] - 1

    # répartition par corps de métier (en %) de la dernière année publiée
    last_rows = agg.merge(last, on=SERIE + ["annee"])
    parts = (last_rows.pivot_table(index=SERIE, columns="corps_metier", values="cout_dh", aggfunc="sum"))
    parts = parts.div(parts.sum(axis=1), axis=0).add_prefix("part_").reset_index()
    return ref.merge(parts, on=SERIE, how="left")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", default="production")
    ap.add_argument("--data", default="data/processed/couts_agglomerations.csv")
    ap.add_argument("--out", default="api/model")
    a = ap.parse_args()

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    client = MlflowClient()
    mv = client.get_model_version_by_alias(MODEL_NAME, a.alias)
    run = client.get_run(mv.run_id)

    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    mlflow.artifacts.download_artifacts(artifact_uri=f"models:/{MODEL_NAME}@{a.alias}",
                                        dst_path=str(out / "model"))

    # Versions exactes des bibliothèques utilisées à l'entraînement (notées par MLflow),
    # sauf MLflow lui-même : l'image Docker les installe pour recharger le modèle sans surprise.
    reqs = (out / "model" / "requirements.txt").read_text(encoding="utf-8").splitlines()
    pins = [r for r in reqs if r.strip() and not r.lower().startswith("mlflow")]
    (out / "requirements-model.txt").write_text("\n".join(pins) + "\n", encoding="utf-8")

    ref = reference_table(pd.read_csv(a.data))
    ref.to_csv(out / "reference.csv", index=False, encoding="utf-8")

    meta = {
        "modele": MODEL_NAME, "alias": a.alias, "version": str(mv.version), "run_id": mv.run_id,
        "famille": run.data.tags.get("famille"), "nom_run": run.info.run_name,
        "test_MAPE_pct": run.data.metrics.get("test_MAPE_pct"),
        "test_MAE_DH_m2": run.data.metrics.get("test_MAE_DH_m2"),
        "variables": NUM, "date_export": date.today().isoformat(),
        "series": len(ref), "annees_prevues": sorted(ref["annee_prevue"].astype(int).unique().tolist()),
    }
    (out / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Modèle {MODEL_NAME} v{mv.version} (@{a.alias}, {meta['nom_run']}) exporté dans {out}")
    print(f"{len(ref)} séries de référence, années prévues : {meta['annees_prevues']}")


if __name__ == "__main__":
    main()
