"""
Étape 5b — API REST d'estimation du coût de construction (FastAPI).

Endpoints
  GET  /health      état du service (sans clé) : modèle chargé, version
  GET  /options     villes disponibles par région et combinaisons type × standing (sans clé)
  POST /estimate    estimation pour une ville, un type, un standing et une surface (clé requise)
  GET  /docs        documentation interactive (Swagger) générée automatiquement

Sécurité (chapitre 8) : clé d'API dans l'en-tête X-API-Key (variable d'environnement API_KEY),
validation stricte des entrées (Pydantic), limitation du nombre d'appels par minute,
aucune trace de la clé dans les réponses.

Lancement local (depuis la racine du projet) :
    uvicorn api.main:app --reload
"""

import json
import logging
import os
import secrets
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from enum import Enum
from pathlib import Path

import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

MODEL_DIR = Path(os.getenv("MODEL_DIR", Path(__file__).resolve().parent / "model"))
API_KEY = os.getenv("API_KEY", "dev-key-a-changer")
RATE_LIMIT = int(os.getenv("RATE_LIMIT_PAR_MINUTE", "60"))
HORIZON_MAX = 3  # années au-delà de la dernière année publiée

log = logging.getLogger("api")
CORPS = ["Gros œuvre", "Revêtement des sols et murs", "Menuiserie bois, aluminium ou fer",
         "Peinture, plâtre et vitrerie", "Electricité", "Plomberie et sanitaire", "Autres travaux"]
CAT_COLS = ["region", "type", "standing"]
NUM_COLS = ["cout_lag1", "cout_lag2", "hausse_lag1", "hausse_region_lag1",
            "hausse_nationale_lag1", "niveau_vs_region_lag1"]


class TypeBatiment(str, Enum):
    villa = "Villa"
    immeuble = "Immeuble"
    maison_marocaine = "Maison Marocaine"


class Standing(str, Enum):
    social = "Social"
    economique = "Economique"
    moyen = "Moyen Standing"
    haut = "Haut Standing"


class Demande(BaseModel):
    ville: str = Field(..., min_length=2, max_length=60, examples=["Agadir"])
    type: TypeBatiment = Field(..., examples=["Villa"])
    standing: Standing = Field(..., examples=["Economique"])
    surface_m2: float = Field(..., gt=20, le=5000, description="surface construite en m²", examples=[200])
    annee: int | None = Field(None, description="année visée (par défaut : la prochaine année)")


class Poste(BaseModel):
    corps_metier: str
    part_pct: float
    cout_dh: float


class Estimation(BaseModel):
    ville: str
    region: str
    type: str
    standing: str
    surface_m2: float
    annee_estimee: int
    cout_m2_dh: float
    cout_total_dh: float
    fourchette_total_dh: tuple[float, float]
    hausse_annuelle_prevue_pct: float
    derniere_valeur_publiee: dict
    extrapolation: bool
    repartition: list[Poste]
    modele: dict


# --------------------------------------------------------------------------- #
# Chargement du modèle (une seule fois au démarrage)
# --------------------------------------------------------------------------- #
def load_artifacts(model_dir: Path):
    import mlflow.pyfunc
    model = mlflow.pyfunc.load_model(str(model_dir / "model"))
    ref = pd.read_csv(model_dir / "reference.csv")
    meta = json.loads((model_dir / "metadata.json").read_text(encoding="utf-8"))
    return model, ref, meta


STATE: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    if API_KEY == "dev-key-a-changer":
        log.warning("API_KEY non définie : clé de développement utilisée (à changer en production).")
    STATE["model"], STATE["ref"], STATE["meta"] = load_artifacts(MODEL_DIR)
    STATE["ref"]["_ville"] = STATE["ref"]["lieu"].str.lower().str.strip()
    yield
    STATE.clear()


app = FastAPI(title="Estimation du coût de construction au Maroc",
              description="Prévision du coût de construction au m² par agglomération, type et standing "
                          "(données MATNUHPV, data.gov.ma, licence ODbL).",
              version="1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["X-API-Key", "Content-Type"])


# --------------------------------------------------------------------------- #
# Sécurité : clé d'API + limitation de débit
# --------------------------------------------------------------------------- #
_appels: dict[str, deque] = defaultdict(deque)


def verifier_cle(x_api_key: str | None = Header(None)) -> str:
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Clé d'API absente ou invalide (en-tête X-API-Key).")
    return x_api_key


def limiter(request: Request, cle: str = Depends(verifier_cle)) -> None:
    now, fenetre = time.monotonic(), _appels[cle]
    while fenetre and now - fenetre[0] > 60:
        fenetre.popleft()
    if len(fenetre) >= RATE_LIMIT:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            f"Limite de {RATE_LIMIT} appels par minute atteinte.")
    fenetre.append(now)


# --------------------------------------------------------------------------- #
# Endpoints
# --------------------------------------------------------------------------- #
@app.get("/health")
def health():
    meta = STATE.get("meta", {})
    return {"statut": "ok" if "model" in STATE else "modèle non chargé",
            "modele": meta.get("nom_run"), "version": meta.get("version"),
            "date_export": meta.get("date_export")}


@app.get("/options")
def options():
    ref = STATE["ref"]
    villes = {r: sorted(g["lieu"].unique().tolist()) for r, g in ref.groupby("region")}
    combos = {v: sorted({(t, s) for t, s in zip(g["type"], g["standing"])})
              for v, g in ref.groupby("lieu")}
    return {"villes_par_region": villes,
            "combinaisons_par_ville": {v: [{"type": t, "standing": s} for t, s in c]
                                       for v, c in combos.items()}}


@app.post("/estimate", response_model=Estimation, dependencies=[Depends(limiter)])
def estimate(d: Demande):
    ref, meta = STATE["ref"], STATE["meta"]
    ligne = ref[(ref["_ville"] == d.ville.lower().strip()) & (ref["type"] == d.type.value)
                & (ref["standing"] == d.standing.value)]
    if ligne.empty:
        if not (ref["_ville"] == d.ville.lower().strip()).any():
            raise HTTPException(404, f"Ville inconnue : « {d.ville} ». Voir GET /options.")
        raise HTTPException(404, f"Pas de données publiées pour {d.type.value} – {d.standing.value} "
                                 f"à {d.ville}. Voir GET /options.")
    r = ligne.iloc[0]

    annee_prevue = int(r["annee_prevue"])
    annee = d.annee or annee_prevue
    if not annee_prevue <= annee <= int(r["derniere_annee"]) + HORIZON_MAX:
        raise HTTPException(422, f"Année possible pour cette ville : de {annee_prevue} "
                                 f"à {int(r['derniere_annee']) + HORIZON_MAX}.")

    X = pd.DataFrame([{**{c: float(r[c]) if pd.notna(r[c]) else 0.0 for c in NUM_COLS},
                       **{c: str(r[c]) for c in CAT_COLS}}])
    hausse = float(STATE["model"].predict(X)[0])
    nb_annees = annee - int(r["derniere_annee"])
    cout_m2 = float(r["cout_lag1"]) * (1 + hausse) ** nb_annees   # au-delà d'un an : hausse répétée

    total = cout_m2 * d.surface_m2
    marge = (meta.get("test_MAPE_pct") or 5.0) / 100 * (1 + 0.5 * (nb_annees - 1))
    postes = [Poste(corps_metier=c, part_pct=round(float(r[f"part_{c}"]) * 100, 1),
                    cout_dh=round(total * float(r[f"part_{c}"]), 0))
              for c in CORPS if pd.notna(r.get(f"part_{c}"))]

    return Estimation(
        ville=r["lieu"], region=r["region"], type=d.type.value, standing=d.standing.value,
        surface_m2=d.surface_m2, annee_estimee=annee,
        cout_m2_dh=round(cout_m2, 2), cout_total_dh=round(total, 0),
        fourchette_total_dh=(round(total * (1 - marge), 0), round(total * (1 + marge), 0)),
        hausse_annuelle_prevue_pct=round(hausse * 100, 2),
        derniere_valeur_publiee={"annee": int(r["derniere_annee"]), "cout_m2_dh": round(float(r["cout_lag1"]), 2)},
        extrapolation=nb_annees > 1,
        repartition=postes,
        modele={"nom": meta.get("nom_run"), "version": meta.get("version"),
                "erreur_moyenne_test_pct": meta.get("test_MAPE_pct")},
    )



@app.get("/", include_in_schema=False)
def accueil():
    return RedirectResponse("/docs")
