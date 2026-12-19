#!/usr/bin/env python3
"""
Étape 1 — Collecte des données « coût de construction » depuis data.gov.ma (API CKAN).

Télécharge :
  - data/raw/cout/    : coûts de construction (régional + agglomérations), CSV
  - data/raw/indice/  : indices du coût de construction (base 100 = 2017), CSV
  - data/raw/materiaux/ (option --materiaux) : prix et indices des matériaux, XLSX
et écrit data/raw/manifest.csv (source, date de mise à jour, empreinte SHA-256)
pour tracer exactement quelle version des données a servi.

Usage :
    python src/collect_data.py              # coûts + indices
    python src/collect_data.py --materiaux  # + prix des matériaux
"""

import argparse
import csv
import hashlib
import sys
import time
import unicodedata
from pathlib import Path

import requests

API = "https://data.gov.ma/data/api/3/action/package_search"
UA = "EMSI-projet-cout-construction/0.1 (projet etudiant) python-requests"


def norm(text: str) -> str:
    """minuscules sans accents, pour comparer les titres."""
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def category(title: str):
    t = norm(title)
    if t.startswith("indice du cout de construction"):
        return "indice"
    if t.startswith("cout de construction"):
        return "cout"
    if t.startswith("prix et indices des materiaux de construction"):
        return "materiaux"
    return None


def search(session: requests.Session, query: str) -> list:
    """Tous les jeux de données correspondant à la requête (pagination)."""
    results, start, rows = [], 0, 100
    while True:
        r = session.get(API, params={"q": query, "rows": rows, "start": start}, timeout=60)
        r.raise_for_status()
        payload = r.json()
        if not payload.get("success"):
            raise RuntimeError(f"Réponse API en échec : {payload.get('error')}")
        res = payload["result"]
        results += res["results"]
        start += rows
        if start >= res["count"]:
            return results


def download(session: requests.Session, url: str, dest: Path, retries: int = 4) -> bool:
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            r = session.get(url, timeout=120)
            r.raise_for_status()
            tmp.write_bytes(r.content)
            tmp.replace(dest)
            return True
        except requests.RequestException as e:
            print(f"  essai {attempt}/{retries} échoué ({type(e).__name__}) : {dest.name}",
                  file=sys.stderr)
            time.sleep(3 * attempt)
    tmp.unlink(missing_ok=True)
    return False


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="data/raw")
    p.add_argument("--materiaux", action="store_true",
                   help="télécharger aussi les prix et indices des matériaux (XLSX)")
    args = p.parse_args()

    out = Path(args.out)
    wanted = {"cout", "indice"} | ({"materiaux"} if args.materiaux else set())
    s = requests.Session()
    s.headers["User-Agent"] = UA

    print("1) Recherche des jeux de données…")
    packages = {pkg["name"]: pkg for pkg in search(s, "coût de construction")}
    if args.materiaux:
        packages.update({pkg["name"]: pkg for pkg in search(s, "matériaux de construction")})

    selected = []
    for pkg in packages.values():
        cat = category(pkg.get("title", ""))
        if cat in wanted:
            selected.append((cat, pkg))
    print(f"   → {len(selected)} jeux retenus sur {len(packages)} trouvés")
    for cat in sorted(wanted):
        print(f"     {cat:10s}: {sum(1 for c, _ in selected if c == cat)}")

    print("2) Téléchargement…")
    manifest = []
    for cat, pkg in sorted(selected, key=lambda x: (x[0], x[1]["name"])):
        for res in pkg.get("resources", []):
            fmt = (res.get("format") or "").lower()
            if fmt not in ("csv", "xlsx", "xls"):
                continue
            url = res["url"]
            fname = url.rsplit("/", 1)[-1] or f"{res['id']}.{fmt}"
            dest = out / cat / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            ok = download(s, url, dest)
            print(f"   {'OK ' if ok else 'ÉCHEC'} {cat}/{fname}")
            if ok:
                manifest.append({
                    "categorie": cat,
                    "fichier": f"{cat}/{fname}",
                    "jeu_de_donnees": pkg["name"],
                    "titre": pkg.get("title", ""),
                    "producteur": (pkg.get("organization") or {}).get("title", ""),
                    "licence": pkg.get("license_title", ""),
                    "maj_portail": pkg.get("metadata_modified", ""),
                    "url": url,
                    "sha256": sha256(dest),
                    "octets": dest.stat().st_size,
                })

    man_path = out / "manifest.csv"
    with man_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()) if manifest else ["fichier"])
        w.writeheader()
        w.writerows(manifest)
    print(f"\nTerminé : {len(manifest)} fichiers. Traçabilité : {man_path}")


if __name__ == "__main__":
    main()
