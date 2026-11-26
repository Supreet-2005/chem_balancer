"""Build the element-count matrix A and balance via the null space of A."""
import re
from dataclasses import dataclass, field

from ds.formula_parser import parse_formula
from math_engine.linalg import rank, nullspace, to_smallest_integers, matvec


@dataclass
class BalanceResult:
    equation: str
    reactants: list
    products: list
    elements: list
    matrix: list                  # rows = elements, cols = compounds
    rank: int
    nullity: int
    status: str                   # balanced | multiple | impossible
    basis: list = field(default_factory=list)       # integer basis vectors
    coefficients: list = None
    balanced_equation: str = ""
    message: str = ""


def parse_equation(eq):
    parts = re.split(r"->|=>|→|=", eq)
    if len(parts) != 2:
        raise ValueError("Use one arrow, e.g.  H2 + O2 -> H2O")
    sides = []
    for side in parts:
        comps = [c.strip() for c in side.split("+") if c.strip()]
        if not comps:
            raise ValueError("Both sides need at least one compound")
        sides.append(comps)
    return sides[0], sides[1]


def build_matrix(reactants, products):
    """Reactants positive, products negative; one row per element, one column per compound."""
    counts = [parse_formula(c) for c in reactants + products]   # hash maps
    elements = []
    for d in counts:
        for el in d:
            if el not in elements:
                elements.append(el)
    sign = [1] * len(reactants) + [-1] * len(products)
    A = [[sign[j] * counts[j].get(el, 0) for j in range(len(counts))] for el in elements]
    return elements, A


def format_equation(reactants, products, coeffs):
    f = lambda c, n: (f"{n} " if n != 1 else "") + c
    left = " + ".join(f(c, n) for c, n in zip(reactants, coeffs[:len(reactants)]))
    right = " + ".join(f(c, n) for c, n in zip(products, coeffs[len(reactants):]))
    return f"{left} -> {right}"


def balance(eq):
    reactants, products = parse_equation(eq)
    elements, A = build_matrix(reactants, products)
    r = rank(A)
    basis = [to_smallest_integers(v) for v in nullspace(A)]
    res = BalanceResult(eq, reactants, products, elements, A, r, len(basis), "impossible", basis)
    if not basis:
        res.message = "Null space is {0}: only the trivial solution, so no balancing exists."
    elif len(basis) == 1:
        v = basis[0]
        if all(x > 0 for x in v):
            res.status, res.coefficients = "balanced", v
            res.balanced_equation = format_equation(reactants, products, v)
            res.message = "Null space has dimension 1: unique balancing."
        else:
            res.message = "Solution has zero/negative entries: not physically valid."
    else:
        res.status = "multiple"
        res.message = (f"Null space has dimension {len(basis)}: {len(basis)} independent "
                       "balancings (any non-negative combination also balances).")
        res.balanced_equation = " | ".join(
            format_equation(reactants, products, v) for v in basis if all(x >= 0 for x in v))
    return res


def verify(res):
    """Check A x = 0 exactly for every basis vector."""
    return all(all(c == 0 for c in matvec(res.matrix, v)) for v in res.basis)
