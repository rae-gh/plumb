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
# 2026-12-13	ralcraft	Locations popup beside Chains, one tick box per altloc letter
# 2026-12-13	ralcraft	My Settings page in the navigation, under Examples
# 2026-12-13	ralcraft	Structures expander straight under Structure Choice
# 2026-12-13	ralcraft	Highlight popup under Chains and Locations
# 2026-12-13	ralcraft	Tooltips click-through so they never block buttons
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import state
import shared.dataframe_maker as dm
from plumb.report import highlight as hl

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
# tooltips let clicks through to the button underneath, so a tooltip never blocks the next button
st.markdown('<style>div[data-baseweb="tooltip"], [data-testid="stTooltipContent"] { pointer-events: none; }</style>', unsafe_allow_html=True)
cfg.init()

home = st.Page("home.py", title="Home", default=True)
choice = st.Page("structure_choice.py", title="Structure Choice", url_path="Structure_Choice")
examples = st.Page("examples.py", title="Examples", url_path="Examples")
settings_pg = st.Page("my_settings.py", title="My Settings", url_path="My_Settings")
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
nav = st.navigation([home, choice, examples, settings_pg] + analysis + [cite, help_pg], position="hidden")
go_to = ss.pop("go_to", "")
for p in analysis:
    if p.title == go_to:
        st.switch_page(p)



POPUP_WIDTH = "32rem"


def ticked(off_key, label):
    if ss[f"{off_key}_cb_{label}"]:
        ss[off_key] = ss[off_key] - {label}
    else:
        ss[off_key] = ss[off_key] | {label}


def tick_all(off_key, opts, on):
    ss[off_key] = ss[off_key] - set(opts) if on else ss[off_key] | set(opts)


def tick_popup(title, opts, off_key, help):
    # tick boxes grouped by structure; labels are "pdb chain" or "pdb letter"
    st.markdown(f'<style>[data-testid="stPopoverBody"] {{ min-width: {POPUP_WIDTH}; }}</style>', unsafe_allow_html=True)
    shown = [o for o in opts if o not in ss[off_key]]
    with st.popover(f"{title} ({len(shown)} of {len(opts)})", width="stretch", help=help):
        cols = st.columns(2)
        cols[0].button("All", key=f"{off_key}_all", on_click=tick_all, args=(off_key, opts, True), width="stretch")
        cols[1].button("None", key=f"{off_key}_none", on_click=tick_all, args=(off_key, opts, False), width="stretch")
        pdbs = []
        for o in opts:
            if o.split(" ")[0] not in pdbs:
                pdbs.append(o.split(" ")[0])
        for pdb in pdbs:
            mine = [o for o in opts if o.split(" ")[0] == pdb]
            st.markdown(f"**{pdb}**")
            cols = st.columns(min(len(mine), 6))
            for i, o in enumerate(mine):
                ss[f"{off_key}_cb_{o}"] = o not in ss[off_key]
                cols[i % len(cols)].checkbox(o.split(" ", 1)[1], key=f"{off_key}_cb_{o}", on_change=ticked, args=(off_key, o))


def highlight_set():
    ss.highlight = ss.hl_box
    ss.hl_on = ss.hl_toggle


def highlight_popup():
    st.markdown(f'<style>[data-testid="stPopoverBody"] {{ min-width: {POPUP_WIDTH}; }}</style>', unsafe_allow_html=True)
    text = state.active_highlight()
    with st.popover(f"Highlight ({text})" if text else "Highlight (off)", width="stretch",
                    help="Residues drawn in colour on every plot; the rest are grey and see-through behind them"):
        ss.hl_box = ss.highlight
        ss.hl_toggle = ss.hl_on
        st.toggle("Highlight", key="hl_toggle", on_change=highlight_set)
        st.text_input("Residues", key="hl_box", on_change=highlight_set, placeholder="e.g. 22, 30-35, A 12, CYS")
        st.caption(hl.HOW)
    try:
        hl.parse(ss.highlight)
    except ValueError as e:
        st.error(str(e))


def thin_line():
    st.markdown('<hr style="margin:0.3rem 0; border:none; border-top:1px solid #d9d4dc">', unsafe_allow_html=True)


with st.sidebar:
    st.page_link(home)
    st.page_link(choice)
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
                    chains, letters = dm.structure_choices(ss.ls_structures)
                tick_popup("Chains", chains, "chain_off", "Chains shown on every page")
                if len(letters) > 0:
                    tick_popup("Locations", letters, "loc_off", "Alternate locations shown on every page. A measure is kept if any location it covers is ticked; residues without alternates are always kept.")
                highlight_popup()
            if st.button("Search", width="stretch", help="Find structures on Structure Choice"):
                st.switch_page(choice)
            st.button("Edit", on_click=state.edit_start, width="stretch", help="Type or change the structure codes")
            st.button("Clear", on_click=state.clear_structures, width="stretch", disabled=len(ss.ls_structures) == 0, help="Remove all structures")
    st.page_link(examples)
    st.page_link(settings_pg)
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
