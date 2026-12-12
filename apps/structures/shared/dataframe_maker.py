# 2026-12-12	ralcraft	New stru loader and geometry; mmCIF by default
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	Show measure errors (e.g. two multi-match) instead of a traceback
# 2026-12-12	ralcraft	Results filtered by the sidebar chain filter
# 2026-12-12	ralcraft	Chains chosen per structure (pdb chain), read when a structure is added
# 2026-12-12	ralcraft	maker_atoms can leave the table for the page to show
import streamlit as st
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg
from shared import config as cfg

DATADIR = cfg.DATADIR


def chain_label(pdb_code, chain):
    return f"{pdb_code} {chain}"


def chain_filtered(df):
    off = st.session_state.get("chain_off", set())
    if df is None or len(off) == 0 or "chain" not in df.columns:
        return df
    df = df[[chain_label(p, c) not in off for p, c in zip(df["pdb_code"], df["chain"])]]
    if len(df.index) == 0:
        st.caption("No results in the chosen chains: change the chains in the Structures list.")
    return df

#--------------------------------------------------------------------
def load_one(pdb, upload=None):
    if upload is not None:
        code = pdb.replace("upload:", "").rsplit(".", 1)[0]
        return load_structure(code, fmt="cif" if upload["cif"] else "pdb", text=upload["text"])
    if "AF-" in pdb:
        source = "alphafold"
    else:
        source = "ebi"
        pdb = pdb.lower()
    fmt = "cif"
    if "." in pdb:
        pdb, ext = pdb.split(".")
        fmt = "pdb" if ext in ["pdb", "ent"] else "cif"
    return load_structure(pdb, source=source, fmt=fmt, directory=DATADIR)


def load_pdbs(ls_structures):
    pobjs = []
    for pdb in ls_structures:
        try:
            if pdb.startswith("upload:"):
                if pdb not in st.session_state.uploads:
                    st.error(f"{pdb} is no longer in this session; please upload it again")
                    continue
                pobjs.append(load_one(pdb, st.session_state.uploads[pdb]))
                continue
            pobjs.append(load_one(pdb))
        except Exception as e:
            st.error(str(e))
    return pobjs


@st.cache_data(show_spinner=False)
def structure_chains(pdb, upload=None):
    try:
        pobj = load_one(pdb, upload)
    except Exception:
        return []
    return [chain_label(pobj.pdb_code, c) for c in pobj.chains]


def chain_options(ls_structures):
    opts = []
    for pdb in ls_structures:
        upload = st.session_state.uploads.get(pdb) if pdb.startswith("upload:") else None
        if pdb.startswith("upload:") and upload is None:
            continue
        opts += structure_chains(pdb, upload)
    return opts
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
                try:
                    df_geos = gm.calculateGeometry(ls_geos)
                except ValueError as e:
                    df_geos = None
                    st.error(f"Can't calculate these measures: {e}")
    st.session_state[result_key] = df_geos
    df_geos = chain_filtered(df_geos)
    if df_geos is not None and len(df_geos.index) > 0:
        with st.expander("Expand geometric dataframe"):
            st.dataframe(df_geos)
    return df_geos
#--------------------------------------------------------------------
def maker_atoms(ls_structures, result_key, headings=True, label="Calculate dataframe", show=True):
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
            df_atoms = df_atoms.rename(columns={"pdbCode":"pdb_code"})
    st.session_state[result_key] = df_atoms
    df_atoms = chain_filtered(df_atoms)
    if show and df_atoms is not None and len(df_atoms.index) > 0:
        with st.expander("Expand (x,y,z) dataframe"):
            st.dataframe(df_atoms)
    return df_atoms

#--------------------------------------------------------------------



#--------------------------------------------------------------------




#--------------------------------------------------------------------