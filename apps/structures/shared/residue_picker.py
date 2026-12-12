# 2026-12-12	ralcraft	Shorthands from new geometry module
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
import streamlit as st
from streamlit import session_state as ss
import plotly.graph_objects as go
from shared.aa_layout import AA_LAYOUT
from plumb.geometry.maker import SHORTHANDS

PLUM = "#7a3a7a"
GREY = "#a89fae"
PICKED = "#e07b00"
AAS = sorted(AA_LAYOUT.keys())
OFFSETS = [-1, 0, 1]
RES_NAMES = {-1: "i-1", 0: "i", 1: "i+1"}

# Backbone of the tripeptide as (name, offset, x, y)
BACKBONE = [
    ("N", -1, 0.0, 0.0), ("CA", -1, 1.0, 0.6), ("C", -1, 2.0, 0.0), ("O", -1, 2.0, -0.9),
    ("N", 0, 3.0, 0.6), ("CA", 0, 4.0, 0.0), ("C", 0, 5.0, 0.6), ("O", 0, 5.0, 1.5),
    ("N", 1, 6.0, 0.0), ("CA", 1, 7.0, 0.6), ("C", 1, 8.0, 0.0), ("O", 1, 8.0, -0.9),
]
BACKBONE_BONDS = [("N", "CA"), ("CA", "C"), ("C", "O")]
# Side chains hang up or down from CA, and lean left or right, so neighbours do not overlap.
# Proline always leans left so its ring closes back onto its own N.
SIDE_UP = {-1: 1, 0: -1, 1: 1}
SIDE_LEFT = {-1: 1, 0: -1, 1: -1}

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


def label(name, offset):
    if offset == 0:
        return name
    return f"{name}{offset:+d}"


def offset_of(lab):
    if lab.endswith("-1"):
        return -1
    if lab.endswith("+1"):
        return 1
    return 0


def tripeptide(aas):
    atoms = list(BACKBONE)
    bonds = [(label(a, o), label(b, o)) for o in OFFSETS for a, b in BACKBONE_BONDS]
    bonds += [("C-1", "N"), ("C", "N+1")]
    ca = {o: (x, y) for n, o, x, y in BACKBONE if n == "CA"}
    for o in OFFSETS:
        aa = aas[o]
        lean = 1 if aa == "PRO" else SIDE_LEFT[o]
        for n, x, y in AA_LAYOUT[aa]["atoms"]:
            atoms.append((n, o, ca[o][0] + x * lean, ca[o][1] + y * SIDE_UP[o]))
        bonds += [(label(a, o), label(b, o)) for a, b in AA_LAYOUT[aa]["bonds"]]
    return atoms, bonds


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
    # The library applies criteria on the last atom of an angle or dihedral to every atom,
    # so the amino acid is put on the first picked atom of each residue, never that last atom.
    aas = chosen_aas()
    n = len(ss.picked)
    out = []
    done = set()
    for i, p in enumerate(ss.picked):
        o = offset_of(p)
        if o not in done and not (n > 2 and i == n - 1):
            out.append(f"{p}[aa|{aas[o]}]")
            done.add(o)
        else:
            out.append(p)
    missing = set(offset_of(p) for p in ss.picked) - done
    return ":".join(out), missing


def figure(aas):
    atoms, bonds = tripeptide(aas)
    pos = {label(n, o): (x, y) for n, o, x, y in atoms}
    fig = go.Figure()
    for a, b in bonds:
        fig.add_trace(go.Scatter(
            x=[pos[a][0], pos[b][0]], y=[pos[a][1], pos[b][1]],
            mode="lines", line=dict(color="#cfc8d4", width=4), hoverinfo="skip", showlegend=False,
        ))
    if len(ss.picked) > 1:
        fig.add_trace(go.Scatter(
            x=[pos[p][0] for p in ss.picked], y=[pos[p][1] for p in ss.picked],
            mode="lines", line=dict(color=PICKED, width=3, dash="dot"), hoverinfo="skip", showlegend=False,
        ))
    labels = [label(n, o) for n, o, x, y in atoms]
    colours = []
    sizes = []
    places = []
    for lab, (n, o, x, y) in zip(labels, atoms):
        colours.append(PICKED if lab in ss.picked else (PLUM if o == 0 else GREY))
        sizes.append(26 if lab in ss.picked else 18)
        places.append("bottom center" if y < -0.5 else "top center")
    text = [f"{ss.picked.index(lab) + 1}·{lab}" if lab in ss.picked else lab for lab in labels]
    fig.add_trace(go.Scatter(
        x=[a[2] for a in atoms], y=[a[3] for a in atoms],
        mode="markers+text", text=text, textposition=places, textfont=dict(size=11), customdata=labels,
        marker=dict(color=colours, size=sizes, line=dict(color="white", width=2)),
        hovertemplate="%{customdata}<extra></extra>", showlegend=False,
    ))
    xs = [a[2] for a in atoms]
    ys = [a[3] for a in atoms]
    y_lo = min(ys) - 0.9
    y_hi = max(ys) + 0.6
    fig.update_layout(
        height=int(70 * (y_hi - y_lo)) + 20, margin=dict(l=10, r=10, t=10, b=10), dragmode=False, clickmode="event+select",
        xaxis=dict(visible=False, range=[min(xs) - 0.6, max(xs) + 0.6], fixedrange=True),
        yaxis=dict(visible=False, range=[y_lo, y_hi], fixedrange=True, scaleanchor="x"),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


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
            figure(chosen_aas()), key=key, on_select=lambda: picked_changed(key), selection_mode="points",
            config={"displayModeBar": False}, width="stretch",
        )
    with cols[1]:
        n = len(ss.picked)
        m = measure()
        if n == 0:
            st.caption("Click 2 atoms for a distance, 3 for an angle or 4 for a dihedral.")
        else:
            if ss.pick_only:
                m, missing = restricted()
            else:
                m = SHORT_OF.get(m, m)
            st.code(m, language=None)
            name = NAMES.get(measure(), "")
            st.caption(KINDS[n] + (f": {name}" if name else ""))
            if ss.pick_only and len(missing) > 0:
                st.caption(f"Residue {', '.join(RES_NAMES[o] for o in sorted(missing))} is not restricted: its only atom is the last of the measure.")
        st.button("Add measure", on_click=on_add, args=(m,), disabled=n < 2, type="primary", width="stretch")
        st.button("Clear", on_click=clear, disabled=n == 0, width="stretch")
        st.caption("Side chain drawings from [PDBe](https://www.ebi.ac.uk/pdbe/) chemical components.")
