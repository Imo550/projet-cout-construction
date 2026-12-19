#!/usr/bin/env python3
"""
Étape 4b — Orchestration Prefect du pipeline + règle de qualité avant mise en production.

Déroulé du flow « pipeline-cout-construction » :
  1. executer_pipeline_dvc   lance `dvc repro` (collecte → nettoyage → features → entraînement)
                             et détecte si quelque chose a réellement changé ;
  2. controler_donnees       vérifie le nettoyage (cohérence des sous-totaux, volume) ;
  3. lire_candidat           lit le modèle que l'entraînement vient de désigner « champion » ;
  4. regle_qualite           compare le candidat aux seuils ET au modèle en production ;
  5. promouvoir / refuser    pose l'alias MLflow « production » (lu par l'API) ou garde l'ancien.
La décision est écrite dans results/decision_mise_en_production.json.

Règle de qualité (modifiable dans params.yaml, section `qualite`) :
  - MAPE test ≤ mape_max (erreur acceptable pour un usage citoyen) ;
  - MAPE test ≤ MAPE de la référence B1 sur le même test (le modèle doit être utile) ;
  - si un modèle est déjà en production : pas plus de `degradation_max_pct` % moins bon.

Usage (environnement .venv activé, depuis la racine du projet) :
    python flows/pipeline_flow.py              # une exécution
    python flows/pipeline_flow.py --forcer     # évalue même si les données n'ont pas changé
    python flows/pipeline_flow.py --planifier  # exécution automatique le 1er de chaque mois
Interface Prefect (dans un autre terminal) :
    prefect server start      puis http://127.0.0.1:4200
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml
from prefect import flow, get_run_logger, task

ROOT = Path(__file__).resolve().parents[1]
MODEL_NAME = "prevision_cout_construction"
TRACKING_URI = f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}"


def params_qualite() -> dict:
    defaults = {"mape_max": 6.0, "degradation_max_pct": 10.0, "coherence_min": 0.99}
    p = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8")) or {}
    return {**defaults, **(p.get("qualite") or {})}


# --------------------------------------------------------------------------- #
@task(retries=2, retry_delay_seconds=60, log_prints=True)
def executer_pipeline_dvc() -> dict:
    """Lance dvc repro ; réessaie 2 fois (le portail data.gov.ma peut être lent)."""
    # Sous Windows, quand la sortie d'un script Python est capturée (et non affichée dans
    # la console), Python écrit en cp1252 et plante sur les caractères « → », « ✔ »…
    # On force l'UTF-8 pour tous les scripts lancés par DVC.
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    proc = subprocess.run(["dvc", "repro"], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)
    print(proc.stdout[-3000:])
    if proc.returncode != 0:
        print(proc.stderr[-3000:])
        raise RuntimeError("dvc repro a échoué")
    a_tourne = [ligne.split("'")[1] for ligne in proc.stdout.splitlines()
                if ligne.startswith("Running stage '")]
    return {"etapes_executees": a_tourne,
            "reentraine": "entrainement" in a_tourne}


@task
def controler_donnees(q: dict) -> dict:
    logger = get_run_logger()
    r = json.loads((ROOT / "data/processed/rapport_nettoyage.json").read_text(encoding="utf-8"))
    coh = r["controles"]["cout_agglomeration_somme_vs_sous_totaux"]
    lignes = r["couverture"]["cout_agglomeration"]["lignes"]
    if coh.get("comparaisons", 0) == 0:
        logger.warning("Aucun sous-total publié à comparer : contrôle de cohérence non applicable.")
        coherent = True
    else:
        coherent = coh["part_ecart_inf_1pct"] >= q["coherence_min"]
    ok = coherent and lignes > 1000
    logger.info(f"Contrôle données : cohérence={coh.get('part_ecart_inf_1pct')} lignes={lignes} "
                f"→ {'OK' if ok else 'ÉCHEC'}")
    return {"ok": bool(ok), "coherence": coh.get("part_ecart_inf_1pct"), "lignes": lignes}


@task
def lire_candidat() -> dict:
    m = json.loads((ROOT / "results/modele_final.json").read_text(encoding="utf-8"))
    return {"version": str(m["version_registre"]), "modele": m["modele"],
            "test_MAPE": m["test_MAPE_pct"], "test_MAE": m["test_MAE_DH_m2"],
            "B1_test_MAPE": m["test_MAPE_B1_tendance_serie"], "run_id": m["run_id"]}


@task
def modele_en_production() -> dict | None:
    import mlflow
    from mlflow import MlflowClient
    mlflow.set_tracking_uri(TRACKING_URI)
    client = MlflowClient()
    try:
        mv = client.get_model_version_by_alias(MODEL_NAME, "production")
    except Exception:
        return None
    run = client.get_run(mv.run_id)
    return {"version": str(mv.version), "test_MAPE": run.data.metrics.get("test_MAPE_pct")}


@task
def regle_qualite(cand: dict, prod: dict | None, donnees: dict, q: dict) -> dict:
    logger = get_run_logger()
    checks = {
        "donnees_valides": donnees["ok"],
        f"mape_inf_{q['mape_max']}pct": cand["test_MAPE"] <= q["mape_max"],
        "au_moins_aussi_bon_que_B1": cand["test_MAPE"] <= cand["B1_test_MAPE"] + 1e-9,
    }
    if prod and prod.get("test_MAPE") is not None and prod["version"] != cand["version"]:
        limite = prod["test_MAPE"] * (1 + q["degradation_max_pct"] / 100)
        checks[f"pas_plus_de_{q['degradation_max_pct']}pct_moins_bon_que_production"] = \
            cand["test_MAPE"] <= limite
    accepte = all(checks.values())
    for k, v in checks.items():
        logger.info(f"  {'✔' if v else '✘'} {k}")
    return {"accepte": accepte, "controles": checks}


@task
def promouvoir(version: str):
    import mlflow
    from mlflow import MlflowClient
    mlflow.set_tracking_uri(TRACKING_URI)
    MlflowClient().set_registered_model_alias(MODEL_NAME, "production", version)
    get_run_logger().info(f"Version {version} promue en « production ».")


# --------------------------------------------------------------------------- #
@flow(name="pipeline-cout-construction", log_prints=True)
def pipeline_cout_construction(forcer: bool = False):
    q = params_qualite()
    resultat_dvc = executer_pipeline_dvc()
    donnees = controler_donnees(q)
    prod = modele_en_production()

    if not resultat_dvc["reentraine"] and not forcer and prod is not None:
        print("Aucune nouvelle donnée ni modification : le modèle en production est conservé.")
        decision = {"decision": "inchangé", "raison": "rien n'a changé"}
    else:
        cand = lire_candidat()
        verdict = regle_qualite(cand, prod, donnees, q)
        if verdict["accepte"]:
            promouvoir(cand["version"])
            decision = {"decision": "promu", "version": cand["version"], **verdict}
        else:
            print("Candidat REFUSÉ : la production reste sur la version",
                  prod["version"] if prod else "(aucune)")
            decision = {"decision": "refusé", "version_candidate": cand["version"], **verdict}
        decision.update({"candidat": cand, "production_precedente": prod})

    decision.update({"date": datetime.now().isoformat(timespec="seconds"),
                     "etapes_dvc_executees": resultat_dvc["etapes_executees"]})
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/decision_mise_en_production.json").write_text(
        json.dumps(decision, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Décision :", decision["decision"])
    return decision


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--forcer", action="store_true")
    ap.add_argument("--planifier", action="store_true",
                    help="exécution automatique le 1er de chaque mois à 6h")
    a = ap.parse_args()
    if a.planifier:
        pipeline_cout_construction.serve(name="mensuel", cron="0 6 1 * *",
                                         parameters={"forcer": False})
    else:
        result = pipeline_cout_construction(forcer=a.forcer)
        sys.exit(0 if result["decision"] in ("promu", "inchangé") else 1)
