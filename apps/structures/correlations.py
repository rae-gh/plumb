# 2026-12-12	ralcraft	3. Differences tab: geometry differences for every pair of structures
# 2026-12-12	ralcraft	Differences plot with x, y and hue, table in an expander
# 2026-12-12	ralcraft	Superposition on a reference: RMSD, CA and atom distances, 3D view
# 2026-12-12	ralcraft	3D view coloured by ca_dist to the reference
# 2026-12-12	ralcraft	Superposition moved to Atom Map; ca_dist and atom_dist kept here
# 2026-12-12	ralcraft	Caption: chains paired by matching residues
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
import shared.residue_picker as rp
import shared.search_builder as sb
from plumb.geometry.difference import differences
from plumb.structure.align import atom_table, superpose, residue_distances

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Correlations")
cfg.init()

SEARCHES = {q: name for name, q in sb.PRESETS["corr"].items()}
QUICK = ["phi", "psi", "omega", "tau", "N:CA", "CA:C", "C:O", "C:N+1", "N:O", "N:N+1", "CA:CA+1"] + list(SEARCHES.keys())
QUICK_HELP = {"N:CA": "N to CA bond", "CA:C": "CA to C bond", "C:O": "carbonyl bond", "C:N+1": "peptide bond",
              "N:O": "N to O in the same residue", "N:N+1": "N to the next N", "CA:CA+1": "CA to the next CA"}

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
tab_measures, tab_visualise, tab_diff = st.tabs(["1. Measures", "2. Visualise", "3. Differences"])
choice_box = tab_measures.container()
calc_box = tab_visualise.container()
plot_box = tab_visualise.container()
diff_box = tab_diff.container()
footer = st.container()
######################################################


def add_measure(m):
    m = m.strip()
    if m != "" and m not in ss.ls_geos:
        ss.ls_geos = ss.ls_geos + [m]
    rp.init()
    rp.clear()


def remove_measure(m):
    ss.ls_geos = [g for g in ss.ls_geos if g != m]


def clear_measures():
    ss.ls_geos = []


def add_manual():
    for m in ss.corr_text.split():
        add_measure(m)
    ss.corr_text = ""
    sb.save("corr_text")


def quick_label(m):
    if m in rp.SHORT_HELP:
        return f"{m}: {rp.SHORT_HELP[m]}"
    if m in SEARCHES:
        return f"{SEARCHES[m]}: {m}"
    return f"{m}: {QUICK_HELP[m]}"


# QUOTE ##############################################
quote_box.caption('''
"Proteins are essential to life, and understanding their structure can facilitate a mechanistic understanding of their function."(Jumper et al, 2021)
''')

# MEASURES ###########################################
structures = state.structures()
with choice_box:
    st.caption(f"Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice.")
    st.markdown("**Selected measures**")
    with st.container(horizontal=True, vertical_alignment="center"):
        if len(ss.ls_geos) == 0:
            st.caption("None yet: add measures below.")
        for m in ss.ls_geos:
            st.button(f"{m}  ✕", key=f"corr_rm_{m}", on_click=remove_measure, args=(m,), help="Remove this measure", width="content")
        if len(ss.ls_geos) > 1:
            st.button("Clear all", key="corr_clear", on_click=clear_measures, type="tertiary", width="content")
    st.write("---")
    sb.keep({"corr_how": "Selection", "corr_quick": QUICK[0], "corr_text": ""})
    st.radio("Add a measure by", sb.HOW + ["Criteria"], key="corr_how", horizontal=True, on_change=sb.save, args=("corr_how",))
    if ss.corr_how == "Selection":
        rp.picker(add_measure)
    elif ss.corr_how == "Quick choice":
        cols = st.columns([3, 1], vertical_alignment="bottom")
        cols[0].selectbox("Measure", QUICK, key="corr_quick", format_func=quick_label, on_change=sb.save, args=("corr_quick",))
        cols[1].button("Add measure", key="corr_quick_add", on_click=add_measure, args=(ss.corr_quick,), type="primary", width="stretch")
    elif ss.corr_how == "Criteria":
        m = sb.builder("corr")
        st.button("Add measure", key="corr_crit_add", on_click=add_measure, args=(m,), disabled=m == "", type="primary")
    else:
        cols = st.columns([3, 1], vertical_alignment="bottom")
        cols[0].text_input("Measure", key="corr_text", on_change=sb.save, args=("corr_text",), placeholder="e.g. N:CA:C or C-1:N:CA:C",
                           help="2, 3 or 4 atoms for a distance, angle or dihedral, or a shorthand: phi, psi, omega, tau. Several can be added at once, space separated. See Help.")
        cols[1].button("Add measure", key="corr_text_add", on_click=add_manual, type="primary", width="stretch")

# results belong to one set of structures and measures
key = " ".join(structures) + "|" + " ".join(ss.ls_geos)
if ss.get("corr_key") != key:
    ss.corr_df = None
    ss.corr_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_geos(structures, ss.ls_geos, headings=False, result_key="corr_df", label="Calculate")
with plot_box:
    st.write("---")
    gp.geo_plot(df, headings=False, button=False)

# DIFFERENCES ########################################
with diff_box:
    if df is None or len(df.index) == 0:
        st.caption("Calculate the measures on 2. Visualise first.")
    elif df["pdb_code"].nunique() < 2:
        st.caption("Differences need at least two structures.")
    else:
        codes = list(dict.fromkeys(df["pdb_code"]))
        ref = ss.get("atom_ref") if ss.get("atom_ref") in codes else codes[0]
        align_key = (key, ref, tuple(sorted(ss.get("chain_off", set()))))
        if ss.get("corr_align_key") != align_key:
            with st.spinner("Superposing..."):
                atoms = dm.chain_filtered(atom_table(dm.load_pdbs(structures)))
                ss.corr_align = superpose(atoms, ref)
                ss.corr_align_key = align_key
        aligned, summary = ss.corr_align
        df_diff = residue_distances(aligned, differences(df))
        n_pairs = df_diff[["pdb_code_1", "pdb_code_2"]].drop_duplicates().shape[0]
        st.caption(f"{len(df_diff)} matching residues across {n_pairs} pair{'s' if n_pairs != 1 else ''} of structures. A residue matches when residue number, insertion code and amino acid are the same, in chains paired by those matches (chain and chain_2; a chain pairs with the chain it shares over half its residues with). "
                   "Each d_ column is structure 2 minus structure 1; dihedrals are wrapped into -180° to 180°. Measures that can match several atoms per residue are left out. "
                   f"ca_dist is the distance between the two CA atoms after superposition, atom_dist the mean distance over the atoms with the same name; both are after superposing onto {ref} (choose the reference on Atom Map), so for pairs without {ref} they are not that pair's own best fit; they are empty for structures with fewer than 3 CA atoms matching {ref}.")
        with st.expander("Expand difference dataframe"):
            st.dataframe(df_diff, hide_index=True)
        st.write("---")
        gp.diff_plot(df_diff)

# FOOTER #############################################
footer.divider()
footer.caption("Full references are on the [Citations](/Cite) page.")
