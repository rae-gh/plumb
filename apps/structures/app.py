import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import state

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
cfg.init()

home = st.Page("Home.py", title="Home", default=True)
choice = st.Page("structure_choice.py", title="Structure Choice", url_path="Structure_Choice")
analysis = [
    st.Page("pagesx/1_Structure_Search.py", title="Structure Search", url_path="Structure_Search"),
    st.Page("pagesx/2_Correlation.py", title="Correlation", url_path="Correlation"),
    st.Page("pagesx/3_Contact Map.py", title="Contact Map", url_path="Contact_Map"),
    st.Page("pagesx/4_3d Space.py", title="3d Space", url_path="3d_Space"),
    st.Page("pagesx/5_Validation.py", title="Validation", url_path="Validation"),
    st.Page("pagesx/6_Criteria.py", title="Criteria", url_path="Criteria"),
]
cite = st.Page("pagesx/7_Citing.py", title="Citations", url_path="Cite")
help_pg = st.Page("pagesx/8_Help.py", title="Help", url_path="Help")

if len(ss.ls_structures) == 0:
    analysis = []
nav = st.navigation([home, choice] + analysis + [cite, help_pg], position="hidden")



def thin_line():
    st.markdown('<hr style="margin:0.3rem 0; border:none; border-top:1px solid #d9d4dc">', unsafe_allow_html=True)


with st.sidebar:
    st.page_link(home)
    st.page_link(choice)
    with st.expander(f"Structures ({len(ss.ls_structures)})", expanded=True):
        if ss.editing:
            st.text_area("Chosen structures", key="structure_text", label_visibility="collapsed", height=250, placeholder="1ycs\n4rek\nAF-P04637-F1")
            st.caption("One per line. AlphaFold models without a version get the latest.")
            st.button("Save", on_click=state.edit_save, type="primary", use_container_width=True)
            st.button("Cancel", on_click=state.edit_cancel, use_container_width=True)
        else:
            for s in ss.ls_structures:
                st.caption(s)
            st.button("Edit", on_click=state.edit_start, use_container_width=True)
            if st.button("Search", use_container_width=True):
                st.switch_page(choice)
    thin_line()
    if len(analysis) > 0:
        for p in analysis:
            st.page_link(p)
        thin_line()
    st.page_link(cite)
    st.page_link(help_pg)

nav.run()
