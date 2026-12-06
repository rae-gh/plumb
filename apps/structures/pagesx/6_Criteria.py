import streamlit as st
from shared import config as cfg
from shared import header as hd
import shared.simple_plotsheet as shared_plot
import shared.structure_explorer as se
import shared.dataframe_maker as dm
import shared.geo_plotter as gp

DATADIR = cfg.DATADIR

st.set_page_config(
        page_title="PLUMB",
        page_icon=cfg.STATIC + "plumcrop.png",
        layout="wide",
)
hd.header("Criteria")

st.caption('''
           "something about disulfide bonds"''')

st.write("""Edit the structures and the geometric definitions to find geometric information for your chosen structures. 
         The criteria search is explained on the help pages.""")

geos = "N:CA:C:N+1 C-1:N:CA:C N:O N:N+1 N:CA:C"

if True:
        ls_structures, ls_crits = se.explorer(use_geos="criteria")
        st.write("---")
        df = dm.maker_geos(ls_structures, ls_crits)
        st.write("---")
        gp.geo_plot(df)
                
st.divider()
st.caption("""---""")
