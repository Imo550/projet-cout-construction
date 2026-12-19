#!/usr/bin/env python3
"""
Règle de qualité utilisée par la CI (GitHub Actions).

Lit results/modele_final.json et data/processed/rapport_nettoyage.json, applique les
seuils de params.yaml (section `qualite`) et :
  - écrit un résumé lisible (Markdown) ;
  - sort avec le code 1 si une condition n'est pas remplie → la CI devient ROUGE.

Les mêmes critères sont appliqués par le flow Prefect avant la mise en production.

Usage :
    python src/quality_gate.py
    python src/quality_gate.py --resume resume.md   # écrit aussi le résumé dans un fichier
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

DEFAULTS = {"mape_max": 6.0, "coherence_min": 0.99}


def evaluate(modele: dict, nettoyage: dict, q: dict) -> dict:
    coh = nettoyage["controles"]["cout_agglomeration_somme_vs_sous_totaux"]
    coherence = coh.get("part_ecart_inf_1pct") if coh.get("comparaisons", 0) else None
    lignes = nettoyage["couverture"]["cout_agglomeration"]["lignes"]
    checks = {
        "Données : sous-totaux officiels reproduits":
            coherence is None or coherence >= q["coherence_min"],
        "Données : volume suffisant (> 1000 lignes)": lignes > 1000,
        f"Modèle : MAPE test ≤ {q['mape_max']} %": modele["test_MAPE_pct"] <= q["mape_max"],
        "Modèle : au moins aussi bon que la référence B1":
            modele["test_MAPE_pct"] <= modele["test_MAPE_B1_tendance_serie"] + 1e-9,
    }
    return {"ok": all(checks.values()), "checks": checks, "coherence": coherence, "lignes": lignes}


def resume_markdown(modele: dict, verdict: dict) -> str:
    lines = [
        "## Règle de qualité — prévision du coût de construction",
        "",
        f"**Modèle retenu :** `{modele['modele']}` ({modele.get('famille', '')})",
        "",
        "| Indicateur | Valeur |",
        "|---|---|",
        f"| MAPE test (2023-2024) | {modele['test_MAPE_pct']:.3f} % |",
        f"| MAE test | {modele['test_MAE_DH_m2']:.1f} DH/m² |",
        f"| MAPE référence B1 | {modele['test_MAPE_B1_tendance_serie']:.3f} % |",
        f"| Lignes de données | {verdict['lignes']} |",
        "",
        "| Contrôle | Résultat |",
        "|---|---|",
    ]
    lines += [f"| {k} | {'✅' if v else '❌'} |" for k, v in verdict["checks"].items()]
    lines += ["", f"**Verdict : {'ACCEPTÉ ✅' if verdict['ok'] else 'REFUSÉ ❌'}**"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="results/modele_final.json")
    ap.add_argument("--nettoyage", default="data/processed/rapport_nettoyage.json")
    ap.add_argument("--params", default="params.yaml")
    ap.add_argument("--resume", help="fichier où écrire le résumé Markdown")
    a = ap.parse_args()

    params = yaml.safe_load(Path(a.params).read_text(encoding="utf-8")) or {}
    q = {**DEFAULTS, **(params.get("qualite") or {})}
    modele = json.loads(Path(a.modele).read_text(encoding="utf-8"))
    nettoyage = json.loads(Path(a.nettoyage).read_text(encoding="utf-8"))

    verdict = evaluate(modele, nettoyage, q)
    md = resume_markdown(modele, verdict)
    print(md)
    if a.resume:
        with open(a.resume, "a", encoding="utf-8") as f:
            f.write(md + "\n")
    sys.exit(0 if verdict["ok"] else 1)


if __name__ == "__main__":
    main()
