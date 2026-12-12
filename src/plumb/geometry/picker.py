# 2026-12-12	ralcraft	Residue drawing for clicking atoms, moved from PLUMB app; separate residues with dashed joins
# 2026-12-12	ralcraft	numbered=False leaves picked atoms unnumbered
# 2026-12-12	ralcraft	drawn= draws only some of the three residues
import plotly.graph_objects as go
from plumb.geometry.aa_layout import AA_LAYOUT

AAS = sorted(AA_LAYOUT.keys())
OFFSETS = [-1, 0, 1]
MAIN = "#7a3a7a"
OTHER = "#a89fae"
PICKED = "#e07b00"
BOND = "#cfc8d4"

# Backbone of the three residues as (name, offset, x, y)
BACKBONE = [
    ("N", -1, 0.0, 0.0), ("CA", -1, 1.0, 0.6), ("C", -1, 2.0, 0.0), ("O", -1, 2.0, -0.9),
    ("N", 0, 3.0, 0.6), ("CA", 0, 4.0, 0.0), ("C", 0, 5.0, 0.6), ("O", 0, 5.0, 1.5),
    ("N", 1, 6.0, 0.0), ("CA", 1, 7.0, 0.6), ("C", 1, 8.0, 0.0), ("O", 1, 8.0, -0.9),
]
BACKBONE_BONDS = [("N", "CA"), ("CA", "C"), ("C", "O")]
JOINS = [("C-1", "N"), ("C", "N+1")]
# Side chains hang up or down from CA, and lean left or right, so neighbours do not overlap.
# Proline always leans left so its ring closes back onto its own N.
SIDE_UP = {-1: 1, 0: -1, 1: 1}
SIDE_LEFT = {-1: 1, 0: -1, 1: -1}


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


def name_of(lab):
    if offset_of(lab) == 0:
        return lab
    return lab[:-2]


def residues(aas, joined=True, drawn=OFFSETS):
    atoms = [a for a in BACKBONE if a[1] in drawn]
    bonds = [(label(a, o), label(b, o)) for o in drawn for a, b in BACKBONE_BONDS]
    if joined:
        bonds += JOINS
    ca = {o: (x, y) for n, o, x, y in BACKBONE if n == "CA"}
    for o in drawn:
        aa = aas[o]
        lean = 1 if aa == "PRO" else SIDE_LEFT[o]
        for n, x, y in AA_LAYOUT[aa]["atoms"]:
            atoms.append((n, o, ca[o][0] + x * lean, ca[o][1] + y * SIDE_UP[o]))
        bonds += [(label(a, o), label(b, o)) for a, b in AA_LAYOUT[aa]["bonds"]]
    return atoms, bonds


def line(fig, pos, a, b, colour, width, dash=None):
    style = dict(color=colour, width=width)
    if dash:
        style["dash"] = dash
    fig.add_trace(go.Scatter(
        x=[pos[a][0], pos[b][0]], y=[pos[a][1], pos[b][1]],
        mode="lines", line=style, hoverinfo="skip", showlegend=False,
    ))


def figure(aas, picked, joined=True, titles=None, main=MAIN, other=OTHER, numbered=True, drawn=OFFSETS):
    atoms, bonds = residues(aas, joined, drawn)
    pos = {label(n, o): (x, y) for n, o, x, y in atoms}
    fig = go.Figure()
    for a, b in bonds:
        line(fig, pos, a, b, BOND, 4)
    if not joined:
        for a, b in JOINS:
            if a in pos and b in pos:
                line(fig, pos, a, b, BOND, 2, "dash")
    if len(picked) > 1:
        fig.add_trace(go.Scatter(
            x=[pos[p][0] for p in picked], y=[pos[p][1] for p in picked],
            mode="lines", line=dict(color=PICKED, width=3, dash="dot"), hoverinfo="skip", showlegend=False,
        ))
    labels = [label(n, o) for n, o, x, y in atoms]
    colours = []
    sizes = []
    places = []
    for lab, (n, o, x, y) in zip(labels, atoms):
        colours.append(PICKED if lab in picked else (main if o == 0 or not joined else other))
        sizes.append(26 if lab in picked else 18)
        places.append("bottom center" if y < -0.5 else "top center")
    shown = labels if joined else [name_of(lab) for lab in labels]
    text = [f"{picked.index(lab) + 1}·{s}" if lab in picked and numbered else s for lab, s in zip(labels, shown)]
    fig.add_trace(go.Scatter(
        x=[a[2] for a in atoms], y=[a[3] for a in atoms],
        mode="markers+text", text=text, textposition=places, textfont=dict(size=11), customdata=labels,
        marker=dict(color=colours, size=sizes, line=dict(color="white", width=2)),
        hovertemplate="%{customdata}<extra></extra>", showlegend=False,
    ))
    xs = [a[2] for a in atoms]
    ys = [a[3] for a in atoms]
    y_lo = min(ys) - 0.9
    y_hi = max(ys) + (1.2 if titles else 0.6)
    if titles:
        ca = {o: x for n, o, x, y in BACKBONE if n == "CA"}
        for o, t in zip(OFFSETS, titles):
            if o not in drawn:
                continue
            fig.add_annotation(x=ca[o], y=y_hi - 0.3, text=t, showarrow=False, font=dict(size=12, color=main))
    fig.update_layout(
        height=int(70 * (y_hi - y_lo)) + 20, margin=dict(l=10, r=10, t=10, b=10), dragmode=False, clickmode="event+select",
        xaxis=dict(visible=False, range=[min(xs) - 0.6, max(xs) + 0.6], fixedrange=True),
        yaxis=dict(visible=False, range=[y_lo, y_hi], fixedrange=True, scaleanchor="x"),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig
