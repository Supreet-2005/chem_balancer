import json
import os
import sqlite3

from ds.formula_parser import parse_formula

HERE = os.path.dirname(__file__)
DEFAULT_DB = os.path.join(HERE, "balancer.db")


def connect(path=DEFAULT_DB):
    con = sqlite3.connect(path)
    with open(os.path.join(HERE, "schema.sql")) as f:
        con.executescript(f.read())
    return con


def save_result(con, res):
    cur = con.cursor()
    cur.execute("INSERT INTO reactions(equation, matrix_rank, nullity) VALUES (?,?,?)",
                (res.equation, res.rank, res.nullity))
    rid = cur.lastrowid
    for side, comps in (("reactant", res.reactants), ("product", res.products)):
        for pos, formula in enumerate(comps):
            cur.execute("INSERT OR IGNORE INTO compounds(formula, element_counts) VALUES (?,?)",
                        (formula, json.dumps(parse_formula(formula))))
            cid = cur.execute("SELECT id FROM compounds WHERE formula=?", (formula,)).fetchone()[0]
            cur.execute("INSERT INTO reaction_compounds VALUES (?,?,?,?)", (rid, cid, side, pos))
    coeffs = res.coefficients if res.coefficients else res.basis
    cur.execute("INSERT INTO balanced_results(reaction_id,status,coefficients,balanced_equation) "
                "VALUES (?,?,?,?)", (rid, res.status, json.dumps(coeffs), res.balanced_equation))
    con.commit()
    return rid


def history(con):
    return con.execute(
        "SELECT r.id, r.equation, b.status, b.balanced_equation, r.created_at "
        "FROM reactions r JOIN balanced_results b ON b.reaction_id=r.id "
        "ORDER BY r.id DESC").fetchall()


def status_counts(con):
    return con.execute("SELECT status, COUNT(*) FROM balanced_results GROUP BY status").fetchall()
