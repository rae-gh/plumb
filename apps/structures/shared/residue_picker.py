# 2026-12-12	ralcraft	Restrict every picked residue, including the last atom's
# 2026-12-12	ralcraft	Drawing moved to plumb.geometry.picker
# 2026-12-12	ralcraft	Shorthands from new geometry module
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
import streamlit as st
from streamlit import session_state as ss
from plumb.geometry.maker import SHORTHANDS
from plumb.geometry.picker import AAS, OFFSETS, offset_of, figure

RES_NAMES = {-1: "i-1", 0: "i", 1: "i+1"}

NAMES = {
    "N:CA:C": "tau",
    "C-1:N:CA:C": "phi",
    "N:CA:C:N+1": "psi",
    "CA:C:N+1:CA+1": "omega",
    "CA-1:C-1:N:CA": "omega (previous peptide)",
    "N:N+1": "N to next N",
}
SHORT_OF = {v: k for k, v in SHORTHANDS.items()}
SHORT_HELP = {
    "phi": "Phi, the backbone dihedral about N-CA",
    "psi": "Psi, the backbone dihedral about CA-C",
    "omega": "Omega, the peptide bond dihedral to the next residue",
    "tau": "Tau, the backbone angle at CA",
}
KINDS = {1: "pick another atom", 2: "distance", 3: "angle", 4: "dihedral"}


def init():
    if "picked" not in ss:
        ss.picked = []
    if "picker_version" not in ss:
        ss.picker_version = 0
    for o in OFFSETS:
        if f"pick_aa_{o}" not in ss:
            ss[f"pick_aa_{o}"] = "ALA"
    if "pick_only" not in ss:
        ss.pick_only = False


def chosen_aas():
    return {o: ss[f"pick_aa_{o}"] for o in OFFSETS}


def picked_changed(key):
    points = ss[key]["selection"]["points"]
    if len(points) == 0 or len(ss.picked) >= 4:
        return
    atom = points[-1]["customdata"]
    if isinstance(atom, list):
        atom = atom[0]
    if atom not in ss.picked:
        ss.picked.append(atom)


def clear():
    ss.picked = []
    ss.picker_version += 1


def measure():
    return ":".join(ss.picked)


def restricted():
    # the amino acid goes on the first picked atom of each residue
    aas = chosen_aas()
    out = []
    done = set()
    for p in ss.picked:
        o = offset_of(p)
        if o not in done:
            out.append(f"{p}[aa|{aas[o]}]")
            done.add(o)
        else:
            out.append(p)
    return ":".join(out)


def picker(on_add):
    init()
    cols = st.columns(4)
    for c, o in zip(cols[:3], OFFSETS):
        c.selectbox(f"Residue {RES_NAMES[o]}", AAS, key=f"pick_aa_{o}", on_change=clear)
    cols[0].checkbox("Only these amino acids", key="pick_only", help="Restrict the measure to residues with these amino acids")
    key = f"picker_{ss.picker_version}"
    cols = st.columns([3, 1])
    with cols[0]:
        st.plotly_chart(
            figure(chosen_aas(), ss.picked), key=key, on_select=lambda: picked_changed(key), selection_mode="points",
            config={"displayModeBar": False}, width="stretch",
        )
    with cols[1]:
        n = len(ss.picked)
        m = measure()
        if n == 0:
            st.caption("Click 2 atoms for a distance, 3 for an angle or 4 for a dihedral.")
        else:
            if ss.pick_only:
                m = restricted()
            else:
                m = SHORT_OF.get(m, m)
            st.code(m, language=None)
            name = NAMES.get(measure(), "")
            st.caption(KINDS[n] + (f": {name}" if name else ""))
        st.button("Add measure", on_click=on_add, args=(m,), disabled=n < 2, type="primary", width="stretch")
        st.button("Clear", on_click=clear, disabled=n == 0, width="stretch")
        st.caption("Side chain drawings from [PDBe](https://www.ebi.ac.uk/pdbe/) chemical components.")
