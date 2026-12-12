# 2026-12-12	ralcraft	FATHOM help page
import streamlit as st
from shared import header as hd

hd.header("Documentation and help")

st.caption("Full documentation, including the Python library, is at [rae-gh.github.io/plumb](https://rae-gh.github.io/plumb/).")

st.write("### Privacy")
st.write("""
FATHOM is free and open to all, with no login, registration or email address.

- **Your choices:** your chosen structures and settings are kept for your session only.
- **Public data:** structures and density are fetched from the RCSB PDB, the wwPDB validation archive and the EMDB, and may be kept on the server so they load faster next time. These are public data.
- **Searches:** a PDB search sends the method and resolution to the RCSB PDB. Nothing else is sent.
- **Tracking:** FATHOM does not use analytics or track you. The hosting service may keep standard server logs.
""")

st.write("### Which structures")
st.write("""
- **X-ray:** structures with released structure factors. FATHOM calculates the 2Fo-Fc and Fo-Fc maps from the wwPDB validation map coefficients; Slice shows the 2Fo-Fc map.
- **Cryo-EM:** structures with an associated EMDB map. The map is downloaded from the EMDB as deposited. Cryo-EM maps can be hundreds of megabytes, so the first fetch can be slow.
- Other methods, such as NMR, have no density, and FATHOM says so when you open them.
""")

st.write("### Slice")
st.write("""
Choose three residues: **linear**, **central** and **planar**. Click one atom in each, in any order; clicking another atom in the same residue replaces it.
The slice is centred on the central atom, the linear atom sets the direction across, and the planar atom sets which way the plane faces.
Each atom's coordinates are shown in a box under its name, and you can type your own x, y, z instead.
""")
