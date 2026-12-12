# 2026-12-12	ralcraft	gemmi and PyDSSP added to software references
# 2026-12-12	ralcraft	Biopython removed from references, no longer used
import streamlit as st
from shared import config as cfg
from shared import header as hd

st.set_page_config(
        page_title="PLUMB",
        page_icon=cfg.STATIC + "plumcrop.png",
        layout="wide",
)
hd.header("How to cite and references")

st.write("### How to cite PLUMB")
st.write("Until the paper is published, please cite:")
st.caption("Alcraft, R., & Williams, M. A. (2026). PLUMB: A library to calculate geometric parameters of protein structures and perform criteria search. (Version 0.1.0) [Computer software]. https://doi.org/10.5281/zenodo.10251232")

st.write("### References")
st.write("#### Data resources")
st.write("""
- wwPDB consortium (2019). Protein Data Bank: the single global archive for 3D macromolecular structure data. Nucleic Acids Research, 47(D1), D520-D528. https://doi.org/10.1093/nar/gky949
- Rose, Y., et al. (2021). RCSB Protein Data Bank: architectural advances towards integrated searching and efficient access to macromolecular structure data from the PDB archive. Journal of Molecular Biology, 433(11), 166704. https://doi.org/10.1016/j.jmb.2020.11.003. PLUMB uses the RCSB PDB Search and Data APIs to search the PDB by method and resolution.
- Westbrook, J. D., et al. (2015). The chemical component dictionary: complete descriptions of constituent molecules in experimentally determined 3D macromolecules in the Protein Data Bank. Bioinformatics, 31(8), 1274-1278. https://doi.org/10.1093/bioinformatics/btu789. PLUMB uses its atom names.
- Kunnakkattu, I. R., et al. (2023). PDBe CCDUtils: an RDKit-based toolkit for handling and analysing small molecules in the Protein Data Bank. Journal of Cheminformatics, 15, 117. https://doi.org/10.1186/s13321-023-00786-w. PLUMB's amino acid drawings are taken from the PDBe 2D depictions.
- Varadi, M., et al. (2022). AlphaFold Protein Structure Database: massively expanding the structural coverage of protein-sequence space with high-accuracy models. Nucleic Acids Research, 50(D1), D439-D444. https://doi.org/10.1093/nar/gkab1061
- Varadi, M., et al. (2024). AlphaFold Protein Structure Database in 2024: providing structure coverage for over 214 million protein sequences. Nucleic Acids Research, 52(D1), D368-D375. https://doi.org/10.1093/nar/gkad1011. PLUMB uses the AlphaFold DB API (https://alphafold.ebi.ac.uk/api-docs) to find the latest version of each model.
- The UniProt Consortium (2023). UniProt: the Universal Protein Knowledgebase in 2023. Nucleic Acids Research, 51(D1), D523-D531. https://doi.org/10.1093/nar/gkac1052
- Garcia, L., et al. (2019). FAIR adoption, assessment and challenges at UniProt. Scientific Data, 6(1), 175. https://doi.org/10.1038/s41597-019-0180-9
- Wilkinson, M. D., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. Scientific Data, 3(1), 160018. https://doi.org/10.1038/sdata.2016.18
""")

st.write("#### Software")
st.write("""
- Wojdyr, M. (2022). GEMMI: A library for structural biology. Journal of Open Source Software, 7(73), 4200. https://doi.org/10.21105/joss.04200. PLUMB reads mmCIF and PDB files with gemmi.
- Minami, S. (2022). PyDSSP: a simplified implementation of DSSP (Version 0.9.2) [Computer software, MIT licence]. https://github.com/ShintaroMinami/PyDSSP. PLUMB includes its NumPy code to assign secondary structure (helix, strand, other), following Kabsch, W., & Sander, C. (1983). Dictionary of protein secondary structure: pattern recognition of hydrogen-bonded and geometrical features. Biopolymers, 22(12), 2577-2637. https://doi.org/10.1002/bip.360221211
""")

st.write("#### Methods and quotations")
st.write("""
- Engh, R. A., & Huber, R. (2006). Structure quality and target parameters. In International Tables for Crystallography, Volume F, chapter 18.3.
- Lovell, S. C., Davis, I. W., Arendall, W. B., de Bakker, P. I. W., Word, J. M., Prisant, M. G., Richardson, J. S., & Richardson, D. C. (2003). Structure validation by Cα geometry: ϕ,ψ and Cβ deviation. Proteins: Structure, Function, and Bioinformatics, 50(3), 437-450. https://doi.org/10.1002/prot.10286
- Crick, F. H. C., & Kendrew, J. C. (1957). X-ray analysis and protein structure. Advances in Protein Chemistry, 12, 133-214.
- Jumper, J., et al. (2021). Highly accurate protein structure prediction with AlphaFold. Nature, 596(7873), 583-589. https://doi.org/10.1038/s41586-021-03819-2
- Bittrich, S., Schroeder, M., & Labudde, D. (2019). StructureDistiller: Structural relevance scoring identifies the most informative entries of a contact map. Scientific Reports, 9, 18517. https://doi.org/10.1038/s41598-019-55047-4
""")

st.write("#### The BRCA1 example on the Home page")
st.write("""
- Brzovic, P. S., Rajagopal, P., Hoyt, D. W., King, M.-C., & Klevit, R. E. (2001). Structure of a BRCA1-BARD1 heterodimeric RING-RING complex. Nature Structural Biology, 8, 833-837. https://doi.org/10.1038/nsb1001-833. The RING domain, PDB 1JM7.
- Williams, R. S., Green, R., & Glover, J. N. M. (2001). Crystal structure of the BRCT repeat region from the breast cancer-associated protein BRCA1. Nature Structural Biology, 8, 838-842. https://doi.org/10.1038/nsb1001-838. The BRCT repeats, PDB 1JNX.
- Mark, W.-Y., et al. (2005). Characterization of segments from the central region of BRCA1: an intrinsically disordered scaffold for multiple protein-protein interactions? Journal of Molecular Biology, 345, 275-287. https://doi.org/10.1016/j.jmb.2004.10.045. The disordered central region.
""")
