#!/usr/bin/env python3
"""
Étape 2a — Inspection des fichiers téléchargés (avant nettoyage).

Pour chaque CSV de data/raw/cout et data/raw/indice :
  encodage, séparateur, colonnes, nombre de lignes, années couvertes,
  valeurs distinctes des colonnes texte, nombre de « Non disponible ».
Détecte aussi les fichiers identiques (même SHA-256) dans manifest.csv.

Écrit le rapport dans docs/inspection_donnees.md (réutilisable dans le rapport final).

Usage :
    .venv\\Scripts\\python.exe src\\inspect_data.py
"""

import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
REPORT = Path("docs/inspection_donnees.md")
MAX_DISTINCT = 25  # au-delà, on affiche seulement le nombre de valeurs distinctes


def read_csv_robust(path: Path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    try:
        sep = csv.Sniffer().sniff(text[:5000], delimiters=";,\t|").delimiter
    except csv.Error:
        sep = ";"
    df = pd.read_csv(io.StringIO(text), sep=sep, dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    return df, enc, sep


def describe(path: Path) -> list:
    out = []
    try:
        df, enc, sep = read_csv_robust(path)
    except Exception as e:
        return [f"### `{path.relative_to(RAW)}`", f"**ERREUR de lecture** : {e}", ""]

    out.append(f"### `{path.relative_to(RAW)}`")
    out.append(f"- encodage : `{enc}` · séparateur : `{sep}` · "
               f"**{len(df)} lignes** × {len(df.columns)} colonnes")
    out.append(f"- colonnes : {', '.join(f'`{c}`' for c in df.columns)}")

    nd = int((df.apply(lambda s: s.str.strip().str.lower()) == "non disponible").sum().sum())
    out.append(f"- valeurs « Non disponible » : {nd}")

    for col in df.columns:
        values = df[col].str.strip()
        filled = values[(values != "") & (values.str.lower() != "non disponible")]
        numeric = pd.to_numeric(filled.str.replace(",", ".", regex=False), errors="coerce")
        share_num = numeric.notna().mean() if len(filled) else 0.0
        if "ann" in col.lower():
            years = sorted(numeric.dropna().astype(int).unique())
            out.append(f"- `{col}` (années) : {years[0]} → {years[-1]} ({len(years)} valeurs)"
                       if years else f"- `{col}` : aucune année lisible")
        elif share_num > 0.9:
            out.append(f"- `{col}` (numérique) : min {numeric.min():.2f} · "
                       f"médiane {numeric.median():.2f} · max {numeric.max():.2f}")
        else:
            distinct = values.unique()
            if len(distinct) <= MAX_DISTINCT:
                out.append(f"- `{col}` ({len(distinct)} valeurs) : "
                           + " | ".join(sorted(map(str, distinct))))
            else:
                out.append(f"- `{col}` : {len(distinct)} valeurs distinctes "
                           f"(ex. {' | '.join(map(str, distinct[:8]))} …)")
    out.append("")
    return out


def duplicates_from_manifest() -> list:
    man = RAW / "manifest.csv"
    if not man.exists():
        return ["(manifest.csv introuvable)"]
    groups = defaultdict(list)
    with man.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            groups[row["sha256"]].append(f"{row['jeu_de_donnees']} → `{row['fichier']}`")
    dups = [g for g in groups.values() if len(g) > 1]
    if not dups:
        return ["Aucun fichier en double."]
    lines = []
    for g in dups:
        lines.append("- **Contenu identique** :")
        lines += [f"  - {x}" for x in g]
    return lines


def main():
    files = sorted((RAW / "cout").glob("*.csv")) + sorted((RAW / "indice").glob("*.csv"))
    if not files:
        sys.exit("Aucun CSV dans data/raw/cout ou data/raw/indice : lance d'abord collect_data.py")

    lines = ["# Inspection des données brutes", "",
             "## Fichiers en double (même empreinte SHA-256)", ""]
    lines += duplicates_from_manifest()
    lines += ["", "## Détail par fichier", ""]
    for f in files:
        lines += describe(f)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nRapport écrit dans {REPORT}")


if __name__ == "__main__":
    main()
