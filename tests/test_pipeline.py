"""
Tests unitaires lancés par GitHub Actions (et en local avec `pytest -q`).

Ils vérifient les règles qui garantissent la qualité du projet :
  - le nettoyage lit le type et la région dans le nom de colonne (fichiers mal nommés) ;
  - les noms sont harmonisés ;
  - les variables de prévision n'utilisent jamais l'année à prédire (pas de fuite) ;
  - une année manquante dans une série n'est pas remplacée par une mauvaise année ;
  - les modèles « tendance » et « hybride » font bien ce qu'ils annoncent ;
  - la règle de qualité refuse un modèle trop mauvais.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build_features  # noqa: E402
import clean_data  # noqa: E402
import quality_gate  # noqa: E402
from models_custom import NUM, HybridRegressor, TrendBaseline, to_cost  # noqa: E402

CORPS = clean_data.CORPS


# --------------------------------------------------------------------------- #
# Nettoyage
# --------------------------------------------------------------------------- #
def test_type_et_region_lus_dans_la_colonne():
    cols = ["Agglomération", "Type", "Standing", "Corps de métier", "Année",
            "Coût de construction des agglomérations de la région Tanger-Tétouan-Al Hoceïma (en DH)"]
    kind, level, region, _ = clean_data.describe_file(Path("indice/fichier_mal_nomme.csv"), cols)
    assert (kind, level, region) == ("cout", "agglomeration", "Tanger-Tétouan-Al Hoceïma")


def test_fichier_indice_regional():
    cols = ["Région", "Type", "Standing", "Corps de métier", "Année", "Indices des coûts"]
    kind, level, region, _ = clean_data.describe_file(Path("x.csv"), cols)
    assert (kind, level, region) == ("indice", "region", None)


@pytest.mark.parametrize("brut, attendu", [
    ("Économique", "Economique"),
    ("  Moyen   Standing ", "Moyen Standing"),
    ("Electricité", "Electricité"),
])
def test_harmonisation_des_libelles(brut, attendu):
    assert clean_data.canon(brut) == attendu


def test_noms_en_majuscules():
    assert clean_data.nice_place("DAKHLA") == "Dakhla"
    assert clean_data.nice_place("El Kelaâ des Sraghna") == "El Kelaâ des Sraghna"


def test_non_disponible_devient_manquant():
    s = clean_data.parse_value(pd.Series(["1301,97", "Non disponible", "250.5"]))
    assert s.iloc[0] == pytest.approx(1301.97)
    assert np.isnan(s.iloc[1])
    assert s.iloc[2] == pytest.approx(250.5)


# --------------------------------------------------------------------------- #
# Variables de prévision
# --------------------------------------------------------------------------- #
def _series(annees, couts, lieu="A", region="R"):
    rows = []
    for a, c in zip(annees, couts):
        for corps in CORPS:
            rows.append({"region": region, "lieu": lieu, "type": "Villa", "standing": "Economique",
                         "corps_metier": corps, "annee": a, "cout_dh": c / len(CORPS)})
    return pd.DataFrame(rows)


def test_retards_corrects_et_pas_de_fuite():
    agg = _series([2017, 2018, 2019, 2020], [1000, 1100, 1210, 1452])
    f = build_features.add_features(build_features.totals(agg)).set_index("annee")
    assert f.loc[2019, "cout_lag1"] == pytest.approx(1100)
    assert f.loc[2019, "cout_lag2"] == pytest.approx(1000)
    assert f.loc[2019, "hausse_lag1"] == pytest.approx(0.10)
    assert f.loc[2020, "hausse"] == pytest.approx(0.20)
    # la hausse nationale utilisée pour 2020 est celle de 2019 (10 %), pas celle de 2020 (20 %)
    assert f.loc[2020, "hausse_nationale_lag1"] == pytest.approx(0.10)


def test_annee_manquante_pas_de_mauvais_retard():
    agg = _series([2017, 2018, 2020, 2021], [1000, 1100, 1200, 1300])   # 2019 manquante
    f = build_features.add_features(build_features.totals(agg)).set_index("annee")
    assert np.isnan(f.loc[2020, "cout_lag1"])     # 2018 n'est PAS l'année précédente de 2020
    assert np.isnan(f.loc[2021, "cout_lag2"])


def test_combinaison_incomplete_ignoree():
    agg = _series([2017], [1000])
    agg = agg[agg["corps_metier"] != "Electricité"]          # 6 corps de métier sur 7
    assert build_features.totals(agg).empty


# --------------------------------------------------------------------------- #
# Modèles
# --------------------------------------------------------------------------- #
def _X(**cols):
    base = {c: [0.0] for c in NUM}
    base.update({k: [v] for k, v in cols.items()})
    return pd.DataFrame(base)


def test_tendance_moyenne():
    X = _X(hausse_lag1=0.04, hausse_nationale_lag1=0.02)
    assert TrendBaseline(["hausse_lag1", "hausse_nationale_lag1"]).predict(X)[0] == pytest.approx(0.03)


def test_hybride_ajoute_la_correction():
    class Constant:
        def fit(self, X, y):
            self.v = float(np.mean(y))
            return self

        def predict(self, X):
            return np.full(len(X), self.v)

    X = pd.concat([_X(hausse_lag1=0.02), _X(hausse_lag1=0.04)], ignore_index=True)
    y = np.array([0.05, 0.07])                       # correction moyenne = 0.03
    m = HybridRegressor(Constant(), ["hausse_lag1"]).fit(X, y)
    assert m.predict(X) == pytest.approx([0.05, 0.07])


def test_cout_prevu():
    df = pd.DataFrame({"cout_lag1": [3000.0]})
    assert to_cost(df, [0.05])[0] == pytest.approx(3150.0)


# --------------------------------------------------------------------------- #
# Règle de qualité
# --------------------------------------------------------------------------- #
NETTOYAGE_OK = {
    "controles": {"cout_agglomeration_somme_vs_sous_totaux": {"comparaisons": 10, "part_ecart_inf_1pct": 1.0}},
    "couverture": {"cout_agglomeration": {"lignes": 21700}},
}
Q = {"mape_max": 6.0, "coherence_min": 0.99}


def test_regle_qualite_accepte():
    modele = {"test_MAPE_pct": 3.95, "test_MAPE_B1_tendance_serie": 4.11}
    assert quality_gate.evaluate(modele, NETTOYAGE_OK, Q)["ok"]


def test_regle_qualite_refuse_modele_moins_bon_que_B1():
    modele = {"test_MAPE_pct": 4.5, "test_MAPE_B1_tendance_serie": 4.11}
    assert not quality_gate.evaluate(modele, NETTOYAGE_OK, Q)["ok"]


def test_regle_qualite_refuse_donnees_incoherentes():
    mauvais = {**NETTOYAGE_OK, "controles": {"cout_agglomeration_somme_vs_sous_totaux":
                                             {"comparaisons": 10, "part_ecart_inf_1pct": 0.80}}}
    modele = {"test_MAPE_pct": 3.0, "test_MAPE_B1_tendance_serie": 4.11}
    assert not quality_gate.evaluate(modele, mauvais, Q)["ok"]
