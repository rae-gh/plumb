# 2026-12-12	ralcraft	FATHOM home page
import streamlit as st
from shared import header as hd

hd.header()

st.write("""**FATHOM** looks at the experimental density behind protein models: 
the 2Fo-Fc maps of X-ray structures and the deposited maps of cryo-EM structures.""")
st.write("""
**Structures**
- Search the PDB for X-ray structures with released structure factors, and cryo-EM structures with released maps, by resolution.
- Or type your own PDB codes in the sidebar.

**Explore them**
- **Slice:** a 2D slice through the density, on a plane set by three atoms you click, or by coordinates you type.
- **Projection:** coming soon.

Density is fetched the first time you open a structure: X-ray maps are calculated from the wwPDB validation map coefficients, and cryo-EM maps come from the EMDB.
""")

st.write("---")
st.write("""
FATHOM is part of the PLUMB project, and uses the same Python library: `pip install git+https://github.com/rae-gh/plumb`.
The source code is at [github.com/rae-gh/plumb](https://github.com/rae-gh/plumb).

If you use anything from FATHOM, please follow the guidance on the [Citations](/Cite) page.
Please raise requests or problems as a [GitHub issue](https://github.com/rae-gh/plumb/issues).
""")
st.write("---")
st.caption("Developed by [Rachel Alcraft](mailto:rachelalcraft@gmail.com) at Birkbeck College, University of London &copy; Rachel Alcraft (2023-2026). Supervisor Dr. Mark A. Williams.")
st.caption("FATHOM is free and open source under the GNU General Public License v3.0 (GPL-3.0), with no login required.")
