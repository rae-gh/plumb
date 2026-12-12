# 2026-12-12	ralcraft	Sidebar structures link to PDBe or AlphaFold DB
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import state

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
cfg.init()

home = st.Page("home.py", title="Home", default=True)
choice = st.Page("structure_choice.py", title="Structure Choice", url_path="Structure_Choice")
analysis = [
    st.Page("validation.py", title="Validation", url_path="Validation"),
    st.Page("correlations.py", title="Correlations", url_path="Correlations"),
    st.Page("atom_maps.py", title="Atom Map", url_path="Atom_Map"),
    st.Page("contact_maps.py", title="Contact Map", url_path="Contact_Map"),
]
cite = st.Page("citing.py", title="Citations", url_path="Cite")
help_pg = st.Page("help.py", title="Help", url_path="Help")

if len(ss.ls_structures) == 0:
    analysis = []
nav = st.navigation([home, choice] + analysis + [cite, help_pg], position="hidden")
go_to = ss.pop("go_to", "")
for p in analysis:
    if p.title == go_to:
        st.switch_page(p)



def thin_line():
    st.markdown('<hr style="margin:0.3rem 0; border:none; border-top:1px solid #d9d4dc">', unsafe_allow_html=True)


with st.sidebar:
    st.page_link(home)
    st.page_link(choice)
    with st.expander(f"Structures ({len(ss.ls_structures)})", expanded=True):
        if ss.editing:
            st.text_area("Chosen structures", key="structure_text", label_visibility="collapsed", height=250, placeholder="1ycs\n4rek\nAF-P04637-F1")
            st.caption("One per line. AlphaFold models without a version get the latest.")
            st.button("Save", on_click=state.edit_save, type="primary", width="stretch")
            st.button("Cancel", on_click=state.edit_cancel, width="stretch")
        else:
            for s in ss.ls_structures:
                link = state.structure_link(s)
                st.caption(f"[{s}]({link})" if link else s)
            if len(ss.ls_structures) > 0:
                st.button("Edit", on_click=state.edit_start, width="stretch")
            if st.button("Search", width="stretch"):
                st.switch_page(choice)
            if len(ss.ls_structures) == 0:
                st.button("Try BRCA1", on_click=state.load_sample, width="stretch", help="BRCA1's AlphaFold model with the experimental structures of its RING (1JM7) and BRCT (1JNX) domains, on Validation")
                st.button("Try iron", on_click=state.load_iron, width="stretch", help="The protein atoms holding the iron in three iron-sulphur proteins (5D8V, 4U9H, 5JSK), on Contact Map")
                st.button("Try cytochrome", on_click=state.load_cytc, width="stretch", help="The CA contact map of 1HRC, the example in Bittrich et al. (2019), on Contact Map")
    thin_line()
    if len(analysis) > 0:
        for p in analysis:
            st.page_link(p)
        thin_line()
    st.page_link(cite)
    st.page_link(help_pg)

nav.run()
