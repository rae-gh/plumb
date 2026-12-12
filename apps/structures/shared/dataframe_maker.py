# 2026-12-12	ralcraft	New stru loader and geometry; mmCIF by default
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
import streamlit as st
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg
from shared import config as cfg

DATADIR = cfg.DATADIR

#--------------------------------------------------------------------
def load_pdbs(ls_structures):
    pobjs = []
    for pdb in ls_structures:
        try:
            if pdb.startswith("upload:"):
                if pdb not in st.session_state.uploads:
                    st.error(f"{pdb} is no longer in this session; please upload it again")
                    continue
                up = st.session_state.uploads[pdb]
                code = pdb.replace("upload:", "").rsplit(".", 1)[0]
                pobjs.append(load_structure(code, fmt="cif" if up["cif"] else "pdb", text=up["text"]))
                continue
            if "AF-" in pdb:
                source = "alphafold"
            else:
                source = "ebi"
                pdb = pdb.lower()
            fmt = "cif"
            if "." in pdb:
                pdb, ext = pdb.split(".")
                fmt = "pdb" if ext in ["pdb", "ent"] else "cif"
            pobjs.append(load_structure(pdb, source=source, fmt=fmt, directory=DATADIR))
        except Exception as e:
            st.error(str(e))
    return pobjs
#--------------------------------------------------------------------
def maker_geos(ls_structures, ls_geos, result_key, headings=True, label="Calculate dataframe", auto=False):
    cfg.init()
    df_geos = st.session_state.get(result_key)
    if len(ls_structures) == 0 or len(ls_structures[0]) == 0:
        st.write("No structures entered")
    elif len(ls_geos) == 0:
        st.write("No measures or searches chosen")
    else:
        if headings:
            st.write("### (2/3) Calculation")
        if (auto and df_geos is None) or (not auto and st.button(label, type="primary")):
            with st.spinner("Calculating..."):
                pobjs = load_pdbs(ls_structures)
                gm = gg.GeometryMaker(pobjs)
                df_geos = gm.calculateGeometry(ls_geos)
        if df_geos is not None and len(df_geos.index) > 0:
            with st.expander("Expand geometric dataframe"):
                st.dataframe(df_geos)
    st.session_state[result_key] = df_geos
    return df_geos
#--------------------------------------------------------------------
def maker_atoms(ls_structures, result_key, headings=True, label="Calculate dataframe"):
    cfg.init()
    df_atoms = st.session_state.get(result_key)
    if len(ls_structures) == 0 or len(ls_structures[0]) == 0:
        st.write("No structures entered")
    else:        
        if headings:
            st.write("### (2/3) Calculation")        
        if st.button(label, type="primary"):                    
            pobjs = load_pdbs(ls_structures)                        
            gm = gg.GeometryMaker(pobjs)
            df_atoms = gm.calculateData()
                                                                                             
        if df_atoms is not None and len(df_atoms.index) > 0:                            
            with st.expander("Expand (x,y,z) dataframe"):
                st.dataframe(df_atoms)
            df_atoms = df_atoms.rename(columns={"pdbCode":"pdb_code"})
    st.session_state[result_key] = df_atoms
    return df_atoms

#--------------------------------------------------------------------



#--------------------------------------------------------------------




#--------------------------------------------------------------------