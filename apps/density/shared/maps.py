# 2026-12-12	ralcraft	Density loaded on demand, X-ray or cryo-EM; map facts
import numpy as np
import pandas as pd
import gemmi
import streamlit as st
from streamlit import session_state as ss
from plumb.density import fetch
from plumb.density import mapfunctions as mfun
from plumb.density.mapfile import MapFile
from plumb.structure.loader import load_structure


def map_summary(code, kind, path, resolution):
    grid = gemmi.read_ccp4_map(path, setup=True).grid
    vals = np.asarray(grid)
    c = grid.unit_cell
    return {
        "pdb": code,
        "map": kind,
        "resolution": resolution,
        "spacegroup": grid.spacegroup.hm if grid.spacegroup else "",
        "cell": f"{c.a:.2f} {c.b:.2f} {c.c:.2f} {c.alpha:.1f} {c.beta:.1f} {c.gamma:.1f}",
        "grid": f"{grid.nu} x {grid.nv} x {grid.nw}",
        "min": vals.min(),
        "max": vals.max(),
        "mean": vals.mean(),
        "rms": vals.std(),
        "file": path,
    }


def load_density(code):
    method = fetch.method(code)
    if "X-RAY" in method:
        d = fetch.DensityRspb(code)
        rows = [map_summary(code, "2Fo-Fc", d.path_fofc2_ccp4, d.resolution), map_summary(code, "Fo-Fc", d.path_fofc_ccp4, d.resolution)]
        return rows, {"method": "X-ray", "cif": d.path_cif, "map": d.path_fofc2_ccp4, "map_name": "2Fo-Fc"}
    if "ELECTRON MICROSCOPY" in method:
        d = fetch.DensityEmdb(code)
        rows = [map_summary(code, d.emdb_code, d.path_map, d.resolution)]
        return rows, {"method": "cryo-EM", "cif": d.path_cif, "map": d.path_map, "map_name": d.emdb_code}
    raise ValueError(f"method is {method.lower()}, not X-ray or cryo-EM")


def ensure_density(code):
    if code in ss.paths or code in ss.load_errors:
        return code in ss.paths
    with st.spinner(f"Fetching density for {code}...", show_time=True):
        try:
            ss.loaded[code], ss.paths[code] = load_density(code)
        except Exception as e:
            ss.load_errors[code] = str(e)
    return code in ss.paths


def density_status(code):
    if not ensure_density(code):
        st.error(f"{code}: no density loaded ({ss.load_errors[code]})")
        return None
    with st.expander(f"{code} map facts"):
        st.dataframe(pd.DataFrame(ss.loaded[code]), hide_index=True)
    return ss.paths[code]


@st.cache_resource
def structure(code, cif_path):
    return load_structure(code, text=open(cif_path).read())


@st.cache_resource
def map_functions(code, map_path, cif_path, interp):
    return mfun.MapFunctions(code, MapFile(code, map_path), structure(code, cif_path), interp)
