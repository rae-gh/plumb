# 2026-12-12	ralcraft	Structure choice page: PDB search, X-ray and cryo-EM with deposited density
import json
import urllib.parse
import requests
import pandas as pd
import streamlit as st
from streamlit import session_state as ss
from shared import header as hd
from shared import state

PDB_CAP = 500
METHODS = {"X-ray": "X-RAY DIFFRACTION", "Cryo-EM": "ELECTRON MICROSCOPY"}


def rcsb_query(methods, max_res):
    nodes = [
        {"type": "terminal", "service": "text", "parameters": {"attribute": "exptl.method", "operator": "in", "value": [METHODS[m] for m in methods]}},
        {"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_accession_info.has_released_experimental_data", "operator": "exact_match", "value": "Y"}},
        {"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_entry_info.polymer_entity_count_protein", "operator": "greater", "value": 0}},
        {"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_entry_info.resolution_combined", "operator": "less_or_equal", "value": max_res}},
    ]
    return {
        "query": {"type": "group", "logical_operator": "and", "nodes": nodes},
        "return_type": "entry",
        "request_options": {
            "paginate": {"start": 0, "rows": PDB_CAP},
            "results_content_type": ["experimental"],
            "sort": [{"sort_by": "rcsb_entry_info.resolution_combined", "direction": "asc"}],
        },
    }


def pdb_search(query):
    r = requests.post("https://search.rcsb.org/rcsbsearch/v2/query", json=query, timeout=30)
    if r.status_code == 204:
        return {"total": 0, "df": None}
    d = r.json()
    ids = [x["identifier"] for x in d["result_set"]]
    g = "{entries(entry_ids: %s) {rcsb_id exptl {method} struct {title} rcsb_entry_info {resolution_combined}}}" % json.dumps(ids)
    entries = requests.post("https://data.rcsb.org/graphql", json={"query": g}, timeout=60).json()["data"]["entries"]
    info = {e["rcsb_id"]: e for e in entries}
    rows = {"pdb": [], "method": [], "resolution": [], "title": []}
    for i in ids:
        res = info[i]["rcsb_entry_info"]["resolution_combined"]
        rows["pdb"].append(i.lower())
        rows["method"].append(", ".join(e["method"].lower() for e in info[i]["exptl"]))
        rows["resolution"].append(res[0] if res else None)
        rows["title"].append(info[i]["struct"]["title"])
    return {"total": d["total_count"], "df": pd.DataFrame(rows)}


# PAGE ###############################################
hd.header("Structure choice")

cols = st.columns([1, 1, 1, 2])
methods = cols[0].pills("Method", list(METHODS), selection_mode="multi", default=list(METHODS))
max_res = cols[1].slider("Resolution (Å) at most", min_value=0.4, max_value=10.0, value=0.8, step=0.05)
if len(methods) == 0:
    st.caption("Choose at least one method.")
else:
    query = rcsb_query(methods, max_res)
    cols[3].caption("X-ray structures with released structure factors and cryo-EM structures with released maps, searched with the [RCSB PDB Search and Data APIs](https://search.rcsb.org) (Rose et al., 2021)")
    cols[3].write(f"[See this search on RCSB PDB](https://www.rcsb.org/search?request={urllib.parse.quote(json.dumps(query))})")
    if cols[2].button("Search PDB", type="primary"):
        try:
            ss.pdb_search = pdb_search(query)
        except Exception as e:
            ss.pdb_search = None
            st.error(f"PDB search failed: {e}")
if ss.pdb_search is not None:
    if ss.pdb_search["total"] == 0:
        st.caption("No PDB structures match")
    else:
        shown = len(ss.pdb_search["df"])
        st.caption(f"{ss.pdb_search['total']} structures match; showing the {shown} best resolved. Select rows, then add them.")
        st.dataframe(ss.pdb_search["df"], key="search_table", on_select="rerun", selection_mode="multi-row", hide_index=True)
        st.button("Add selected", on_click=state.add_selected)
st.caption("Density is fetched when you first open a structure on Slice or Projection. Cryo-EM maps can be large, so the first fetch may take a while.")
