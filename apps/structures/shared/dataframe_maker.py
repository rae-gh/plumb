# 2026-12-12	ralcraft	New stru loader and geometry; mmCIF by default
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	Show measure errors (e.g. two multi-match) instead of a traceback
# 2026-12-12	ralcraft	Results filtered by the sidebar chain filter
# 2026-12-12	ralcraft	Chains chosen per structure (pdb chain), read when a structure is added
# 2026-12-12	ralcraft	maker_atoms can leave the table for the page to show
# 2026-12-12	ralcraft	maker_atoms can calculate straight away (examples)
# 2026-12-13	ralcraft	Clear message when no structures could be loaded
# 2026-12-13	ralcraft	1ejg:B loads the B alternate locations as its own structure
# 2026-12-13	ralcraft	1ejg:B removed; Locations filter on covers beside Chains
import streamlit as st
from urllib.error import URLError
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg
from shared import config as cfg

DATADIR = cfg.DATADIR


def chain_label(pdb_code, chain):
    return f"{pdb_code} {chain}"


def view_key():
    ss = st.session_state
    return tuple(sorted(ss.get("chain_off", set()))) + ("|",) + tuple(sorted(ss.get("loc_off", set())))


def kept_location(pdb_code, covers, off):
    # a row stays if any location it covers is still ticked; "" means the residue has no alternates
    if covers == "" or covers != covers:
        return True
    return any(chain_label(pdb_code, c) not in off for c in covers)


def chain_filtered(df):
    # the sidebar's Chains and Locations choices
    off = st.session_state.get("chain_off", set())
    loc_off = st.session_state.get("loc_off", set())
    if df is None:
        return df
    if len(off) > 0 and "chain" in df.columns:
        df = df[[chain_label(p, c) not in off for p, c in zip(df["pdb_code"], df["chain"])]]
    if len(loc_off) > 0 and "covers" in df.columns:
        df = df[[kept_location(p, c, loc_off) for p, c in zip(df["pdb_code"], df["covers"])]]
    if len(df.index) == 0:
        st.caption("No results in the chosen chains and locations: change them in the Structures list.")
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


NONE_LOADED = "None of the structures could be loaded, so there is nothing to calculate."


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
        except URLError:
            st.error(f"{pdb} couldn't be downloaded. Check your internet connection.")
        except Exception as e:
            st.error(f"{pdb}: {e}")
    return pobjs


@st.cache_data(show_spinner=False)
def structure_options(pdb, upload=None):
    try:
        pobj = load_one(pdb, upload)
    except Exception:
        return [], []
    chains = [chain_label(pobj.pdb_code, c) for c in pobj.chains]
    letters = [chain_label(pobj.pdb_code, lt) for lt in pobj.available_altlocs()]
    return chains, letters


def structure_choices(ls_structures):
    # chains and alternate locations of every structure, read when it is added
    chains, letters = [], []
    for pdb in ls_structures:
        upload = st.session_state.uploads.get(pdb) if pdb.startswith("upload:") else None
        if pdb.startswith("upload:") and upload is None:
            continue
        c, lt = structure_options(pdb, upload)
        chains += c
        letters += lt
    return chains, letters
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
                if len(pobjs) == 0:
                    df_geos = None
                    st.error(NONE_LOADED)
                else:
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
def maker_atoms(ls_structures, result_key, headings=True, label="Calculate dataframe", show=True, auto=False):
    cfg.init()
    df_atoms = st.session_state.get(result_key)
    if len(ls_structures) == 0 or len(ls_structures[0]) == 0:
        st.write("No structures entered")
    else:        
        if headings:
            st.write("### (2/3) Calculation")        
        if st.button(label, type="primary") or (auto and df_atoms is None):
            pobjs = load_pdbs(ls_structures)
            if len(pobjs) == 0:
                df_atoms = None
                st.error(NONE_LOADED)
            else:
                df_atoms = gg.GeometryMaker(pobjs).calculateData()
                                                                                             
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