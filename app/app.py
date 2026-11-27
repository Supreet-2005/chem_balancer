"""Streamlit UI (single file).  Run from project root:  streamlit run app/app.py"""
import html
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import streamlit as st

from db.database import connect, history, save_result, status_counts
from db.sample_data import SAMPLE_REACTIONS
from ds.formula_parser import parse_formula
from math_engine.balancer import balance, verify
from math_engine.linalg import rref


# ---------------- HTML helpers ----------------

def pretty(formula):
    """Ca(OH)2 -> Ca(OH)<sub>2</sub>"""
    return re.sub(r"(?<=[A-Za-z\)\]])(\d+)", r"<sub>\1</sub>", formula)


def tile(formula, coef):
    cls = "one" if coef == 1 else ""
    zero = " zero" if coef == 0 else ""
    return (f'<div class="tile{zero}"><span class="coef {cls}">{coef}</span>{pretty(formula)}</div>')


def equation_tiles(reactants, products, coeffs):
    n = len(reactants)
    left = '<span class="op">+</span>'.join(tile(f, c) for f, c in zip(reactants, coeffs[:n]))
    right = '<span class="op">+</span>'.join(tile(f, c) for f, c in zip(products, coeffs[n:]))
    return f'<div class="eq">{left}<span class="op">&rarr;</span>{right}</div>'


def matrix_table(rows, col_names, row_names, n_reactants=None, pivots=None, ndigits_free=True):
    """HTML table. If pivots is given, colour pivot columns teal and free columns amber."""
    def col_cls(j):
        if pivots is None:
            return ""
        return "piv" if j in pivots else "free"
    head = "<tr><th></th>"
    for j, name in enumerate(col_names):
        side = ""
        if n_reactants is not None:
            side = f'<span class="side">{"reactant" if j < n_reactants else "product"}</span>'
        head += f'<th class="{col_cls(j)}">{pretty(name)}{side}</th>'
    body = ""
    for rn, row in zip(row_names, rows):
        body += f'<tr><th class="rowlab">{rn}</th>'
        for j, v in enumerate(row):
            neg = "neg" if (isinstance(v, (int, Fraction)) and v < 0) else ""
            body += f'<td class="{col_cls(j)} {neg}">{v}</td>'
        body += "</tr>"
    return f'<table class="mx">{head}</tr>{body}</table>'


def verdict(kind, text):
    return f'<div class="verdict"><span class="dot {kind}"></span>{text}</div>'


# ---------------- Styling ----------------
CSS = r'''@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Atkinson+Hyperlegible:wght@400;700&family=IBM+Plex+Mono:wght@400;600&display=swap');
:root{--ink:#1D2B2F;--teal:#0E6F78;--amber:#E9A820;--coral:#C4513A;--paper:#FBFCFA;--bg:#EEF1EC;}
.stApp{background-color:var(--bg);
  background-image:linear-gradient(rgba(29,43,47,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(29,43,47,.055) 1px,transparent 1px);
  background-size:28px 28px;font-family:'Atkinson Hyperlegible',system-ui,sans-serif;color:var(--ink);}
header[data-testid="stHeader"],footer,#MainMenu{visibility:hidden;height:0;}
.block-container{max-width:980px;padding-top:2.2rem;}
h1.hero{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:3rem;line-height:1.02;margin:0 0 .5rem;letter-spacing:-.02em;}
p.lede{font-size:1.15rem;max-width:34em;margin:0 0 .3rem;line-height:1.45;}
p.note{font-size:.95rem;max-width:40em;opacity:.75;margin:0 0 1.4rem;line-height:1.45;}
/* input */
.stTextInput input{font-family:'IBM Plex Mono',monospace;font-size:1.15rem;background:var(--paper);border:2px solid var(--ink);border-radius:4px;padding:.7rem .9rem;}
.stTextInput input:focus{border-color:var(--teal);box-shadow:4px 4px 0 var(--teal);}
.stTextInput label p{font-weight:700;}
/* example buttons */
.stButton button{background:var(--paper);color:var(--ink);border:1.5px solid var(--ink);border-radius:4px;font-family:'Atkinson Hyperlegible',sans-serif;font-weight:700;box-shadow:2px 2px 0 var(--ink);transition:transform .08s,box-shadow .08s;}
.stButton button:hover{border-color:var(--ink);color:var(--ink);transform:translate(-1px,-1px);box-shadow:3px 3px 0 var(--teal);}
.stButton button:active{transform:translate(2px,2px);box-shadow:0 0 0 var(--ink);}
/* verdict */
.verdict{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:1.5rem;margin:1.6rem 0 .6rem;display:flex;align-items:center;gap:.6rem;}
.verdict .dot{width:.9rem;height:.9rem;border-radius:50%;display:inline-block;}
.dot.ok{background:var(--teal)}.dot.multi{background:var(--amber)}.dot.bad{background:var(--coral)}
/* element tiles: the memorable bit */
.eq{display:flex;flex-wrap:wrap;align-items:center;gap:.7rem .5rem;margin:.4rem 0 1.2rem;}
.tile{position:relative;background:var(--paper);border:2px solid var(--ink);border-radius:4px;padding:1.5rem 1rem .7rem 1.1rem;min-width:4.2rem;text-align:center;font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:1.45rem;box-shadow:3px 3px 0 var(--ink);}
.tile sub{font-size:.7em;}
.tile .coef{position:absolute;top:-.8rem;left:-.7rem;background:var(--amber);color:var(--ink);border:2px solid var(--ink);border-radius:50%;width:2rem;height:2rem;display:flex;align-items:center;justify-content:center;font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:1.05rem;}
.tile .coef.one{background:var(--paper);opacity:.55;font-weight:600;}
.tile.zero{opacity:.35;box-shadow:none;border-style:dashed;}
.op{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:1.6rem;padding:0 .2rem;}
/* tabs */
.stTabs [data-baseweb="tab-list"]{gap:.3rem;border-bottom:2px solid var(--ink);}
.stTabs [data-baseweb="tab"]{font-weight:700;border-radius:4px 4px 0 0;padding:.5rem 1rem;}
.stTabs [aria-selected="true"]{background:var(--ink);color:var(--paper);}
.stTabs [aria-selected="true"] p{color:var(--paper);}
.stTabs [data-baseweb="tab-highlight"]{display:none;}
/* matrices */
table.mx{border-collapse:collapse;margin:.4rem 0 .8rem;font-family:'IBM Plex Mono',monospace;background:var(--paper);}
table.mx th,table.mx td{border:1px solid rgba(29,43,47,.25);padding:.45rem .8rem;text-align:center;}
table.mx th{font-weight:600;background:#E4EAE5;}
table.mx th.rowlab{text-align:right;background:#E4EAE5;}
table.mx td.neg{color:var(--coral);}
table.mx td.piv,table.mx th.piv{background:rgba(14,111,120,.16);}
table.mx td.free,table.mx th.free{background:rgba(233,168,32,.25);}
table.mx .side{display:block;font-family:'Atkinson Hyperlegible',sans-serif;font-size:.7rem;font-weight:400;opacity:.7;}
.legend span{display:inline-block;padding:.1rem .6rem;margin-right:.5rem;border-radius:3px;font-size:.85rem;border:1px solid rgba(29,43,47,.3);}
.legend .p{background:rgba(14,111,120,.16)}.legend .f{background:rgba(233,168,32,.25)}
.ledger td.ok{color:var(--teal);font-weight:700;}
.stat{display:inline-block;margin-right:2rem;}
.stat b{font-family:'Bricolage Grotesque',sans-serif;font-size:2.2rem;display:block;line-height:1;}
.stat span{font-size:.85rem;opacity:.75;}
.margin-note{border-left:4px solid var(--amber);padding:.2rem 0 .2rem .9rem;margin:.8rem 0;max-width:40em;}
@media (max-width:640px){h1.hero{font-size:2.1rem}.tile{font-size:1.1rem;min-width:3rem}}
@media (prefers-reduced-motion:reduce){.stButton button{transition:none}}

/* ---- force readable colours even if the browser/Streamlit is in dark mode ---- */
.stApp,.stApp p,.stApp li,.stApp label,.stApp span,.stApp h1,.stApp h2,.stApp h3,.stMarkdown,.stCaption,[data-testid="stCaptionContainer"]{color:var(--ink);}
.stTextInput input,.stTextInput input::placeholder{color:var(--ink) !important;-webkit-text-fill-color:var(--ink) !important;caret-color:var(--teal);}
.stTextInput input{font-weight:600;}
.stTextInput div[data-baseweb="input"],.stTextInput div[data-baseweb="base-input"]{background:var(--paper) !important;}
.stButton button,.stButton button p{color:var(--ink) !important;}
.stTabs [data-baseweb="tab"] p{color:var(--ink) !important;font-weight:700;}
.stTabs [aria-selected="true"] p{color:var(--paper) !important;}
.tile,.tile sub,table.mx,table.mx th,table.mx td{color:var(--ink) !important;}
table.mx td.neg{color:var(--coral) !important;}
.verdict,.eq .op{color:var(--ink) !important;}
table.mx.hist td{text-align:left;font-size:.9rem;}
.histwrap{max-height:22rem;overflow:auto;border:2px solid var(--ink);border-radius:4px;background:var(--paper);}
.histwrap table.mx{margin:0;width:100%;}
.histwrap th{position:sticky;top:0;}
'''

# ---------------- Page ----------------
st.set_page_config(page_title="Equation Balancer", page_icon="⚗️", layout="centered")
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

EXAMPLES = [
    ("Burning propane", "C3H8 + O2 -> CO2 + H2O"),
    ("Rusting iron", "Fe + O2 -> Fe2O3"),
    ("Burning glucose", "C6H12O6 + O2 -> CO2 + H2O"),
    ("Antacid-style", "Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O"),
    ("Two valid answers", "H2 + O2 -> H2O + H2O2"),
    ("The big one", "K4[Fe(CN)6] + H2SO4 + H2O -> K2SO4 + FeSO4 + (NH4)2SO4 + CO"),
    ("Can't be balanced", "H2 -> O2"),
]
if "eq" not in st.session_state:
    st.session_state.eq = EXAMPLES[0][1]
if "last_saved" not in st.session_state:
    st.session_state.last_saved = None


def pick(eq):
    st.session_state.eq = eq


con = connect()

st.markdown('<h1 class="hero">Equation balancer</h1>', unsafe_allow_html=True)
st.markdown('<p class="lede">Type a reaction. We count the atoms, build a matrix and solve it.</p>'
            '<p class="note">Every element gives one equation: atoms in minus atoms out is zero. '
            'The balancing is whatever that matrix sends to zero, its null space.</p>',
            unsafe_allow_html=True)

st.text_input("Your reaction", key="eq",
              help="Use -> between the sides and + between compounds. Brackets like Ca(OH)2 work.")
cols = st.columns(4)
for i, (label, eq) in enumerate(EXAMPLES):
    cols[i % 4].button(label, key=f"ex{i}", on_click=pick, args=(eq,), use_container_width=True)

eq = st.session_state.eq
try:
    res = balance(eq)
except ValueError as e:
    st.markdown(verdict("bad", "That doesn't look like a reaction yet"), unsafe_allow_html=True)
    st.write(str(e))
    res = None

if res:
    if st.session_state.last_saved != eq:
        save_result(con, res)
        st.session_state.last_saved = eq
    names = res.reactants + res.products
    n = len(names)

    # ---------- verdict + tiles ----------
    if res.status == "balanced":
        st.markdown(verdict("ok", "Balanced, and there's only one way to do it"), unsafe_allow_html=True)
        st.markdown(equation_tiles(res.reactants, res.products, res.coefficients), unsafe_allow_html=True)
        chosen = res.coefficients
    elif res.status == "multiple":
        st.markdown(verdict("multi", f"{res.nullity} independent ways to balance this"), unsafe_allow_html=True)
        valid = [v for v in res.basis if all(x >= 0 for x in v)]
        for v in valid:
            st.markdown(equation_tiles(res.reactants, res.products, v), unsafe_allow_html=True)
        st.markdown('<div class="margin-note">Any whole-number mix of these also balances. '
                    'A zero means that compound isn\'t needed in that version.</div>', unsafe_allow_html=True)
        chosen = valid[0] if valid else res.basis[0]
    else:
        st.markdown(verdict("bad", "This one can't be balanced"), unsafe_allow_html=True)
        st.write(res.message)
        chosen = None

    # ---------- the working ----------
    t1, t2, t3, t4, t5 = st.tabs(["The matrix", "Row reduction", "Null space", "Atom check", "Notebook"])

    with t1:
        st.write("One row per element, one column per compound. Reactants count as positive, "
                 "products as negative, so a row adds up to zero exactly when that element balances.")
        st.markdown(matrix_table(res.matrix, names, res.elements, n_reactants=len(res.reactants)),
                    unsafe_allow_html=True)

    R, piv = rref(res.matrix)
    with t2:
        st.write("Gauss-Jordan elimination tidies the matrix until each pivot is a lone 1.")
        st.markdown('<div class="legend"><span class="p">pivot column</span>'
                    '<span class="f">free column</span></div>', unsafe_allow_html=True)
        st.markdown(matrix_table(R, names, res.elements, pivots=set(piv)), unsafe_allow_html=True)
        st.markdown(f'<span class="stat"><b>{res.rank}</b><span>rank (pivots)</span></span>'
                    f'<span class="stat"><b>{n}</b><span>compounds</span></span>'
                    f'<span class="stat"><b>{res.nullity}</b><span>nullity = {n} − {res.rank}</span></span>',
                    unsafe_allow_html=True)

    with t3:
        if not res.basis:
            st.write("Every column has a pivot, so the only solution is all zeros. "
                     "Nothing balances, because the matrix loses no information.")
        else:
            free = [names[j] for j in range(n) if j not in piv]
            st.write("Each free column gives one basis vector. Set that compound to 1, "
                     "let the pivot columns follow, then scale to the smallest whole numbers.")
            st.markdown("Free: " + ", ".join(pretty(f) for f in free), unsafe_allow_html=True)
            st.markdown(matrix_table(res.basis, names, [f"v{i+1}" for i in range(len(res.basis))],
                                     n_reactants=len(res.reactants)), unsafe_allow_html=True)
            st.write("A·v = 0 for every basis vector:", "yes ✅" if verify(res) else "no ❌")

    with t4:
        if chosen is None:
            st.write("There's no valid balancing to check.")
        else:
            st.write("Multiply each compound's atoms by its coefficient and compare the two sides.")
            counts = [parse_formula(c) for c in names]
            rows = ""
            for el in res.elements:
                l = sum(chosen[j] * counts[j].get(el, 0) for j in range(len(res.reactants)))
                r = sum(chosen[j] * counts[j].get(el, 0) for j in range(len(res.reactants), n))
                rows += (f"<tr><th class='rowlab'>{el}</th><td>{l}</td><td>{r}</td>"
                         f"<td class='ok'>{'✓' if l == r else '✗'}</td></tr>")
            st.markdown('<table class="mx ledger"><tr><th></th><th>left</th><th>right</th><th></th></tr>'
                        f"{rows}</table>", unsafe_allow_html=True)

    with t5:
        st.write("Every reaction you try is saved to a local SQLite database.")
        if st.button("Add the 16 sample reactions"):
            for e in SAMPLE_REACTIONS:
                save_result(con, balance(e))
            st.rerun()
        rows = history(con)[:60]
        if not rows:
            st.write("Nothing saved yet. Balance a reaction and it will show up here.")
        else:
            trs = "".join(
                f"<tr><td>{r[0]}</td><td>{html.escape(r[1])}</td><td>{r[2]}</td>"
                f"<td>{html.escape(r[3] or '-')}</td><td>{r[4]}</td></tr>" for r in rows)
            st.markdown('<div class="histwrap"><table class="mx hist"><tr><th>#</th><th>Reaction</th>'
                        f'<th>Result</th><th>Balanced as</th><th>When</th></tr>{trs}</table></div>',
                        unsafe_allow_html=True)
        st.caption("Totals: " + ", ".join(f"{s} {c}" for s, c in status_counts(con)))
