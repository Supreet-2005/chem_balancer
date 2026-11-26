from fractions import Fraction
import numpy as np
from scipy.linalg import null_space
from math_engine.linalg import rref, rank, nullspace, to_smallest_integers, matvec

A = [[1, 2, 3], [2, 4, 6], [1, 0, 1]]

# rref
def test_rref_normal():
    R, piv = rref([[1, 2], [3, 4]])
    assert piv == [0, 1] and R == [[1, 0], [0, 1]]
def test_rref_edge_zero_matrix():
    assert rref([[0, 0], [0, 0]])[1] == []
def test_rref_vs_numpy_rank():
    assert len(rref(A)[1]) == np.linalg.matrix_rank(np.array(A))

# rank
def test_rank_normal(): assert rank([[1, 0], [0, 1]]) == 2
def test_rank_edge_dependent_rows(): assert rank(A) == 2
def test_rank_vs_numpy():
    M = np.random.default_rng(0).integers(-3, 4, (5, 7))
    assert rank(M.tolist()) == np.linalg.matrix_rank(M)

# nullspace
def test_nullspace_normal():
    v = nullspace([[1, 1, 0], [0, 1, 1]])
    assert len(v) == 1 and all(c == 0 for c in matvec([[1, 1, 0], [0, 1, 1]], v[0]))
def test_nullspace_edge_full_rank(): assert nullspace([[1, 0], [0, 1]]) == []
def test_nullspace_vs_scipy():
    M = np.array([[2, 0, -2, -2], [0, 2, -1, -2]])
    assert len(nullspace(M.tolist())) == null_space(M).shape[1]

# integer scaling
def test_scale_normal(): assert to_smallest_integers([Fraction(1, 2), Fraction(1), Fraction(3, 2)]) == [1, 2, 3]
def test_scale_edge_negative_sign(): assert to_smallest_integers([Fraction(-2), Fraction(-4)]) == [1, 2]
def test_scale_vs_numpy_gcd():
    v = to_smallest_integers([Fraction(6), Fraction(9), Fraction(12)])
    assert np.gcd.reduce(v) == 1 and v == [2, 3, 4]
