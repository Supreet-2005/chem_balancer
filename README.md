# Chemical Equation Balancer (Linear Algebra Project 12)

**Problem:** Balance chemical equations (incl. brackets like Ca(OH)2) by treating atom conservation
as a homogeneous linear system Ax = 0 and finding the null space of the element-count matrix.

## Setup
```
pip install -r requirements.txt
python -m pytest -q            # 39 tests
streamlit run app/app.py       # UI; click "Load 16 sample reactions" to fill the DB
```
(Add screenshots to `report/screenshots/` and link them here.)

## Structure
| Folder | Content |
|---|---|
| `math_engine/` | From-scratch RREF, rank, null space, integer scaling (exact Fractions), balancer |
| `db/` | `schema.sql`, `queries.sql`, `sample_data.py` (16 reactions), `database.py` (SQLite) |
| `ds/` | Stack-based bracket parser + hash map element counts |
| `app/` | Streamlit UI |
| `tests/` | normal / edge / library-comparison tests (numpy, scipy used only here) |
| `report/` | Final report (PDF) + concept map |

## How it works
1. Parse each compound with a stack -> hash map {element: count}.
2. Build A: rows = elements, columns = compounds, reactants +, products -.
3. Gauss-Jordan -> RREF, pivots -> rank. Nullity = columns - rank.
4. Null space basis -> scale to smallest integers (lcm, gcd) -> coefficients.
5. nullity 1 = unique balancing; nullity >= 2 = show basis; nullity 0 = impossible.

## Integrity
Core algorithms written by the team; numpy/scipy used only for validation. Declare any AI/online help here.
