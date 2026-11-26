import numpy as np
import pytest
from scipy.linalg import null_space
from db.sample_data import SAMPLE_REACTIONS
from math_engine.balancer import balance, build_matrix, parse_equation, verify

def test_normal_propane():
    r = balance("C3H8 + O2 -> CO2 + H2O")
    assert r.coefficients == [1, 5, 3, 4]
    assert r.balanced_equation == "C3H8 + 5 O2 -> 3 CO2 + 4 H2O"

def test_edge_dimension_two():
    r = balance("H2 + O2 -> H2O + H2O2")
    assert r.status == "multiple" and r.nullity == 2
    assert sorted(map(tuple, r.basis)) == [(1, 1, 0, 1), (2, 1, 2, 0)]

def test_edge_impossible():
    assert balance("H2 -> O2").status == "impossible"

def test_edge_bad_input():
    with pytest.raises(ValueError): balance("H2 + O2 H2O")

def test_matrix_sign_convention():
    el, A = build_matrix(*parse_equation("H2 + O2 -> H2O"))
    assert el == ["H", "O"] and A == [[2, 0, -2], [0, 2, -1]]

@pytest.mark.parametrize("eq", SAMPLE_REACTIONS)
def test_all_sample_reactions_vs_scipy(eq):
    r = balance(eq)
    assert verify(r)
    assert r.nullity == null_space(np.array(r.matrix, dtype=float)).shape[1]
    assert r.status in ("balanced", "multiple")

def test_at_least_15_balanced():
    assert sum(balance(e).status != "impossible" for e in SAMPLE_REACTIONS) >= 15
