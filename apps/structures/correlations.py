import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
import shared.residue_picker as rp
import shared.search_builder as sb

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Correlations")
cfg.init()

SEARCHES = {q: name for name, q in sb.PRESETS["corr"].items()}
QUICK = ["phi", "psi", "omega", "tau", "N:CA", "CA:C", "C:O", "C:N+1", "N:O", "N:N+1", "CA:CA+1"] + list(SEARCHES.keys())
QUICK_HELP = {"N:CA": "N to CA bond", "CA:C": "CA to C bond", "C:O": "carbonyl bond", "C:N+1": "peptide bond",
              "N:O": "N to O in the same residue", "N:N+1": "N to the next N", "CA:CA+1": "CA to the next CA"}

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
tab_measures, tab_visualise = st.tabs(["1. Measures", "2. Visualise"])
choice_box = tab_measures.container()
calc_box = tab_visualise.container()
plot_box = tab_visualise.container()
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

# FOOTER #############################################
footer.divider()
footer.caption("Full references are on the [Citations](/Cite) page.")
