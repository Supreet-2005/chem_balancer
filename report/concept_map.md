# Linear Algebra concept map
| Concept | Where used | Why it works |
|---|---|---|
| Matrix | Element-count matrix A | rows = elements, columns = compounds |
| Homogeneous system Ax=0 | Balance condition | atoms in = atoms out, so net change is 0 |
| Row reduction (RREF) | linalg.rref | exposes pivots and free variables |
| Rank | linalg.rank | number of independent conservation laws |
| Null space | linalg.nullspace | every solution of Ax=0 is a valid balancing |
| Basis and dimension | nullity = n - rank | dimension 1 = unique, 2+ = several balancings |
| Rank-nullity theorem | Sanity check vs scipy | rank + nullity = number of compounds |
| Subspace | Solution set | closed under addition and scaling |
