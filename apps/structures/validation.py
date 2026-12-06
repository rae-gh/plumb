import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Validation against Engh &amp; Huber or Ramachandran")
cfg.init()

RAMACHANDRAN = ["C-1:N:CA:C", "N:CA:C:N+1"]
VAL_GEOS = ["Ramachandran", "N:CA", "CA:C", "C:O", "C:N+1", "C-1:N:CA", "N:CA:C", "CA:C:N+1", "O:C:N+1"]
if "val_geo" not in ss:
    ss.val_geo = ss.get("val_choice", "Ramachandran")

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
choice_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################

def geo_changed():
    ss.val_choice = ss.val_geo


# QUOTE ##############################################
quote_box.caption('''
"...protein structures are generally solved not to build a statistically optimized protein database,
but to discover biophysical functional mechanisms." (Engh & Huber, 2006)
''')

# MEASURE ############################################
structures = state.structures()
with choice_box:
    st.caption(f"Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice.")
    st.selectbox(
        "Validation measure",
        VAL_GEOS,
        key="val_geo",
        on_change=geo_changed,
        help="Ramachandran plots phi against psi over the Lovell et al. (2003) contours; the others are histograms against the Engh & Huber (2006) ideal values.",
    )
geos = RAMACHANDRAN if ss.val_geo == "Ramachandran" else [ss.val_geo]

# results belong to one set of structures and measure
key = " ".join(structures) + "|" + " ".join(geos)
if ss.get("val_key") != key:
    ss.val_df = None
    ss.val_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_geos(structures, geos, headings=False, result_key="val_df", auto=True)
with plot_box:
    if geos == RAMACHANDRAN:
        gp.geo_plot_ramachandran(df, headings=False, button=False)
    else:
        gp.val_plot(df, geos[0], headings=False, button=False)

# FOOTER #############################################
footer.divider()
footer.caption("Ramachandran plots are underlaid with contours from Lovell et al. (2003). Full references are on the [Citations](/Cite) page.")
