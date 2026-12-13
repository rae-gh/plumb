# 2026-12-12	ralcraft	FATHOM citations page
# 2026-12-12	ralcraft	Wlodawer (2017) for the Slice quote
import streamlit as st
from shared import header as hd

hd.header("How to cite and references")

st.write("### How to cite FATHOM")
st.write("FATHOM is part of the PLUMB project. Until it has its own paper, please cite:")
st.caption("Alcraft, R., & Williams, M. A. (2026). PLUMB: A library to calculate geometric parameters of protein structures and perform criteria search. (Version 0.1.0) [Computer software]. https://doi.org/10.5281/zenodo.10251232")

st.write("### References")
st.write("#### Data resources")
st.write("""
- wwPDB consortium (2019). Protein Data Bank: the single global archive for 3D macromolecular structure data. Nucleic Acids Research, 47(D1), D520-D528. https://doi.org/10.1093/nar/gky949
- Rose, Y., et al. (2021). RCSB Protein Data Bank: architectural advances towards integrated searching and efficient access to macromolecular structure data from the PDB archive. Journal of Molecular Biology, 433(11), 166704. https://doi.org/10.1016/j.jmb.2020.11.003. FATHOM uses the RCSB PDB Search and Data APIs to search the PDB by method and resolution.
- Gore, S., et al. (2017). Validation of structures in the Protein Data Bank. Structure, 25(12), 1916-1927. https://doi.org/10.1016/j.str.2017.10.009. FATHOM calculates X-ray maps from the wwPDB validation map coefficients.
- wwPDB Consortium (2024). EMDB, the Electron Microscopy Data Bank. Nucleic Acids Research, 52(D1), D456-D465. https://doi.org/10.1093/nar/gkad1019. FATHOM downloads cryo-EM maps from the EMDB.
""")

st.write("#### Quotations")
st.write("""
- Wlodawer, A. (2017). Stereochemistry and validation of macromolecular structures. In A. Wlodawer, Z. Dauter & M. Jaskolski (Eds.), Protein Crystallography: Methods and Protocols, Methods in Molecular Biology, 1607, 595-610. https://doi.org/10.1007/978-1-4939-7000-1_24
""")

st.write("#### Software")
st.write("""
- Wojdyr, M. (2022). GEMMI: A library for structural biology. Journal of Open Source Software, 7(73), 4200. https://doi.org/10.21105/joss.04200. FATHOM reads mmCIF files and maps, and calculates maps from map coefficients, with gemmi.
""")
