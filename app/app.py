"""
Étape 6 — Application web Flask : « Combien coûte la construction de ma maison ? »

L'application ne contient AUCUN modèle : elle appelle l'API (étape 5).
La clé d'API reste côté serveur Flask : elle n'est jamais envoyée au navigateur.

Variables d'environnement :
    API_URL   adresse de l'API          (défaut : http://127.0.0.1:8000)
    API_KEY   clé d'API                 (défaut : dev-key-a-changer)

Lancement local (depuis la racine du projet, l'API tournant déjà) :
    flask --app app.app run --debug
puis http://127.0.0.1:5000
"""

import os
import time

import requests
from flask import Flask, render_template, request

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
API_KEY = os.getenv("API_KEY", "dev-key-a-changer")
TIMEOUT = 10
MAX_COMPARAISONS = 9

TYPES = ["Villa", "Immeuble", "Maison Marocaine"]
STANDINGS = ["Social", "Economique", "Moyen Standing", "Haut Standing"]

app = Flask(__name__)
_cache: dict = {}


# --------------------------------------------------------------------------- #
# Appels à l'API
# --------------------------------------------------------------------------- #
class ErreurAPI(Exception):
    pass


def api_get(path: str) -> dict:
    try:
        r = requests.get(f"{API_URL}{path}", timeout=TIMEOUT)
    except requests.RequestException as e:
        raise ErreurAPI(f"L'API est injoignable ({API_URL}). Est-elle démarrée ?") from e
    if r.status_code != 200:
        raise ErreurAPI(f"Erreur de l'API ({r.status_code}).")
    return r.json()


def api_estimate(payload: dict) -> dict:
    try:
        r = requests.post(f"{API_URL}/estimate", json=payload, timeout=TIMEOUT,
                          headers={"X-API-Key": API_KEY})
    except requests.RequestException as e:
        raise ErreurAPI(f"L'API est injoignable ({API_URL}). Est-elle démarrée ?") from e
    if r.status_code == 200:
        return r.json()
    detail = r.json().get("detail") if r.headers.get("content-type", "").startswith("application/json") else None
    if r.status_code == 401:
        raise ErreurAPI("Clé d'API refusée : vérifie la variable API_KEY de l'application.")
    if r.status_code == 429:
        raise ErreurAPI("Trop de demandes en une minute : réessaie dans un instant.")
    if isinstance(detail, list):   # erreur de validation Pydantic
        detail = "; ".join(d.get("msg", "") for d in detail)
    raise ErreurAPI(detail or f"Erreur de l'API ({r.status_code}).")


def options() -> dict:
    """Villes et combinaisons disponibles (gardées 10 minutes en mémoire)."""
    if "options" not in _cache or time.time() - _cache["t"] > 600:
        _cache["options"], _cache["t"] = api_get("/options"), time.time()
    return _cache["options"]


def comparaison(region: str, type_: str, standing: str, surface: float, annee, opts: dict) -> list:
    """Coût au m² de la même construction dans les autres villes de la région."""
    villes = [v for v in opts["villes_par_region"].get(region, [])
              if {"type": type_, "standing": standing} in opts["combinaisons_par_ville"].get(v, [])]
    out = []
    for v in villes[:MAX_COMPARAISONS]:
        try:
            e = api_estimate({"ville": v, "type": type_, "standing": standing,
                              "surface_m2": surface, **({"annee": annee} if annee else {})})
            out.append({"ville": v, "cout_m2": e["cout_m2_dh"]})
        except ErreurAPI:
            continue                       # ville où cette année n'est pas disponible
    return sorted(out, key=lambda x: x["cout_m2"])


# --------------------------------------------------------------------------- #
# Pages
# --------------------------------------------------------------------------- #
@app.route("/", methods=["GET", "POST"])
def index():
    ctx = {"form": {}, "resultat": None, "erreur": None, "comparaison": [],
           "types": TYPES, "standings": STANDINGS}
    try:
        ctx["options"] = options()
    except ErreurAPI as e:
        ctx["options"] = {"villes_par_region": {}, "combinaisons_par_ville": {}}
        ctx["erreur"] = str(e)
        return render_template("index.html", **ctx)

    if request.method == "POST":
        f = request.form
        ctx["form"] = f
        try:
            surface = float(f.get("surface_m2", "").replace(",", "."))
            annee = int(f["annee"]) if f.get("annee") else None
        except ValueError:
            ctx["erreur"] = "La surface et l'année doivent être des nombres."
            return render_template("index.html", **ctx)
        if not 20 < surface <= 5000:
            ctx["erreur"] = "La surface doit être comprise entre 21 et 5 000 m²."
            return render_template("index.html", **ctx)
        payload = {"ville": f.get("ville", ""), "type": f.get("type", ""),
                   "standing": f.get("standing", ""), "surface_m2": surface,
                   **({"annee": annee} if annee else {})}
        try:
            res = api_estimate(payload)
            ctx["resultat"] = res
            ctx["comparaison"] = comparaison(res["region"], res["type"], res["standing"],
                                             surface, annee, ctx["options"])
        except ErreurAPI as e:
            ctx["erreur"] = str(e)
    return render_template("index.html", **ctx)


@app.route("/health")
def health():
    try:
        api = api_get("/health")
    except ErreurAPI as e:
        return {"application": "ok", "api": str(e)}, 503
    return {"application": "ok", "api": api}


@app.template_filter("dh")
def format_dh(x) -> str:
    """663885 → « 663 885 »"""
    return f"{x:,.0f}".replace(",", "\u202f")


if __name__ == "__main__":
    app.run(debug=True)
