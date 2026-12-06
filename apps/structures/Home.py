import streamlit as st
from PIL import Image
from shared import config as cfg
from shared import header as hd

st.set_page_config(
        page_title="PLUMB",
        page_icon=cfg.STATIC + "plumcrop.png",
        layout="wide",
    )
hd.header()


cfg.init()

if 'pdbs' not in st.session_state:
    st.session_state['pdbs'] = ""
if 'geos' not in st.session_state:
    st.session_state['geos'] = ""



if 'code_df' not in st.session_state:
    st.session_state['code_df'] = ""
    st.session_state['code_df2'] = ""
if 'data' not in st.session_state:
    st.session_state['data'] = None


cols = st.columns([1,3])
with cols[0]:
    image = Image.open(cfg.STATIC + "brca2.png")
    st.image(image, caption='AlphaFold 3d structure plotted against pLDDT')
with cols[1]:
    st.write("""                               
         
         
         **PLUMB** is a python library to calculate the geometric parameters of protein structures.                    
         
         This website gives a brief demonstration of some of the ways that PLUMB can be used.
         As a publicly hosted web application this does not include time and memory-intense uses such as
          generating and using the data in machine learning applications, although the dataframes and contact maps would be very suitable for such applications.

         Rather, this application guides you through the assorted variety of uses. It is intended to spark links and inspiration for your own ideas.
                  
         You can also make use of this website directly to create all your data - all the plots and dataframes are downloadable.
    """)
    
st.write("""                      
         
         **PLUMB** has a defined geometric-search language described in the [help pages](/Help). 
         It can find distances, angles or dihedrals by describing 2,3 or 4 atoms respectively using the standard atom names for proteins.
         The 20 standard amino acids and their atoms can be [viewed here](https://www.imgt.org/IMGTeducation/Aide-memoire/_UK/aminoacids/formuleAA/).

         Additionally criteria can be described to expand or decrease the search space such as distance criteria and amino acid restrictions. 
         This means the library can create dataframes for uses as diverse as contact maps, nearest neighbours, possible hydrogen bonds or a simple correlation such as the Ramachandran plot.
                  
         The source code for the library and this application is made freely available at:  
         - [source code](https://github.com/rae-gh/plumb)

         If you make use of anything from this application (dataframe data, plots, python code, scientific ideas...)
         please follow the guidance on the [Cite](/Cite) page.                     
                 
         Please raise any requests or problems as a [github issue](https://github.com/rae-gh/plumb/issues)
                     
         ---  
                 
        """)

#st.caption(" This site is distributed by continuous deployment from the main branch of the [github repo](https://github.com/RachelAlcraft/prometry)")
st.caption("This application has been developed by [Rachel Alcraft](mailto:rachelalcraft@gmail.com) as part of a PhD at Birkbeck, University of London &copy; Rachel Alcraft (2023-2026). Supervisor Dr. Mark A. Williams.")
st.caption("PLUMB is free and open source under the GNU General Public License v3.0 (GPL-3.0), with no login required.")
