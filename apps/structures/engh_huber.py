# 2026-12-13	ralcraft	Engh & Huber page, split out of Validation
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Engh &amp; Huber")
cfg.init()

EH_GEOS = ["N:CA", "CA:C", "C:O", "C:N+1", "C-1:N:CA", "N:CA:C", "CA:C:N+1", "O:C:N+1"]
if ss.get("eh_geo") not in EH_GEOS:
    ss.eh_geo = EH_GEOS[0]

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
choice_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################

# QUOTE ##############################################
quote_box.caption('''
"...protein structures are generally solved not to build a statistically optimized protein database,
but to discover biophysical functional mechanisms." (Engh & Huber, 2006)
''')

# MEASURE ############################################
structures = state.structures()
with choice_box:
    st.caption(f"Bond lengths and angles against the Engh & Huber (2006) ideal values. Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice.")
    st.selectbox("Measure", EH_GEOS, key="eh_geo")

# results belong to one set of structures and measure
key = " ".join(structures) + "|" + ss.eh_geo
if ss.get("eh_key") != key:
    ss.eh_df = None
    ss.eh_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_geos(structures, [ss.eh_geo], headings=False, result_key="eh_df", auto=True)
with plot_box:
    gp.val_plot(df, ss.eh_geo, headings=False, button=False)

# FOOTER #############################################
footer.divider()
footer.caption("The quote is from Engh & Huber (2006). Full references are on the [Citations](/Cite) page.")
