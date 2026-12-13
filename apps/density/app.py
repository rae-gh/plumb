# 2026-12-12	ralcraft	FATHOM first page: X-ray PDB search, load deposited density
# 2026-12-12	ralcraft	Sidebar lists structure links, Edit opens text box
# 2026-12-12	ralcraft	FATHOM icon on the browser tab
# 2026-12-12	ralcraft	No example codes in the empty structures box
# 2026-12-12	ralcraft	Pages like PLUMB: Home, Structure choice, Slice, Projection, Citations, Help
# 2026-12-13	ralcraft	Tooltips click-through so they never block buttons
from pathlib import Path
import streamlit as st
from streamlit import session_state as ss
from shared import state

st.set_page_config(page_title="FATHOM", page_icon=str(Path(__file__).parent / "static" / "fathom_icon.png"), layout="wide")
# tooltips let clicks through to the button underneath, so a tooltip never blocks the next button
st.markdown('<style>div[data-baseweb="tooltip"], [data-testid="stTooltipContent"] { pointer-events: none; }</style>', unsafe_allow_html=True)
state.init()

home = st.Page("home.py", title="Home", default=True)
choice = st.Page("structure_choice.py", title="Structure Choice", url_path="Structure_Choice")
analysis = [
    st.Page("slice.py", title="Slice", url_path="Slice"),
    st.Page("projection.py", title="Projection", url_path="Projection"),
]
cite = st.Page("citing.py", title="Citations", url_path="Cite")
help_pg = st.Page("help.py", title="Help", url_path="Help")
if len(ss.structures) == 0:
    analysis = []
nav = st.navigation([home, choice] + analysis + [cite, help_pg], position="hidden")


def thin_line():
    st.markdown('<hr style="margin:0.3rem 0; border:none; border-top:1px solid #d6dde6">', unsafe_allow_html=True)


with st.sidebar:
    st.page_link(home)
    st.page_link(choice)
    with st.expander(f"Structures ({len(ss.structures)})", expanded=True):
        if ss.editing:
            st.text_area("Chosen structures", key="codes_text", label_visibility="collapsed", height=250)
            st.caption("One PDB code per line: X-ray structures with structure factors, or cryo-EM structures with a map.")
            st.button("Save", on_click=state.edit_save, type="primary", width="stretch")
            st.button("Cancel", on_click=state.edit_cancel, width="stretch")
        else:
            for s in ss.structures:
                st.caption(f"[{s}]({state.structure_link(s)})")
            st.button("Edit" if len(ss.structures) > 0 else "Type codes", on_click=state.edit_start, width="stretch")
            if st.button("Search", width="stretch"):
                st.switch_page(choice)
    thin_line()
    if len(analysis) > 0:
        for p in analysis:
            st.page_link(p)
        thin_line()
    st.page_link(cite)
    st.page_link(help_pg)

nav.run()
