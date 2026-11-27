"""Basic checks on helper functions and frozen tables. Run: python3 -m pytest tests"""
import importlib.util
import pandas as pd
import pytest

def load(path):
    spec = importlib.util.spec_from_file_location("m", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

m12 = load("scripts/12_build_pair_table.py")
obs = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})

@pytest.mark.parametrize("raw,expected", [("MESH:D001241", "D001241"), ("mesh:D1", "D1"), ("5777.0", "5777"),
                                           (" 5777 ", "5777"), ("D000082", "D000082")])
def test_nid(raw, expected):
    assert m12.nid(raw) == expected

def test_istrue():
    s = pd.Series(["True", "1", "yes", "false", "0", ""])
    assert m12.istrue(s).tolist() == [True, True, True, False, False, False]

def test_population_size():
    assert obs.dtxsid.nunique() == m12.EXPECTED_POP

def test_outcomes_disjoint_and_binary():
    assert set(obs.y.unique()) <= {0, 1}
    assert ((obs.y == 1) & (obs.identifier_only == 1)).sum() == 0

def test_activity_bounds():
    a = obs.A_strict.dropna()
    assert a.between(0, 1).all()

def test_within_plus_mean_is_activity():
    d = obs.dropna(subset=["A_strict", "A_within", "A_chem_mean"])
    assert ((d.A_within + d.A_chem_mean) - d.A_strict).abs().max() < 1e-6

def test_unique_observation_ids():
    k = obs.groupby(["scope", "dtxsid", "gid", "relationship"]).size()
    assert k.max() == 1
