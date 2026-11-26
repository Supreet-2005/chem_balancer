import pytest
from ds.formula_parser import parse_formula

def test_parse_normal(): assert parse_formula("H2O") == {"H": 2, "O": 1}
def test_parse_brackets(): assert parse_formula("Ca(OH)2") == {"Ca": 1, "O": 2, "H": 2}
def test_parse_nested_edge(): assert parse_formula("K4[Fe(CN)6]") == {"K": 4, "Fe": 1, "C": 6, "N": 6}
def test_parse_invalid():
    for bad in ["Ca(OH", "OH)2", "h2o", "H2O$"]:
        with pytest.raises(ValueError): parse_formula(bad)
def test_parse_total_atoms_by_hand():   # Fe2(SO4)3 -> Fe2 S3 O12 = 17 atoms
    assert sum(parse_formula("Fe2(SO4)3").values()) == 17
