"""Streamlit UI.  Run from project root:  streamlit run app/app.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st

from db.database import connect, save_result, history, status_counts
from db.sample_data import SAMPLE_REACTIONS
from math_engine.balancer import balance, verify
from math_engine.linalg import rref

st.set_page_config(page_title="Chemical Equation Balancer", layout="wide")
st.title("Chemical Equation Balancer (Linear Algebra)")
st.caption("Balancing = finding the null space of the element-count matrix A  (Ax = 0).")
con = connect()

eq = st.text_input("Equation", "Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O")
c1, c2 = st.columns(2)
if c1.button("Balance", type="primary"):
    try:
        res = balance(eq)
        save_result(con, res)
        names = res.reactants + res.products
        st.subheader("1. Element-count matrix A (reactants +, products -)")
        st.dataframe(pd.DataFrame(res.matrix, index=res.elements, columns=names))
        R, piv = rref(res.matrix)
        st.subheader("2. Reduced row echelon form")
        st.dataframe(pd.DataFrame([[str(x) for x in row] for row in R],
                                  index=res.elements, columns=names))
        st.write(f"Pivot columns: {piv}  |  rank(A) = {res.rank}  |  "
                 f"nullity = {len(names)} - {res.rank} = {res.nullity}")
        st.subheader("3. Result")
        if res.status == "balanced":
            st.success(res.balanced_equation)
        elif res.status == "multiple":
            st.warning(res.message)
            st.write(res.balanced_equation)
        else:
            st.error(res.message)
        if res.basis:
            st.write("Null-space basis (smallest integers):")
            st.dataframe(pd.DataFrame(res.basis, columns=names))
            st.write("Check A·x = 0 for every basis vector:", "✅" if verify(res) else "❌")
        st.info(res.message)
    except ValueError as e:
        st.error(str(e))
if c2.button("Load 16 sample reactions into history"):
    for e in SAMPLE_REACTIONS:
        save_result(con, balance(e))
    st.success("Loaded.")

st.subheader("History (from SQLite)")
rows = history(con)
st.dataframe(pd.DataFrame(rows, columns=["id", "equation", "status", "balanced", "time"]))
st.write("Status summary:", dict(status_counts(con)))
