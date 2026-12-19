"""
Tests de l'API (sans MLflow ni modèle réel : on remplace le chargement par un faux modèle).
Lancés par GitHub Actions avec `pytest -q tests`.
"""

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import api.main as api

CLE = "cle-de-test"


class FauxModele:
    """Prévoit toujours une hausse de 5 %."""

    def predict(self, X):
        return np.full(len(X), 0.05)


def fausses_donnees(_model_dir):
    ref = pd.DataFrame([{
        "region": "Souss-Massa", "lieu": "Agadir", "type": "Villa", "standing": "Economique",
        "annee_prevue": 2025, "derniere_annee": 2024, "cout_lag1": 3000.0, "cout_lag2": 2900.0,
        "hausse_lag1": 0.034, "hausse_region_lag1": 0.03, "hausse_nationale_lag1": 0.02,
        "niveau_vs_region_lag1": 1.0,
        **{f"part_{c}": 1 / len(api.CORPS) for c in api.CORPS},
    }])
    meta = {"nom_run": "FINAL_test", "version": "7", "test_MAPE_pct": 4.0}
    return FauxModele(), ref, meta


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "load_artifacts", fausses_donnees)
    monkeypatch.setattr(api, "API_KEY", CLE)
    api._appels.clear()
    with TestClient(api.app) as c:
        yield c


DEMANDE = {"ville": "agadir", "type": "Villa", "standing": "Economique", "surface_m2": 200}


def test_health(client):
    r = client.get("/health").json()
    assert r["statut"] == "ok" and r["version"] == "7"


def test_options(client):
    r = client.get("/options").json()
    assert r["villes_par_region"] == {"Souss-Massa": ["Agadir"]}


def test_cle_obligatoire(client):
    assert client.post("/estimate", json=DEMANDE).status_code == 401
    assert client.post("/estimate", json=DEMANDE, headers={"X-API-Key": "mauvaise"}).status_code == 401


def test_estimation(client):
    r = client.post("/estimate", json=DEMANDE, headers={"X-API-Key": CLE})
    assert r.status_code == 200
    e = r.json()
    assert e["annee_estimee"] == 2025
    assert e["cout_m2_dh"] == pytest.approx(3150.0)          # 3000 × 1,05
    assert e["cout_total_dh"] == pytest.approx(630000.0)     # × 200 m²
    assert sum(p["cout_dh"] for p in e["repartition"]) == pytest.approx(630000.0, rel=1e-3)
    bas, haut = e["fourchette_total_dh"]
    assert bas < e["cout_total_dh"] < haut
    assert e["extrapolation"] is False


def test_annee_lointaine_extrapolee(client):
    e = client.post("/estimate", json={**DEMANDE, "annee": 2027}, headers={"X-API-Key": CLE}).json()
    assert e["extrapolation"] is True
    assert e["cout_m2_dh"] == pytest.approx(3000 * 1.05 ** 3, rel=1e-4)


@pytest.mark.parametrize("modif, code", [
    ({"ville": "Paris"}, 404),                 # ville inconnue
    ({"standing": "Social"}, 404),             # combinaison non publiée
    ({"surface_m2": 5}, 422),                  # surface hors limites
    ({"type": "Château"}, 422),                # type inconnu
    ({"annee": 2040}, 422),                    # trop loin dans le futur
])
def test_entrees_invalides(client, modif, code):
    r = client.post("/estimate", json={**DEMANDE, **modif}, headers={"X-API-Key": CLE})
    assert r.status_code == code


def test_limitation_de_debit(client, monkeypatch):
    monkeypatch.setattr(api, "RATE_LIMIT", 3)
    codes = [client.post("/estimate", json=DEMANDE, headers={"X-API-Key": CLE}).status_code
             for _ in range(4)]
    assert codes == [200, 200, 200, 429]
