"""From-scratch linear algebra using exact Fraction arithmetic (no floating-point error).
Libraries (numpy/scipy) are used ONLY in tests for validation."""
from fractions import Fraction
from functools import reduce
from math import gcd


def to_fraction_matrix(M):
    return [[Fraction(x) for x in row] for row in M]


def rref(M):
    """Gauss-Jordan elimination. Returns (reduced matrix, pivot column list)."""
    A = to_fraction_matrix(M)
    rows = len(A)
    cols = len(A[0]) if rows else 0
    pivots, r = [], 0
    for c in range(cols):
        if r >= rows:
            break
        p = next((i for i in range(r, rows) if A[i][c] != 0), None)
        if p is None:
            continue                      # no pivot -> free column
        A[r], A[p] = A[p], A[r]           # row swap
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]     # scale pivot to 1
        for i in range(rows):             # eliminate above and below
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
    return A, pivots


def rank(M):
    """Rank = number of pivots in the reduced echelon form."""
    return len(rref(M)[1]) if M and M[0] else 0


def nullspace(M):
    """Basis of {x : Mx = 0}: one vector per free variable (rank-nullity)."""
    R, pivots = rref(M)
    cols = len(M[0])
    basis = []
    for f in (c for c in range(cols) if c not in pivots):
        v = [Fraction(0)] * cols
        v[f] = Fraction(1)
        for i, pc in enumerate(pivots):
            v[pc] = -R[i][f]
        basis.append(v)
    return basis


def to_smallest_integers(v):
    """Scale a rational vector to the smallest whole numbers (lcm of denominators, then gcd)."""
    lcm = reduce(lambda a, b: a * b // gcd(a, b), (x.denominator for x in v), 1)
    ints = [int(x * lcm) for x in v]
    g = reduce(gcd, (abs(i) for i in ints), 0) or 1
    ints = [i // g for i in ints]
    first = next((i for i in ints if i != 0), 0)
    return [-i for i in ints] if first < 0 else ints


def matvec(A, x):
    return [sum(Fraction(a) * Fraction(b) for a, b in zip(row, x)) for row in A]
