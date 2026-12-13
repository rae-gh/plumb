# 2026-12-12	ralcraft	Iron preset uses element FE
# 2026-12-12	ralcraft	AA_LAYOUT from plumb.geometry.aa_layout
# 2026-12-12	ralcraft	Search distance slider up to 20 Å
# 2026-12-13	ralcraft	Picker takes a tag so another page keeps its own choices
import streamlit as st
from streamlit import session_state as ss
from plumb.geometry.aa_layout import AA_LAYOUT

AAS = sorted(AA_LAYOUT.keys())
BACKBONE = ["N", "CA", "C", "O"]
SIDE = sorted(set(n for aa in AA_LAYOUT.values() for n, x, y in aa["atoms"]) - set(BACKBONE))
ELEMENTS = {"any C": "C", "any N": "N", "any O": "O", "any S": "S"}
ATOMS = BACKBONE + SIDE + list(ELEMENTS.keys())
AA_CHOICES = ["any", "standard 20"] + AAS
WHICH = {"nearest": "", "2nd nearest": "@1", "3rd nearest": "@2", "all in the distance range": "@i"}
ORDINAL = {"nearest": "the nearest", "2nd nearest": "the 2nd nearest", "3rd nearest": "the 3rd nearest", "all in the distance range": "every"}

PRESETS = {
    "corr": {
        "Disulfides": "SG:{SG&1}",
        "Backbone H-bonds": "N:{O&2}[dis|2.5><3.5]",
        "Acceptor competition": "N:{O&1@1}",
    },
    "contacts": {
        "CA contacts": "CA[aa|20]:{CA&2@i}[dis|0.5><10,aa|20]",
        "Backbone H-bonds": "N:{O&2@i}[dis|2.5><3.5]",
        "Iron sites": "(FE):(N,O,S&1@i)[dis|1.5><3,aa|20]",
    },
}
DEFAULTS = {
    "corr": dict(frm="N", frm_aa="any", to=["O"], to_aa="any", which="nearest", skip=2, limit=True, dis=(2.5, 3.5)),
    "contacts": dict(frm="CA", frm_aa="standard 20", to=["CA"], to_aa="standard 20", which="all in the distance range", skip=2, limit=True, dis=(0.5, 10.0)),
}


def aa_code(choice):
    if choice == "any":
        return ""
    if choice == "standard 20":
        return "aa|20"
    return f"aa|{choice}"


def aa_words(choice):
    if choice == "any":
        return ""
    if choice == "standard 20":
        return " in a standard amino acid"
    return f" in {choice}"


def atom_words(a):
    return a if a not in ELEMENTS else f"{a[4:]} atom"


def search(c):
    frm = f"({ELEMENTS[c['frm']]})" if c["frm"] in ELEMENTS else c["frm"]
    if aa_code(c["frm_aa"]) != "":
        frm += f"[{aa_code(c['frm_aa'])}]"
    elements = [a for a in c["to"] if a in ELEMENTS]
    if len(elements) > 0:
        inner = ",".join(ELEMENTS[a] for a in elements)
    else:
        inner = ",".join(c["to"])
    if c["skip"] > 0:
        inner += f"&{c['skip']}"
    inner += WHICH[c["which"]]
    to = f"({inner})" if len(elements) > 0 else "{" + inner + "}"
    crit = []
    if c["limit"]:
        crit.append(f"dis|{c['dis'][0]:g}><{c['dis'][1]:g}")
    if aa_code(c["to_aa"]) != "":
        crit.append(aa_code(c["to_aa"]))
    if len(crit) > 0:
        to += "[" + ",".join(crit) + "]"
    return f"{frm}:{to}"


def words(c):
    to = " or ".join(atom_words(a) for a in c["to"])
    s = f"For every {atom_words(c['frm'])}{aa_words(c['frm_aa'])}, {ORDINAL[c['which']]} {to}{aa_words(c['to_aa'])}"
    if c["skip"] == 1:
        s += " in another residue"
    elif c["skip"] > 1:
        s += f" at least {c['skip']} residues away"
    if c["limit"]:
        s += f", between {c['dis'][0]:g} and {c['dis'][1]:g} Å"
    return s + "."


def problem(c):
    if len(c["to"]) == 0:
        return "Choose at least one atom to search for."
    elements = [a for a in c["to"] if a in ELEMENTS]
    if 0 < len(elements) < len(c["to"]):
        return "Choose either atom names or elements (any O, any N ...) to search for, not both."
    if c["which"] == "all in the distance range" and not c["limit"]:
        return "Searching for all needs a distance range."
    return ""


def keep(keys):
    # widget values are lost when the page is left, so a copy is kept, updated on change, and restored every run
    for k, v in keys.items():
        ss[k] = ss.get("keep_" + k, v)


def save(k):
    ss["keep_" + k] = ss[k]


def builder(mode, tag=None):
    p = f"sb_{tag or mode}_"
    keys = {p + k: v for k, v in DEFAULTS[mode].items()}
    keep(keys)
    cols = st.columns(4)
    cols[0].selectbox("From atom", ATOMS, key=p + "frm", on_change=save, args=(p + "frm",), help="Atom names, or any atom of an element")
    cols[1].selectbox("... in amino acid", AA_CHOICES, key=p + "frm_aa", on_change=save, args=(p + "frm_aa",))
    cols[2].multiselect("To atoms", ATOMS, key=p + "to", on_change=save, args=(p + "to",), help="One or more atom names, or one or more elements")
    cols[3].selectbox("... in amino acid", AA_CHOICES, key=p + "to_aa", on_change=save, args=(p + "to_aa",), help="standard 20 leaves out water and ligands")
    cols = st.columns(4)
    if mode == "contacts":
        ss[p + "which"] = "all in the distance range"
        ss[p + "limit"] = True
    else:
        # one partner per residue here; every partner in range is for Contact Map
        cols[0].selectbox("Which", [w for w in WHICH if WHICH[w] != "@i"], key=p + "which", on_change=save, args=(p + "which",))
    cols[1].number_input("Residues away, at least", min_value=0, max_value=10, step=1, key=p + "skip", on_change=save, args=(p + "skip",), help="0 includes the same residue, 1 any other residue, 2 skips the neighbours")
    with cols[2]:
        if mode != "contacts":
            st.checkbox("Limit the distance", key=p + "limit", on_change=save, args=(p + "limit",))
    cols[3].slider("Distance (Å)", 0.0, 20.0, step=0.1, key=p + "dis", on_change=save, args=(p + "dis",), disabled=not ss[p + "limit"])
    c = {k: ss[p + k] for k in DEFAULTS[mode]}
    err = problem(c)
    m = "" if err != "" else search(c)
    if err != "":
        st.warning(err)
    else:
        st.code(m, language=None)
        st.caption(words(c))
    return m


HOW = ["Selection", "Quick choice", "Manual edit"]


def how_changed(p):
    save(p + "how")
    if ss[p + "how"] == "Manual edit":
        ss["keep_" + p + "text"] = ss.get(p + "last", "")


def query_choice(mode, start, tag=None):
    p = f"qc_{tag or mode}_"
    keys = {p + "how": "Selection", p + "quick": list(PRESETS[mode].keys())[0], p + "text": start}
    keep(keys)
    st.radio("Choose the search by", HOW, key=p + "how", horizontal=True, on_change=how_changed, args=(p,))
    how = ss[p + "how"]
    if how == "Selection":
        m = builder(mode, tag)
    elif how == "Quick choice":
        st.selectbox("Search", list(PRESETS[mode].keys()), key=p + "quick", on_change=save, args=(p + "quick",))
        m = PRESETS[mode][ss[p + "quick"]]
        st.code(m, language=None)
    else:
        st.text_input("Search", key=p + "text", on_change=save, args=(p + "text",), help="The full search grammar is on the Help page.")
        m = ss[p + "text"].strip()
    if m != "":
        ss[p + "last"] = m
    return m
