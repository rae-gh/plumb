# 2026-12-13	ralcraft	Ramachandran page, split out of Validation
# 2026-12-13	ralcraft	Ramachandran 1963 quote and footer citation
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Ramachandran")
cfg.init()

RAMACHANDRAN = ["C-1:N:CA:C", "N:CA:C:N+1"]

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
choice_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################

# QUOTE ##############################################
quote_box.caption('"It is quite clear that all values of phi and psi may not be allowed owing to the possible short contacts between the atoms in the adjacent residues." (Ramachandran et al., 1963)')

structures = state.structures()
choice_box.caption(f"Phi against psi, over the Lovell et al. (2003) contours. Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice.")

# results belong to one set of structures
key = " ".join(structures)
if ss.get("rama_key") != key:
    ss.rama_df = None
    ss.rama_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_geos(structures, RAMACHANDRAN, headings=False, result_key="rama_df", auto=True)
with plot_box:
    gp.geo_plot_ramachandran(df, headings=False, button=False)

# FOOTER #############################################
footer.divider()
footer.caption("The quote is from Ramachandran et al. (1963). The plots are underlaid with contours from Lovell et al. (2003). Full references are on the [Citations](/Cite) page.")
