# 2026-12-12	ralcraft	Sidebar structures link to PDBe or AlphaFold DB
# 2026-12-12	ralcraft	Chain filter in the sidebar
# 2026-12-12	ralcraft	Chains multiselect per structure in the Structures expander, replaces text box
# 2026-12-12	ralcraft	Chains as a popup of tick boxes grouped by structure
# 2026-12-12	ralcraft	Wider chains popup
# 2026-12-12	ralcraft	No example codes in the empty structures box
# 2026-12-12	ralcraft	Examples page in the navigation, under Structure Choice
# 2026-12-12	ralcraft	Sidebar: Search, Edit and Clear; Try buttons removed (Examples page)
# 2026-12-12	ralcraft	Search, Edit and Clear stacked in one column
# 2026-12-13	ralcraft	Validation split into Ramachandran and Engh & Huber
# 2026-12-13	ralcraft	Report page added to the menu
# 2026-12-13	ralcraft	Sidebar headings Explore and Summarize
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import state
import shared.dataframe_maker as dm

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
cfg.init()

home = st.Page("home.py", title="Home", default=True)
choice = st.Page("structure_choice.py", title="Structure Choice", url_path="Structure_Choice")
examples = st.Page("examples.py", title="Examples", url_path="Examples")
analysis = [
    st.Page("ramachandran.py", title="Ramachandran", url_path="Ramachandran"),
    st.Page("engh_huber.py", title="Engh & Huber", url_path="Engh_Huber"),
    st.Page("correlations.py", title="Correlations", url_path="Correlations"),
    st.Page("atom_maps.py", title="Atom Map", url_path="Atom_Map"),
    st.Page("contact_maps.py", title="Contact Map", url_path="Contact_Map"),
    st.Page("report.py", title="Report", url_path="Report"),
]
cite = st.Page("citing.py", title="Citations", url_path="Cite")
help_pg = st.Page("help.py", title="Help", url_path="Help")

if len(ss.ls_structures) == 0:
    analysis = []
nav = st.navigation([home, choice, examples] + analysis + [cite, help_pg], position="hidden")
go_to = ss.pop("go_to", "")
for p in analysis:
    if p.title == go_to:
        st.switch_page(p)



POPUP_WIDTH = "32rem"


def chain_ticked(label):
    if ss[f"chain_cb_{label}"]:
        ss.chain_off = ss.chain_off - {label}
    else:
        ss.chain_off = ss.chain_off | {label}


def chains_all(opts, on):
    ss.chain_off = ss.chain_off - set(opts) if on else ss.chain_off | set(opts)


def chain_popup(opts):
    st.markdown(f'<style>[data-testid="stPopoverBody"] {{ min-width: {POPUP_WIDTH}; }}</style>', unsafe_allow_html=True)
    shown = [o for o in opts if o not in ss.chain_off]
    with st.popover(f"Chains ({len(shown)} of {len(opts)})", width="stretch", help="Chains shown on every page"):
        cols = st.columns(2)
        cols[0].button("All", on_click=chains_all, args=(opts, True), width="stretch")
        cols[1].button("None", on_click=chains_all, args=(opts, False), width="stretch")
        pdbs = []
        for o in opts:
            if o.split(" ")[0] not in pdbs:
                pdbs.append(o.split(" ")[0])
        for pdb in pdbs:
            mine = [o for o in opts if o.split(" ")[0] == pdb]
            st.markdown(f"**{pdb}**")
            cols = st.columns(min(len(mine), 6))
            for i, o in enumerate(mine):
                ss[f"chain_cb_{o}"] = o not in ss.chain_off
                cols[i % len(cols)].checkbox(o.split(" ", 1)[1], key=f"chain_cb_{o}", on_change=chain_ticked, args=(o,))


def thin_line():
    st.markdown('<hr style="margin:0.3rem 0; border:none; border-top:1px solid #d9d4dc">', unsafe_allow_html=True)


with st.sidebar:
    st.page_link(home)
    st.page_link(choice)
    st.page_link(examples)
    with st.expander(f"Structures ({len(ss.ls_structures)})", expanded=True):
        if ss.editing:
            st.text_area("Chosen structures", key="structure_text", label_visibility="collapsed", height=250)
            st.caption("One per line. AlphaFold models without a version get the latest.")
            st.button("Save", on_click=state.edit_save, type="primary", width="stretch")
            st.button("Cancel", on_click=state.edit_cancel, width="stretch")
        else:
            for s in ss.ls_structures:
                link = state.structure_link(s)
                st.caption(f"[{s}]({link})" if link else s)
            if len(ss.ls_structures) > 0:
                with st.spinner("Reading chains..."):
                    opts = dm.chain_options(ss.ls_structures)
                chain_popup(opts)
            if st.button("Search", width="stretch", help="Find structures on Structure Choice"):
                st.switch_page(choice)
            st.button("Edit", on_click=state.edit_start, width="stretch", help="Type or change the structure codes")
            st.button("Clear", on_click=state.clear_structures, width="stretch", disabled=len(ss.ls_structures) == 0, help="Remove all structures")
    thin_line()
    if len(analysis) > 0:
        st.caption("Explore")
        for p in analysis:
            if p.title == "Report":
                st.caption("Summarize")
            st.page_link(p)
        thin_line()
    st.page_link(cite)
    st.page_link(help_pg)

nav.run()
