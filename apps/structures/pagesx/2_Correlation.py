import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
import shared.residue_picker as rp

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Correlation")
cfg.init()
if "corr_geo_text" not in ss:
    ss.corr_geo_text = " ".join(ss.ls_geos)

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
choice_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################


def geos_changed():
    ss.ls_geos = ss.corr_geo_text.split()


def add_measure(m):
    geos = ss.corr_geo_text.split()
    if m not in geos:
        geos.append(m)
    ss.corr_geo_text = " ".join(geos)
    ss.ls_geos = geos
    rp.clear()


# QUOTE ##############################################
quote_box.caption('''
"Proteins are essential to life, and understanding their structure can facilitate a mechanistic understanding of their function."(Jumper et al, 2021)
''')

# MEASURES ###########################################
structures = state.structures()
with choice_box:
    st.write("### (1/3) Measures")
    st.caption(f"Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice.")
    st.text_input(
        "Geometric measures",
        key="corr_geo_text",
        on_change=geos_changed,
        help="Space separated; 2, 3 or 4 atoms for a distance, angle or dihedral, e.g. N:CA:C or C-1:N:CA:C. See Help.",
    )
    with st.expander("Build a measure by clicking atoms", expanded=True):
        rp.picker(add_measure)

# results belong to one set of structures and measures
key = " ".join(structures) + "|" + " ".join(ss.ls_geos)
if ss.get("corr_key") != key:
    ss.df_geos = None
    ss.corr_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    st.write("---")
    df = dm.maker_geos(structures, ss.ls_geos)
with plot_box:
    st.write("---")
    gp.geo_plot(df)

# FOOTER #############################################
footer.divider()
footer.caption("Full references are on the [Citations](/Cite) page.")
