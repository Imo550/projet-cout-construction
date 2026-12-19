"""
Tests de l'application web Flask (l'API est remplacée par de fausses réponses).
"""

import pytest

import app.app as web

OPTIONS = {
    "villes_par_region": {"Souss-Massa": ["Agadir", "Tiznit"]},
    "combinaisons_par_ville": {
        "Agadir": [{"type": "Villa", "standing": "Economique"}],
        "Tiznit": [{"type": "Villa", "standing": "Economique"}],
    },
}


def fausse_estimation(payload):
    if payload["ville"] == "Paris":
        raise web.ErreurAPI("Ville inconnue : « Paris ».")
    cout_m2 = {"Agadir": 3300.0, "Tiznit": 2900.0}[payload["ville"]]
    total = cout_m2 * payload["surface_m2"]
    return {
        "ville": payload["ville"], "region": "Souss-Massa", "type": payload["type"],
        "standing": payload["standing"], "surface_m2": payload["surface_m2"], "annee_estimee": 2025,
        "cout_m2_dh": cout_m2, "cout_total_dh": total, "fourchette_total_dh": [total * 0.96, total * 1.04],
        "hausse_annuelle_prevue_pct": 2.1, "derniere_valeur_publiee": {"annee": 2024, "cout_m2_dh": 3232.0},
        "extrapolation": False,
        "repartition": [{"corps_metier": "Gros œuvre", "part_pct": 47.6, "cout_dh": total * 0.476}],
        "modele": {"nom": "FINAL_test", "version": "3", "erreur_moyenne_test_pct": 3.95},
    }


@pytest.fixture
def client(monkeypatch):
    web._cache.clear()
    monkeypatch.setattr(web, "api_get", lambda path: OPTIONS)
    monkeypatch.setattr(web, "api_estimate", fausse_estimation)
    return web.app.test_client()


FORM = {"ville": "Agadir", "type": "Villa", "standing": "Economique", "surface_m2": "200", "annee": ""}


def test_page_accueil(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Votre projet" in r.get_data(as_text=True)


def test_estimation_affichee(client):
    html = client.post("/", data=FORM).get_data(as_text=True)
    assert "660\u202f000 DH" in html                       # 3300 × 200, format français
    assert "Gros œuvre" in html
    assert 'id="comparaison"' in html                       # 2 villes → graphique de comparaison


def test_cle_jamais_envoyee_au_navigateur(client, monkeypatch):
    monkeypatch.setattr(web, "API_KEY", "cle-ultra-secrete")
    html = client.post("/", data=FORM).get_data(as_text=True)
    assert "cle-ultra-secrete" not in html


def test_erreur_api_affichee(client):
    html = client.post("/", data={**FORM, "ville": "Paris"}).get_data(as_text=True)
    assert "Ville inconnue" in html


@pytest.mark.parametrize("surface", ["abc", "5", "99999"])
def test_surface_invalide(client, surface):
    html = client.post("/", data={**FORM, "surface_m2": surface}).get_data(as_text=True)
    assert "⚠" in html


def test_api_injoignable(monkeypatch):
    web._cache.clear()
    monkeypatch.setattr(web, "API_URL", "http://127.0.0.1:9")    # port fermé
    html = web.app.test_client().get("/").get_data(as_text=True)
    assert "injoignable" in html
