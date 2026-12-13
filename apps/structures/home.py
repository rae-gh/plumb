# 2026-12-13	ralcraft	Validation split into two pages
import streamlit as st
from shared import config as cfg
from shared import header as hd

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header()
cfg.init()

# STREAMLIT LAYOUT ###################################
st.write("""**PLUMB** explores the geometry of protein structures: 
bond lengths, angles, dihedrals and contacts. You can find structures based on: gene; 
resolution/method; enter your favourite structures; or upload your own.""")
top_box = st.container()
about_box = st.container()
footer = st.container()
######################################################

# INTRO ##############################################
with top_box:
    cols = st.columns([2, 4])
    with cols[0]:
        st.image(cfg.STATIC + "brca1.png", width="stretch")
        st.caption("BRCA1 (AlphaFold model AF-P38398-F1, coloured by pLDDT): gold marks the confident RING domain, BRCT repeats and a short coiled coil, purple the disordered regions between them. Made in PLUMB's Atom Map; references on the [Citations](/Cite) page.")
    with cols[1]:
        st.write("""
**Structures**
- Search by gene for experimental structures and AlphaFold models.
- Search the PDB by method and resolution.
- Upload your own PDB or mmCIF files: unpublished structures, your own predictions or designed proteins. Uploads stay in memory for your session only and are never saved or shared.

**Explore them**
- **Ramachandran:** phi against psi over the Lovell et al. contours.
- **Engh & Huber:** bond lengths and angles against the Engh & Huber ideals.
- **Correlations:** plot any measure against any other, typed (phi, psi, N:O ...), built by clicking atoms on a tripeptide, or found by a search such as the nearest O at hydrogen-bonding distance.
- **Atom Map:**  atoms in space, coloured by B-factor, pLDDT or amino acid.
- **Contact Map:** every pair of atoms within a distance: which residues sit close to which, hydrogen-bond networks, or the atoms holding a metal.

Every plot and table can be downloaded. PLUMB is free, open source and needs no login.

""")

# ABOUT ##############################################
with about_box:
    st.write("---")
    st.write("""
For scripting and large-scale work, the same calculations are available as a Python library: `pip install git+https://github.com/rae-gh/plumb`.
The source code for the library and this application is at [github.com/rae-gh/plumb](https://github.com/rae-gh/plumb).

If you use anything from PLUMB (data, plots, code or ideas), please follow the guidance on the [Citations](/Cite) page.
Please raise requests or problems as a [GitHub issue](https://github.com/rae-gh/plumb/issues).
""")

# FOOTER #############################################
footer.write("---")
footer.caption("Developed by [Rachel Alcraft](mailto:rachelalcraft@gmail.com) at Birkbeck College, University of London &copy; Rachel Alcraft (2023-2026). Supervisor Dr. Mark A. Williams.")
footer.caption("PLUMB is free and open source under the GNU General Public License v3.0 (GPL-3.0), with no login required.")
