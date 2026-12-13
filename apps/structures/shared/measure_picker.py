# 2026-12-13	ralcraft	Correlations measure picker shared with the Report page
import streamlit as st
from streamlit import session_state as ss
import shared.residue_picker as rp
import shared.search_builder as sb

SEARCHES = {q: name for name, q in sb.PRESETS["corr"].items()}
QUICK = ["phi", "psi", "omega", "tau", "N:CA", "CA:C", "C:O", "C:N+1", "N:O", "N:N+1", "CA:CA+1"] + list(SEARCHES.keys())
QUICK_HELP = {"N:CA": "N to CA bond", "CA:C": "CA to C bond", "C:O": "carbonyl bond", "C:N+1": "peptide bond",
              "N:O": "N to O in the same residue", "N:N+1": "N to the next N", "CA:CA+1": "CA to the next CA"}


def add_measure(m, ls_key):
    m = m.strip()
    if m != "" and m not in ss[ls_key]:
        ss[ls_key] = ss[ls_key] + [m]
    rp.init()
    rp.clear()


def remove_measure(m, ls_key):
    ss[ls_key] = [g for g in ss[ls_key] if g != m]


def clear_measures(ls_key):
    ss[ls_key] = []


def add_manual(p, ls_key):
    for m in ss[p + "text"].split():
        add_measure(m, ls_key)
    ss[p + "text"] = ""
    sb.save(p + "text")


def quick_label(m):
    if m in rp.SHORT_HELP:
        return f"{m}: {rp.SHORT_HELP[m]}"
    if m in SEARCHES:
        return f"{SEARCHES[m]}: {m}"
    return f"{m}: {QUICK_HELP[m]}"


def measure_choice(prefix, ls_key):
    p = prefix + "_"
    if ls_key not in ss:
        ss[ls_key] = []
    st.markdown("**Selected measures**")
    with st.container(horizontal=True, vertical_alignment="center"):
        if len(ss[ls_key]) == 0:
            st.caption("None yet: add measures below.")
        for m in ss[ls_key]:
            st.button(f"{m}  ✕", key=f"{p}rm_{m}", on_click=remove_measure, args=(m, ls_key), help="Remove this measure", width="content")
        if len(ss[ls_key]) > 1:
            st.button("Clear all", key=p + "clear", on_click=clear_measures, args=(ls_key,), type="tertiary", width="content")
    st.write("---")
    sb.keep({p + "how": "Selection", p + "quick": QUICK[0], p + "text": ""})
    st.radio("Add a measure by", sb.HOW + ["Criteria"], key=p + "how", horizontal=True, on_change=sb.save, args=(p + "how",))
    how = ss[p + "how"]
    if how == "Selection":
        rp.picker(lambda m: add_measure(m, ls_key))
    elif how == "Quick choice":
        cols = st.columns([3, 1], vertical_alignment="bottom")
        cols[0].selectbox("Measure", QUICK, key=p + "quick", format_func=quick_label, on_change=sb.save, args=(p + "quick",))
        cols[1].button("Add measure", key=p + "quick_add", on_click=add_measure, args=(ss[p + "quick"], ls_key), type="primary", width="stretch")
    elif how == "Criteria":
        m = sb.builder("corr", tag=None if prefix == "corr" else prefix)
        st.button("Add measure", key=p + "crit_add", on_click=add_measure, args=(m, ls_key), disabled=m == "", type="primary")
    else:
        cols = st.columns([3, 1], vertical_alignment="bottom")
        cols[0].text_input("Measure", key=p + "text", on_change=sb.save, args=(p + "text",), placeholder="e.g. N:CA:C or C-1:N:CA:C",
                           help="2, 3 or 4 atoms for a distance, angle or dihedral, or a shorthand: phi, psi, omega, tau. Several can be added at once, space separated. See Help.")
        cols[1].button("Add measure", key=p + "text_add", on_click=add_manual, args=(p, ls_key), type="primary", width="stretch")
