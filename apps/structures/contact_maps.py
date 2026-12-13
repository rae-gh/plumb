# 2026-12-12	ralcraft	Examples link points to the Examples page
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
import shared.search_builder as sb

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Contact Map")
cfg.init()


# STREAMLIT LAYOUT ###################################
quote_box = st.container()
tab_search, tab_visualise = st.tabs(["1. Search", "2. Visualise"])
choice_box = tab_search.container()
calc_box = tab_visualise.container()
plot_box = tab_visualise.container()
footer = st.container()
######################################################


# QUOTE ##############################################
quote_box.caption('''
"Contact maps do not only contain the information needed for protein structure prediction,
but they also are potential tools to describe the fundamentals of protein folding." (Bittrich et al, 2019)
''')

# MEASURE ############################################
structures = state.structures()
with choice_box:
    st.caption(f"Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice. "
               "Every pair of atoms within the distance range: residue contacts, hydrogen-bond networks or the atoms holding a metal. "
               "[Examples](/Examples): **Try Cytochrome c** loads 1HRC with the settings of Bittrich et al. (2019), "
               "CA contacts 3 to 8.5 Å and at least 10 residues apart; **Try Iron** loads three iron-sulphur proteins with the Iron sites search.")
    m = sb.query_choice("contacts", ss.ls_contacts[0] if len(ss.ls_contacts) > 0 else "")
    ss.ls_contacts = [m] if m != "" else []

# results belong to one set of structures and measure
key = " ".join(structures) + "|" + " ".join(ss.ls_contacts)
if ss.get("ct_key") != key:
    ss.ct_df = None
    ss.ct_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_geos(structures, ss.ls_contacts, headings=False, result_key="ct_df", label="Calculate", auto=ss.pop("ct_auto", False))
with plot_box:
    if df is not None and len(df.index) > 0:
        st.radio("View", ["Map", "Plot"], key="ct_view", horizontal=True, help="Map: residue against contact residue. Plot: the contact distance against anything else.")
        if ss.ct_view == "Map":
            gp.contact_plot(df, headings=False, button=False)
        else:
            gp.geo_plot(df, headings=False, button=False)

# FOOTER #############################################
footer.divider()
footer.caption("Bittrich, Schroeder & Labudde (2019). Full references are on the [Citations](/Cite) page.")
