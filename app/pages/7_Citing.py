import streamlit as st
from shared import header as hd

st.set_page_config(
        page_title="prometry",
        page_icon="app/static/plot.png",
        layout="wide",
)
hd.header()

st.header("Prometry - Citing this work")

st.write("While waiting for paper submission please cite:")
st.caption("Alcraft, R., & Williams, M. A. (2023). PROMETRY: A library to calculate geometric parameters of protein structures and perform criteria search. (Version 0.1.0) [Computer software]. https://doi.org/10.5281/zenodo.10251232")
