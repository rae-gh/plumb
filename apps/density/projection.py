# 2026-12-12	ralcraft	Projection page placeholder, same chosen structures
import streamlit as st
from streamlit import session_state as ss
from shared import header as hd

hd.header("Projection")
st.selectbox("Structure", ss.structures)
st.caption("Coming soon: a projection of the density map.")
