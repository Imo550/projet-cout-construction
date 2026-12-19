#!/usr/bin/env python3
"""
Étape 2b — Nettoyage et fusion des données « coût de construction ».

Règles appliquées (justifiées dans docs/inspection_donnees.md) :
  1. Le type de fichier (coût ou indice) et la région sont lus dans le NOM DE LA COLONNE
     de valeurs, pas dans le nom du fichier : le portail contient des fichiers mal nommés
     (ex. coûts de Tanger publiés comme « indice »).
  2. On ne garde que les lignes de détail : 3 types × 4 standings × 7 corps de métier.
     Les lignes « Total … » et « ST … » (sous-totaux) sont retirées pour ne pas compter
     deux fois les mêmes montants ; elles servent seulement à un contrôle de cohérence.
  3. « Non disponible » et les valeurs 0 deviennent des valeurs manquantes (un corps de
     métier à 0 DH n'a pas de sens) ; les lignes sans valeur sont retirées.
  4. Les noms sont harmonisés (accents, majuscules : « DAKHLA » → « Dakhla »).

Sorties (data/processed/) :
  couts_agglomerations.csv   coûts détaillés par agglomération (format long)
  couts_regions.csv          coûts détaillés par région (format long)
  indices_agglomerations.csv / indices_regions.csv
  rapport_nettoyage.json     chiffres de chaque étape + contrôles de cohérence

Usage :
    .venv\\Scripts\\python.exe src\\clean_data.py
"""

import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")

TYPES = ["Villa", "Immeuble", "Maison Marocaine"]
STANDINGS = ["Social", "Economique", "Moyen Standing", "Haut Standing"]
CORPS = [
    "Gros œuvre",
    "Revêtement des sols et murs",
    "Menuiserie bois, aluminium ou fer",
    "Peinture, plâtre et vitrerie",
    "Electricité",
    "Plomberie et sanitaire",
    "Autres travaux",
]
INDEX_SUSPECT = (30, 300)  # un indice base 100 hors de cette plage est signalé


# --------------------------------------------------------------------------- #
# Outils de normalisation
# --------------------------------------------------------------------------- #
def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def key(s: str) -> str:
    """forme de comparaison : sans accents, minuscules, espaces simples."""
    return re.sub(r"\s+", " ", strip_accents(str(s))).strip().lower()


CANON = {key(v): v for v in TYPES + STANDINGS + CORPS}


def canon(s: str) -> str:
    """ramène une valeur à sa forme officielle si elle est connue (« Économique » → « Economique »)."""
    s = re.sub(r"\s+", " ", str(s)).strip()
    return CANON.get(key(s), s)


def nice_place(s: str) -> str:
    """« DAKHLA » → « Dakhla », sans toucher aux noms déjà bien écrits."""
    s = re.sub(r"\s+", " ", str(s)).strip()
    return s.title() if s.isupper() else s


def parse_value(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.replace("\u00a0", "", regex=False)
    s = s.str.replace(" ", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")  # « Nondisponible » → NaN


def describe_file(path: Path, columns: list):
    """(kind, level, region) à partir des colonnes du fichier."""
    valcol = columns[-1]
    k = key(valcol)
    kind = "cout" if k.startswith("cout") else "indice" if k.startswith("indice") else None
    level = "agglomeration" if key(columns[0]).startswith("agglomeration") else "region"
    m = re.search(r"r[ée]gion\s+(.+?)\s*(\(en dh\))?\s*$", valcol, flags=re.IGNORECASE)
    region = m.group(1).strip() if (m and level == "agglomeration") else None
    return kind, level, region, valcol


# --------------------------------------------------------------------------- #
# Lecture + nettoyage d'un fichier
# --------------------------------------------------------------------------- #
def load(path: Path, stats: dict):
    df = pd.read_csv(path, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    kind, level, region, valcol = describe_file(path, list(df.columns))
    if kind is None:
        stats["fichiers_ignores"].append(str(path))
        return None, None

    place_col = "Agglomération" if level == "agglomeration" else "Région"
    out = pd.DataFrame({
        "region": region if level == "agglomeration" else df[place_col].map(nice_place),
        "lieu": df[place_col].map(nice_place),
        "type": df["Type"].map(canon),
        "standing": df["Standing"].map(canon),
        "corps_metier": df["Corps de métier"].map(canon),
        "annee": pd.to_numeric(df["Année"], errors="coerce").astype("Int64"),
        "valeur": parse_value(df[valcol]),
        "fichier": str(path.relative_to(RAW)),
    })
    if level == "region":
        out = out.drop(columns="lieu")

    s = stats.setdefault(f"{kind}_{level}", {
        "fichiers": [], "lignes_brutes": 0, "lignes_total_ou_sous_total": 0,
        "non_disponible_ou_vide": 0, "zeros": 0, "lignes_finales": 0,
    })
    s["fichiers"].append({"fichier": str(path.relative_to(RAW)),
                          "region_lue": region, "lignes": len(df)})
    s["lignes_brutes"] += len(df)

    # sous-totaux (ST) conservés à part pour le contrôle de cohérence
    st_mask = out["corps_metier"].str.startswith("ST ")
    subtotals = out[st_mask & out["type"].isin(TYPES) & out["standing"].isin(STANDINGS)].copy()

    detail = out["type"].isin(TYPES) & out["standing"].isin(STANDINGS) & out["corps_metier"].isin(CORPS)
    s["lignes_total_ou_sous_total"] += int((~detail).sum())
    out = out[detail].copy()

    s["non_disponible_ou_vide"] += int(out["valeur"].isna().sum())
    zeros = out["valeur"] == 0
    s["zeros"] += int(zeros.sum())
    out.loc[zeros, "valeur"] = np.nan
    out = out.dropna(subset=["valeur", "annee"])
    s["lignes_finales"] += len(out)
    return (kind, level, out), subtotals


def consistency_check(detail: pd.DataFrame, subtotals: pd.DataFrame, keys: list) -> dict:
    """Compare la somme des 7 corps de métier aux sous-totaux « ST » publiés."""
    if subtotals.empty:
        return {"comparaisons": 0}
    summed = detail.groupby(keys, as_index=False).agg(somme=("valeur", "sum"),
                                                     n_corps=("valeur", "size"))
    summed = summed[summed["n_corps"] == len(CORPS)]  # seulement les combinaisons complètes
    st = subtotals.dropna(subset=["valeur"]).groupby(keys, as_index=False)["valeur"].first()
    merged = summed.merge(st, on=keys)
    if merged.empty:
        return {"comparaisons": 0}
    rel = (merged["somme"] - merged["valeur"]).abs() / merged["valeur"]
    return {
        "comparaisons": int(len(merged)),
        "ecart_relatif_median": round(float(rel.median()), 5),
        "part_ecart_inf_1pct": round(float((rel < 0.01).mean()), 4),
    }


# --------------------------------------------------------------------------- #
def main():
    files = sorted((RAW / "cout").glob("*.csv")) + sorted((RAW / "indice").glob("*.csv"))
    if not files:
        raise SystemExit("Aucun fichier : lance d'abord src/collect_data.py")

    stats = {"fichiers_ignores": []}
    parts, subs = {}, {}
    for f in files:
        res, st = load(f, stats)
        if res is None:
            continue
        kind, level, df = res
        parts.setdefault((kind, level), []).append(df)
        subs.setdefault((kind, level), []).append(st)

    OUT.mkdir(parents=True, exist_ok=True)
    report = {"etapes": stats, "controles": {}, "couverture": {}}

    for (kind, level), dfs in sorted(parts.items()):
        df = pd.concat(dfs, ignore_index=True)
        keys = ["region"] + (["lieu"] if level == "agglomeration" else []) + \
               ["type", "standing", "corps_metier", "annee"]

        # doublons exacts (même fichier publié deux fois) puis conflits
        n0 = len(df)
        df = df.drop_duplicates(subset=keys + ["valeur"])
        conflicts = int(df.duplicated(subset=keys).sum())
        df = df.groupby(keys, as_index=False).agg(valeur=("valeur", "mean"),
                                                  fichier=("fichier", "first"))
        name = f"{kind}_{level}"
        report["etapes"][name]["doublons_retires"] = n0 - len(df) - conflicts
        report["etapes"][name]["conflits_moyennes"] = conflicts

        col = "cout_dh" if kind == "cout" else "indice_base100_2017"
        df = df.rename(columns={"valeur": col}).sort_values(keys)
        fname = {"cout": "couts", "indice": "indices"}[kind] + \
                ("_agglomerations.csv" if level == "agglomeration" else "_regions.csv")
        df.to_csv(OUT / fname, index=False, encoding="utf-8-sig")

        sub = pd.concat(subs[(kind, level)], ignore_index=True)
        if kind == "cout":
            report["controles"][f"{name}_somme_vs_sous_totaux"] = consistency_check(
                df.rename(columns={col: "valeur"}), sub, keys[:-2] + ["annee"])
        else:
            lo, hi = INDEX_SUSPECT
            bad = df[(df[col] < lo) | (df[col] > hi)]
            report["controles"][f"{name}_valeurs_suspectes"] = {
                "plage_attendue": [lo, hi], "nombre": int(len(bad)),
                "exemples": bad.head(5).to_dict(orient="records"),
            }

        report["couverture"][name] = {
            "lignes": int(len(df)),
            "regions": sorted(df["region"].unique().tolist()),
            "lieux": int(df["lieu"].nunique()) if "lieu" in df else None,
            "annees_par_region": {r: [int(g["annee"].min()), int(g["annee"].max())]
                                  for r, g in df.groupby("region")},
        }
        print(f"✔ {fname:30s} {len(df):6d} lignes")

    (OUT / "rapport_nettoyage.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"Rapport : {OUT / 'rapport_nettoyage.json'}")

    # résumé lisible
    for name, s in report["etapes"].items():
        if isinstance(s, dict):
            print(f"\n[{name}] brutes={s['lignes_brutes']}  totaux/ST retirés={s['lignes_total_ou_sous_total']}"
                  f"  ND={s['non_disponible_ou_vide']}  zéros={s['zeros']}  finales={s['lignes_finales']}")
    for name, c in report["controles"].items():
        print(f"{name}: {c if 'suspectes' not in name else {k: c[k] for k in ('plage_attendue', 'nombre')}}")
    cov = report["couverture"].get("cout_agglomeration")
    if cov:
        print(f"\nCoûts par agglomération : {len(cov['regions'])} régions, {cov['lieux']} agglomérations")


if __name__ == "__main__":
    main()
