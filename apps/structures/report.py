# 2026-12-13	ralcraft	Report page: choose sections, download one PDF
# 2026-12-13	ralcraft	Sections added one at a time from an Add new radio
# 2026-12-13	ralcraft	PDF shown in the page as well as downloaded
# 2026-12-13	ralcraft	Correlation sections from the Correlations page measures
# 2026-12-13	ralcraft	Contact map sections from the Contact Map page search
# 2026-12-13	ralcraft	Contact map search chosen here with the Contact Map picker
# 2026-12-13	ralcraft	Correlation measures chosen here with the Correlations picker
# 2026-12-13	ralcraft	Correlation x, y and hues from one list, as on Correlations
# 2026-12-13	ralcraft	Add to report button at the top of every section form
# 2026-12-13	ralcraft	Contents list Remove column wider
# 2026-12-13	ralcraft	Report made straight away when a Try button asks
# 2026-12-13	ralcraft	Element hues offered for contact map sections
# 2026-12-13	ralcraft	Pauling et al. (1951) quote and footer citation
# 2026-12-13	ralcraft	element_pair offered for contact map sections
# 2026-12-13	ralcraft	Atom map sections: flat views, superposed onto the first structure
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
from shared import report_pdf as rp
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
import shared.search_builder as sb
import shared.measure_picker as mp
from plumb.geometry import maker as gg
from plumb.structure.align import superpose, reference_distances

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Report")
cfg.init()

NONE = "None"
KINDS = [NONE, "Ramachandran", "Engh & Huber", "Correlation", "Contact map", "Atom map"]
ATOM_HUES = ["element", "ca_dist", "atom_dist", "aa", "chain", "pdb_code", "bfactor", "occupancy", "altlocs", "rid"]
ATOM_VIEWS = ["xy", "yz", "zx"]
CONTACT_HUES = ["distance", "pdb_code", "aa", "element", "element_from", "element_pair", "chain", "dssp", "altlocs", "resolution", "bf_distance"]
BASE_COLS = ["pdb_code", "resolution", "aa", "altlocs", "dssp", "chain", "rid"]
PER_MEASURE = ["motif_", "occ_", "bf_", "rid2_", "rid3_", "rid4_"]
SHOW = ["All", "Each"]
VIEWER_HEIGHT = 900
EH_GEOS = list(rp.EH_2006_median)
if "rep_items" not in ss:
    ss.rep_items = []

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
contents_box = st.container()
add_box = st.container()
make_box = st.container()
footer = st.container()
######################################################


def describe(item):
    text = f"**{item['kind']}**, {' and '.join(s.lower() for s in item['show'])}"
    if item["kind"] == "Engh & Huber":
        text += ": " + ", ".join(item["measures"])
    if item["kind"] == "Atom map":
        hues = [f"{s.lower()} by {item['hue_' + s.lower()]}" for s in item["show"]]
        return text + f": views {', '.join(item['views'])}, hue " + " and ".join(hues)
    if item["kind"] == "Contact map":
        hues = [f"{s.lower()} by {item['hue_' + s.lower()]}" for s in item["show"]]
        return text + f": {item['measure']}, hue " + " and ".join(hues)
    if item["kind"] == "Correlation":
        hues = [f"{s.lower()} by {item['hue_' + s.lower()]}" for s in item["show"]]
        text += f": {item['x']} against {item['y']}, hue " + " and ".join(hues)
    return text


def add_item():
    item = {"kind": ss.rep_add, "show": list(ss.rep_new_show)}
    if ss.rep_add == "Engh & Huber":
        item["measures"] = list(ss.rep_new_measures)
    if ss.rep_add == "Atom map":
        item.update(views=list(ss.rep_new_views), hue_all=ss.get("rep_new_at_all", "ca_dist"), hue_each=ss.get("rep_new_at_each", "element"))
    if ss.rep_add == "Contact map":
        item.update(measure=ss.rep_new_ct_search, hue_all=ss.get("rep_new_ct_all", "pdb_code"), hue_each=ss.get("rep_new_ct_each", "distance"))
    if ss.rep_add == "Correlation":
        item.update(x=ss.rep_new_x, y=ss.rep_new_y, hue_all=ss.get("rep_new_hue_all", "pdb_code"), hue_each=ss.get("rep_new_hue_each", "aa"))
        item["measures"] = measures_used([item["x"], item["y"], item["hue_all"], item["hue_each"]], ss.rep_geos)
    ss.rep_items = ss.rep_items + [item]
    ss.rep_add = NONE


def plot_cols(geos):
    return BASE_COLS + geos + [pre + m for m in geos for pre in PER_MEASURE]


def measures_used(cols, geos):
    used = [m for m in geos if any(c == m or c in [pre + m for pre in PER_MEASURE] for c in cols)]
    return used if len(used) > 0 else geos[:1]


def remove_item(i):
    ss.rep_items = ss.rep_items[:i] + ss.rep_items[i + 1:]


def partner_filtered(df, geo):
    off = ss.get("chain_off", set())
    df = df.dropna(subset=[geo])
    if len(off) == 0:
        return df
    partner = [f"{p} {gp.info_chain(i, 1)}" for p, i in zip(df["pdb_code"], df[f"info_{geo}"])]
    return df[[c not in off for c in partner]]


def atom_table(gm):
    # as Atom Map: superposed onto the first structure, without unmatched chains, waters, ligands, ions or hydrogens
    df = dm.chain_filtered(gm.calculateData().rename(columns={"pdbCode": "pdb_code"}))
    ref = None
    if df.pdb_code.nunique() > 1:
        ref = str(df.pdb_code.iloc[0])
        aligned, summary = superpose(df.rename(columns={"atom": "atom_name"}), ref)
        df = reference_distances(aligned, ref).rename(columns={"atom_name": "atom"})
        df = df[(df.pdb_code == ref) | df.ref_chain.notna()]
    df = df[df["aa"].isin(gp.AAS)]
    df = df[~df["element"].astype(str).str.upper().isin(["H", "D"])]
    return df, ref


def make_pdf(structures):
    pobjs = dm.load_pdbs(structures)
    if len(pobjs) == 0:
        st.error(dm.NONE_LOADED)
        return None
    geos = []
    for item in ss.rep_items:
        if item["kind"] == "Ramachandran":
            geos += list(rp.RAMA)
        elif item["kind"] in ["Engh & Huber", "Correlation"]:
            geos += item["measures"]
    geos = list(dict.fromkeys(geos))
    gm = gg.GeometryMaker(pobjs)
    df = dm.chain_filtered(gm.calculateGeometry(geos)) if len(geos) > 0 else None
    sections = []
    for item in ss.rep_items:
        if item["kind"] == "Ramachandran":
            sections.append(("Ramachandran", df, {"show": item["show"]}))
        elif item["kind"] == "Contact map":
            df_ct = dm.chain_filtered(gm.calculateGeometry([item["measure"]]))
            sections.append((f"Contact map: {item['measure']}", partner_filtered(df_ct, item["measure"]), item))
        elif item["kind"] == "Atom map":
            atoms, ref = atom_table(gm)
            sections.append((f"Atom map: {', '.join(item['views'])}", atoms, dict(item, ref=ref)))
        elif item["kind"] == "Correlation":
            sections.append((f"Correlation: {item['x']} against {item['y']}", df, item))
        else:
            for m in item["measures"]:
                sections.append((f"Engh & Huber: {m}", df, {"show": item["show"], "measure": m}))
    return rp.make_report([p.pdb_code for p in pobjs], sections, hd.build_stamp())


structures = state.structures()

# QUOTE ##############################################
quote_box.caption('"... we have been attacking the problem of the structure of proteins in several ways." (Pauling et al., 1951)')

# CONTENTS ###########################################
with contents_box:
    st.caption(f"Add sections to the report, then make it as one PDF. It uses the {len(structures)} structures and the chains chosen in the sidebar. All is every structure together; Each is one structure at a time.")
    st.write("#### Report contents")
    if len(ss.rep_items) == 0:
        st.caption("Nothing yet: add a section below.")
    for i, item in enumerate(ss.rep_items):
        cols = st.columns([2, 12], vertical_alignment="center")
        cols[0].button("Remove", key=f"rep_remove_{i}", on_click=remove_item, args=(i,), width="stretch")
        cols[1].markdown(f"{i + 1}. {describe(item)}")

# ADD NEW ############################################
with add_box:
    kind = st.radio("Add new", KINDS, key="rep_add", horizontal=True)
    if kind != NONE:
        add_slot = st.columns([1, 14])[1]
        cols = st.columns([1, 2, 3, 3, 3])
        show = cols[1].multiselect("Show", SHOW, default=SHOW, key="rep_new_show")
        ok = len(show) > 0
        if kind == "Engh & Huber":
            measures = cols[2].multiselect("Measures", EH_GEOS, default=[EH_GEOS[0]], key="rep_new_measures")
            ok = ok and len(measures) > 0
        if kind == "Correlation":
            if "rep_geos" not in ss:
                ss.rep_geos = list(ss.get("ls_geos", []))
            geos = ss.rep_geos
            if len(geos) == 0:
                cols[2].caption("Add at least one measure below.")
                ok = False
            else:
                options = plot_cols(geos)
                gx = cols[2].selectbox("x", options, index=options.index(geos[0]), key="rep_new_x")
                gy = cols[2].selectbox("y", options, index=options.index(geos[1] if len(geos) > 1 else "rid"), key="rep_new_y")
                if "All" in show:
                    cols[3].selectbox("Hue for All", options, index=options.index("pdb_code"), key="rep_new_hue_all")
                if "Each" in show:
                    cols[3].selectbox("Hue for Each", options, index=options.index("aa"), key="rep_new_hue_each")
                ok = ok and gx != gy
                if gx == gy:
                    cols[2].caption("Choose two different columns.")
            with st.columns([1, 14])[1]:
                mp.measure_choice("rep_corr", "rep_geos")
        if kind == "Atom map":
            views = cols[2].multiselect("Views", ATOM_VIEWS, default=ATOM_VIEWS, key="rep_new_views")
            ok = ok and len(views) > 0
            if "All" in show:
                cols[3].selectbox("Hue for All", ATOM_HUES, index=ATOM_HUES.index("ca_dist"), key="rep_new_at_all")
            if "Each" in show:
                cols[4].selectbox("Hue for Each", ATOM_HUES, index=0, key="rep_new_at_each")
        if kind == "Contact map":
            if "All" in show:
                cols[2].selectbox("Hue for All", CONTACT_HUES, index=CONTACT_HUES.index("pdb_code"), key="rep_new_ct_all")
            if "Each" in show:
                cols[3].selectbox("Hue for Each", CONTACT_HUES, index=0, key="rep_new_ct_each")
            pick = st.columns([1, 14])[1]
            with pick:
                start = ss.ls_contacts[0] if len(ss.get("ls_contacts", [])) > 0 else ""
                ss.rep_new_ct_search = sb.query_choice("contacts", start, tag="report")
            ok = ok and ss.rep_new_ct_search != ""
        add_slot.button("Add to report", type="primary", on_click=add_item, disabled=not ok)

# results belong to one set of structures, contents and chains
key = " ".join(structures) + "|" + repr(ss.rep_items) + "|" + " ".join(sorted(ss.get("chain_off", set())))
if ss.get("rep_key") != key:
    ss.rep_pdf = None
    ss.rep_key = key

# MAKE ###############################################
with make_box:
    st.divider()
    auto = ss.pop("rep_auto", False)
    if st.button("Make report", type="primary", disabled=len(ss.rep_items) == 0) or (auto and len(ss.rep_items) > 0):
        with st.spinner("Making the report..."):
            ss.rep_pdf = make_pdf(structures)
    if ss.get("rep_pdf") is not None:
        st.download_button("Download PDF", ss.rep_pdf, file_name="plumb_report.pdf", mime="application/pdf")
        try:
            st.pdf(ss.rep_pdf, height=VIEWER_HEIGHT)
        except Exception:
            st.caption("The PDF can't be shown here until streamlit-pdf is installed; download it instead.")

# FOOTER #############################################
footer.divider()
footer.caption("The quote is from Pauling et al. (1951). Full references are on the [Citations](/Cite) page.")
