# 2026-12-12	ralcraft	alphafold_latest from stru loader
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
import streamlit as st
from streamlit import session_state as ss
import json
import re
import urllib.parse
import requests
import pandas as pd
from shared import config as cfg
from shared import header as hd
from shared import state
from plumb.structure import loader as pl

hd.header("Structure Choice")
cfg.init()

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
msg_box = st.container()
tab_gene, tab_pdb, tab_up = st.tabs(["Search by gene", "Search PDB", "Upload"])
gene_inputs = tab_gene.container()
gene_results = tab_gene.container()
pdb_inputs = tab_pdb.container()
pdb_results = tab_pdb.container()
up_inputs = tab_up.container()
up_results = tab_up.container()
footer = st.container()
######################################################


def tick_changed(key, names):
    ls = list(state.structures())
    for row, change in ss[key]["edited_rows"].items():
        if "chosen" not in change:
            continue
        name = names[int(row)]
        if change["chosen"] and name not in ls:
            ls.append(name)
        if not change["chosen"] and name in ls:
            ls.remove(name)
    state.set_structures(ls)


def tick_table(df, name_col, key):
    names = list(df[name_col])
    df.insert(0, "chosen", [n in state.structures() for n in names])
    key = f"{key}_{ss.chosen_version}"
    st.data_editor(
        df,
        key=key,
        on_change=tick_changed,
        args=(key, names),
        disabled=[c for c in df.columns if c != "chosen"],
        column_config={"chosen": st.column_config.CheckboxColumn("chosen"), "link": st.column_config.LinkColumn("link")},
        hide_index=True,
    )


def gene_search(url, url_un):
    accessions = []
    accession = ""
    pdbs = ""
    pdb_dict = {"pdb": [], "link": [], "method": [], "resolution": [], "chains": [], "residues": []}
    count = 0

    data = requests.get(url=url).json()
    un_accessions = []
    if url_un != "":
        data_un = requests.get(url=url_un).json()
        un_accessions = [dt["primaryAccession"] for dt in data_un["results"]]
    if len(data["results"]) > 0:
        accession = data["results"][-1]["primaryAccession"]
        accessions = [accession] + un_accessions

        for x in data["results"][0]["uniProtKBCrossReferences"]:
            if x["database"] == "PDB":
                pdb = x["id"]
                method, reso, chains, residues = "", "", "", ""
                for prop in x["properties"]:
                    if prop["key"] == "Method":
                        method = prop["value"]
                    elif prop["key"] == "Resolution":
                        reso = prop["value"]
                    elif prop["key"] == "Chains":
                        chains = prop["value"].split("=")[0]
                        residues = prop["value"].split("=")[1]
                pdbs += f"{pdb} "
                pdb_dict["pdb"].append(pdb)
                pdb_dict["link"].append(f"https://www.ebi.ac.uk/pdbe/entry/pdb/{pdb}")
                pdb_dict["method"].append(method)
                pdb_dict["resolution"].append(str(reso))
                pdb_dict["chains"].append(chains)
                pdb_dict["residues"].append(residues)
                count += 1

    afs = []
    if len(accession) > 0:
        for i, acc in enumerate(accessions):
            af_pdb = pl.alphafold_latest(acc)
            if af_pdb != "":
                afs.append((af_pdb, acc, i > 0))

    return {
        "found": len(accession) > 0,
        "accessions": accessions,
        "afs": afs,
        "pdbs": pdbs[:-1],
        "pdb_dict": pdb_dict if count > 0 else None,
    }


RCSB_METHODS = {"X-ray": ["X-RAY DIFFRACTION"], "EM": ["ELECTRON MICROSCOPY"], "NMR": ["SOLUTION NMR", "SOLID-STATE NMR"]}
PDB_CAP = 500


def rcsb_query(method, max_res):
    nodes = [
        {"type": "terminal", "service": "text", "parameters": {"attribute": "exptl.method", "operator": "in", "value": RCSB_METHODS[method]}},
        {"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_entry_info.polymer_entity_count_protein", "operator": "greater", "value": 0}},
    ]
    sort = {"sort_by": "rcsb_accession_info.initial_release_date", "direction": "desc"}
    if method != "NMR":
        nodes.append({"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_entry_info.resolution_combined", "operator": "less_or_equal", "value": max_res}})
        sort = {"sort_by": "rcsb_entry_info.resolution_combined", "direction": "asc"}
    return {
        "query": {"type": "group", "logical_operator": "and", "nodes": nodes},
        "return_type": "entry",
        "request_options": {"paginate": {"start": 0, "rows": PDB_CAP}, "results_content_type": ["experimental"], "sort": [sort]},
    }


def pdb_search(query):
    r = requests.post("https://search.rcsb.org/rcsbsearch/v2/query", json=query, timeout=30)
    if r.status_code == 204:
        return {"total": 0, "df": None}
    d = r.json()
    ids = [x["identifier"] for x in d["result_set"]]
    g = "{entries(entry_ids: %s) {rcsb_id struct {title} exptl {method} rcsb_entry_info {resolution_combined}}}" % json.dumps(ids)
    entries = requests.post("https://data.rcsb.org/graphql", json={"query": g}, timeout=60).json()["data"]["entries"]
    info = {e["rcsb_id"]: e for e in entries}
    rows = {"pdb": [], "link": [], "method": [], "resolution": [], "title": []}
    for i in ids:
        res = info[i]["rcsb_entry_info"]["resolution_combined"]
        rows["pdb"].append(i)
        rows["link"].append(f"https://www.ebi.ac.uk/pdbe/entry/pdb/{i}")
        rows["method"].append(info[i]["exptl"][0]["method"])
        rows["resolution"].append(res[0] if res else None)
        rows["title"].append(info[i]["struct"]["title"])
    return {"total": d["total_count"], "df": pd.DataFrame(rows)}


def uploaded():
    errors = []
    for f in ss[f"uploader_{ss.upload_version}"] or []:
        text = f.getvalue().decode("utf-8", errors="replace")
        if "ATOM" not in text:
            errors.append(f.name)
            continue
        state.add_upload("upload:" + re.sub(r"[\s,]+", "_", f.name), text, f.name.lower().endswith(".cif"))
    ss.upload_errors = errors
    ss.upload_version += 1


# QUOTE ##############################################
quote_box.caption('''
"For certain types of important digital objects, there are well-curated, deeply-integrated, special-purpose repositories such as Genbank3,
Worldwide Protein Data Bank (wwPDB4), and UniProt5 in the life sciences ... These foundational and critical core resources are continuously
curating and capturing high-value reference datasets and fine-tuning them to enhance scholarly output, provide support for both
human and mechanical users, and provide extensive tooling to access their content in rich, dynamic ways."(Wilkinson et al, 2016)
''')

# SAMPLE #############################################
with msg_box:
    cols = st.columns([3, 1])
    cols[0].caption("New to PLUMB? Each example replaces your structures and opens a page with its results:")
    cols[0].caption("**BRCA1:** its AlphaFold model with the experimental structures of its RING (1JM7) and BRCT (1JNX) domains, on Validation.")
    cols[0].caption("**Iron:** the protein atoms holding the iron in three iron-sulphur proteins (5D8V, 4U9H, 5JSK), on Contact Map.")
    cols[0].caption("**Cytochrome c:** the CA contact map of 1HRC, the example in Bittrich et al. (2019), on Contact Map.")
    cols[1].button("Try BRCA1", on_click=state.load_sample, width="stretch")
    cols[1].button("Try iron", on_click=state.load_iron, width="stretch")
    cols[1].button("Try cytochrome", on_click=state.load_cytc, width="stretch")

# SEARCH BY GENE #####################################
with gene_inputs:
    cols = st.columns([1, 1, 1, 1])
    with cols[0]:
        gene = st.text_input("Gene", value="BRCA1")
    with cols[1]:
        taxon = st.text_input("Taxon", value="9606", help="NCBI taxonomy ID; human is 9606")
    with cols[2]:
        include_un = st.checkbox("Include unreviewed entries", value=False, help="Adds AlphaFold models for unreviewed UniProt entries; slower")
    with cols[3]:
        st.caption(f"AlphaFold DB version: v{state.af_version()}, from the [AlphaFold DB API](https://alphafold.ebi.ac.uk/api-docs) (Varadi et al., 2024)")
    url = f"https://rest.uniprot.org/uniprotkb/search?query=reviewed:true+AND+organism_id:{taxon}+AND+gene_exact:{gene}"
    url_un = ""
    if include_un:
        url_un = f"https://rest.uniprot.org/uniprotkb/search?query=reviewed:false+AND+organism_id:{taxon}+AND+gene_exact:{gene}"
    cols = st.columns([1, 1, 1, 1])
    with cols[1]:
        reviewed = "" if include_un else "reviewed:true+AND+"
        st.write(f"[See this search on UniProt](https://www.uniprot.org/uniprotkb?query={reviewed}organism_id:{taxon}+AND+gene_exact:{gene})")
    if cols[0].button("Find structures"):
        try:
            ss.search = gene_search(url, url_un)
        except Exception as e:
            ss.search = None
            msg_box.error(f"Search failed: {e}")

if ss.search is not None and not ss.search["found"]:
    msg_box.warning("No structures found")

if ss.search is not None and ss.search["found"]:
    with gene_results:
        tab_af, tab_pdbs = st.tabs(["AlphaFold structures", "PDB structures"])
        with tab_af:
            df_af = pd.DataFrame({
                "structure": [a[0] for a in ss.search["afs"]],
                "accession": [a[1] for a in ss.search["afs"]],
                "reviewed": ["no" if a[2] else "yes" for a in ss.search["afs"]],
                "link": [f"https://alphafold.ebi.ac.uk/entry/{a[1]}" for a in ss.search["afs"]],
            })
            tick_table(df_af, "structure", "af_table")
        with tab_pdbs:
            if ss.search["pdb_dict"] is None:
                st.caption("No PDB structures for this gene")
            else:
                tick_table(pd.DataFrame.from_dict(ss.search["pdb_dict"]), "pdb", "pdb_table")

# SEARCH PDB #########################################
with pdb_inputs:
    cols = st.columns([1, 1, 1, 1])
    with cols[0]:
        method = st.radio("Method", list(RCSB_METHODS.keys()), horizontal=True)
    with cols[1]:
        max_res = st.slider("Resolution (Å) at most", min_value=0.4, max_value=4.0, value=0.8, step=0.05, disabled=method == "NMR", help="Not used for NMR, which has no resolution")
    with cols[3]:
        st.caption("Searched with the [RCSB PDB Search and Data APIs](https://search.rcsb.org) (Rose et al., 2021)")
    query = rcsb_query(method, max_res)
    cols = st.columns([1, 1, 1, 1])
    with cols[1]:
        st.write(f"[See this search on RCSB PDB](https://www.rcsb.org/search?request={urllib.parse.quote(json.dumps(query))})")
    if cols[0].button("Search PDB"):
        try:
            ss.pdb_search = pdb_search(query)
        except Exception as e:
            ss.pdb_search = None
            msg_box.error(f"PDB search failed: {e}")

if ss.pdb_search is not None:
    with pdb_results:
        if ss.pdb_search["total"] == 0:
            st.caption("No PDB structures match")
        else:
            shown = len(ss.pdb_search["df"])
            if shown < ss.pdb_search["total"]:
                st.caption(f"{ss.pdb_search['total']} structures match; showing the first {shown} (best resolved, or newest for NMR)")
            else:
                st.caption(f"{shown} structures match")
            tick_table(ss.pdb_search["df"].copy(), "pdb", "rcsb_table")

# UPLOAD #############################################
with up_inputs:
    st.file_uploader(
        "PDB or mmCIF files",
        type=["pdb", "ent", "cif"],
        accept_multiple_files=True,
        key=f"uploader_{ss.upload_version}",
        on_change=uploaded,
    )
    st.caption("Uploaded files stay in memory for your session only. They are not saved to disk or shared, and are gone when you close the tab.")

if len(ss.get("upload_errors", [])) > 0:
    msg_box.warning(f"No atoms found in: {', '.join(ss.upload_errors)}")
    ss.upload_errors = []

if len(ss.uploads) > 0:
    with up_results:
        df_up = pd.DataFrame({
            "structure": list(ss.uploads.keys()),
            "type": ["mmCIF" if v["cif"] else "PDB" for v in ss.uploads.values()],
            "size (KB)": [round(len(v["text"]) / 1024, 1) for v in ss.uploads.values()],
        })
        tick_table(df_up, "structure", "up_table")

# FOOTER #############################################
footer.divider()
footer.caption("Structure data from the [Protein Data Bank](https://www.wwpdb.org), [AlphaFold DB](https://alphafold.ebi.ac.uk) (models and latest versions via its [API](https://alphafold.ebi.ac.uk/api-docs)) and [UniProt](https://www.uniprot.org). Full references are on the [Cite](/Cite) page.")
