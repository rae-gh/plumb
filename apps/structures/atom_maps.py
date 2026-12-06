import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Atom Map")
cfg.init()

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
intro_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################

# QUOTE ##############################################
quote_box.caption('''
"Here we shall use the term 'protein structure' in an entirely different sense... Whereas Anfinsen and Redfield have concerned themselves
with the amino acid sequence and topological interconnections of the polypeptide chains, we shall consider mainly the geometrical
aspects - the arrangement of the atoms in space." (Crick & Kendrew, 1957)
''')

# INTRO ##############################################
structures = state.structures()
with intro_box:
    st.write("Every atom of a structure at its position in space, coloured by any of its properties.")
    st.caption(
        "For AlphaFold models the B-factor column holds pLDDT: a confident core, often where experimental structures exist, "
        f"with less certain regions at the edges. Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice."
    )

# results belong to one set of structures
key = " ".join(structures)
if ss.get("atom_key") != key:
    ss.atom_df = None
    ss.atom_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_atoms(structures, headings=False, result_key="atom_df", label="Calculate")
with plot_box:
    gp.space_plot(df, headings=False, button=False)

# FOOTER #############################################
footer.divider()
footer.caption("Full references are on the [Citations](/Cite) page.")
