# 2026-12-12	ralcraft	Projection page placeholder, same chosen structures
# 2026-12-12	ralcraft	Whole-map maximum projection onto a grid face, atoms over it
# 2026-12-12	ralcraft	Atoms coloured by element, not wrapped into the cell; cell edge drawn
# 2026-12-12	ralcraft	Atoms coloured by chain or amino acid too
# 2026-12-12	ralcraft	Atoms coloured by B-factor; density opacity slider
# 2026-12-12	ralcraft	Element colours and sizes from plumb.structure.elements (carbon black)
# 2026-12-12	ralcraft	Legend text larger
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit import session_state as ss
from shared import header as hd
from shared import maps
from plumb.density import mapplothelp as mph
from plumb.space import vectorthree as v3
from plumb.structure import elements

FACES = {"xy": (0, 1), "yz": (1, 2), "zx": (0, 2)}
HEIGHT = 700
HUE_KEY = {
    "Element": lambda chain, r, a: a.atom_type.upper(),
    "Chain": lambda chain, r, a: chain,
    "Amino acid": lambda chain, r, a: r.amino_acid,
    "B-factor": lambda chain, r, a: "atoms",
    "One colour": lambda chain, r, a: "atoms",
}


def atom_points(pobj, mf, face, hue):
    rows, cols = FACES[face]
    groups = {}
    for chain, rs in pobj.chains.items():
        for r in rs.values():
            for a in r.atoms.values():
                crs = mf.get_crs(v3.VectorThree(a.x, a.y, a.z))
                g = [crs.A, crs.B, crs.C]
                key = HUE_KEY[hue](chain, r, a)
                x, y, text, bf = groups.setdefault(key, ([], [], [], []))
                x.append(g[cols])
                y.append(g[rows])
                bf.append(float(a.bfactor))
                text.append(f"{chain} {r.amino_acid} {r.label} {a.atom_name} B={float(a.bfactor):.1f}")
    if hue == "B-factor":
        x, y, text, bf = groups["atoms"]
        marker = dict(color=bf, colorscale="Plasma", size=5, line=dict(color="black", width=0.5), colorbar=dict(title="B", x=1.12))
        return [go.Scatter(x=x, y=y, mode="markers", text=text, hovertemplate="%{text}<extra></extra>", marker=marker, showlegend=False)]
    palette = px.colors.qualitative.Alphabet if hue == "Amino acid" else px.colors.qualitative.Plotly
    traces = []
    for i, key in enumerate(sorted(groups, key=lambda k: (k == "H", k))):
        x, y, text, bf = groups[key]
        size = 5
        if hue == "Element":
            colour = elements.colour(key)
            size = elements.size(key, base=5)
        elif hue == "One colour":
            colour = "yellow"
        else:
            colour = palette[i % len(palette)]
        traces.append(go.Scatter(x=x, y=y, mode="markers", name=key, text=text, hovertemplate="%{text}<extra></extra>", marker=dict(color=colour, size=size, line=dict(color="black", width=0.5)), showlegend=hue != "One colour"))
    return traces


def cell_edge(shape):
    return go.Scatter(x=[-0.5, shape[1] - 0.5, shape[1] - 0.5, -0.5, -0.5], y=[-0.5, -0.5, shape[0] - 0.5, shape[0] - 0.5, -0.5], mode="lines", line=dict(color="black", width=1, dash="dot"), hoverinfo="skip", showlegend=False)


# PAGE ###############################################
hd.header("Projection")
cols = st.columns([1, 1, 1, 1, 1])
code = cols[0].selectbox("Structure", ss.structures)
face = cols[1].selectbox("Project onto", list(FACES), help="The map's own grid axes, not directions in the molecule")
cap = cols[2].slider("Colour cap (σ)", min_value=0.1, max_value=10.0, value=3.0, step=0.1, help="Density above this many σ above the map's mean is drawn at full colour")
opacity = cols[3].slider("Density opacity", min_value=0.0, max_value=1.0, value=1.0, step=0.05)
hue = cols[4].selectbox("Atoms", list(HUE_KEY) + ["Hide"])
paths = maps.density_status(code)
if paths is not None:
    facts = ss.loaded[code][0]
    with st.spinner("Projecting...", show_time=True):
        mf = maps.map_functions(code, paths["map"], paths["cif"], "nearest")
        vals = np.asarray(mf.get_map_projection(face))
        fig = mph.MapPlotHelp("FIG").make_plot_slice_2d(vals, plot_type="heatmap", points=[], title="", hue="GBR", max_value=facts["mean"] + cap * facts["rms"], plotwidth=500)
        fig.update_traces(opacity=opacity, selector=dict(type="heatmap"))
        fig.add_trace(cell_edge(vals.shape))
        if hue != "Hide":
            for trace in atom_points(maps.structure(code, paths["cif"]), mf, face, hue):
                fig.add_trace(trace)
        fig.update_layout(legend=dict(title=hue, itemsizing="constant", font=dict(size=14)))
        fig.update_layout(width=None, height=HEIGHT)
        fig.update_yaxes(scaleanchor="x", scaleratio=1, constrain="domain", constraintoward="top")
        fig.update_xaxes(constrain="domain", constraintoward="left")
    st.caption(f"{code} {paths['map_name']} ({paths['method']}): the highest density along the third grid axis, over the whole map ({vals.shape[0]} × {vals.shape[1]} grid points), colour capped at {cap} σ. "
               "The axes are the map's grid axes. The dotted line is the edge of the map; atoms are drawn where they are, so some may lie outside it. An X-ray map covers one unit cell, so symmetry copies and molecules cut by the cell edge can overlap.")
    cols = st.columns([3, 2])
    cols[0].plotly_chart(fig, width="stretch")
