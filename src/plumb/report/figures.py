# 2026-12-13	ralcraft	Plotly figures for each report type, no Streamlit
# 2026-12-13	ralcraft	Highlighted rows coloured, the rest grey behind
# 2026-12-13	ralcraft	Ramachandran: residues not highlighted are cream
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
from plumb.structure import elements
from plumb.report import colours as cl
from plumb.report import highlight as hl
from plumb.report.data import RAMA, EH_2006_median, structure_sets, panel_rows, info_part

STATIC = Path(__file__).parent / "static"
RAMA_PANELS = [("Excluding PRO and GLY", "rama_all.png"), ("PRO", "rama_pro.png"), ("GLY", "rama_gly.png")]
EH_PANELS = ["Excluding PRO and GLY", "PRO", "GLY"]
SIZE = 500
CORR_HEIGHT = 700
CONTACT_HEIGHT = 900
TICK_EVERY = 5
ATOM_SIZE = 6
ATOM_SIZE_3D = 3


def section_figures(sections):
    # [(section title, [(figure title, figure), ...]), ...]
    out = []
    for title, kind, df, opts in sections:
        out.append((title, FIGURES[kind](df, opts)))
    return out


def residue_label(df):
    lab = df["aa"].astype(str) + " " + df["rid"].astype(int).astype(str)
    if "icode" in df.columns:
        lab = lab + df["icode"].fillna("").astype(str)
    if "chain" in df.columns:
        lab = lab + " chain " + df["chain"].astype(str)
    return df["pdb_code"].astype(str) + " " + lab


def coloured(d, df_all, x, y, hue, title, opacity=0.7, scatter=px.scatter, rest_style="grey", **kw):
    # text hues get fixed colours from the whole table, with "none" pale grey underneath; numbers a colour scale
    # rows not highlighted are grey behind, and number hues are scaled to the highlighted rows
    colours = cl.hue_colours(df_all, hue)
    d, rest = hl.split(d)
    d = d.assign(residue=residue_label(d))
    if colours is None:
        fig = scatter(d, x=x, y=y, color=hue, title=title, opacity=opacity, color_continuous_scale=cl.SEQUENTIAL, hover_name="residue", **kw)
    else:
        d = d.assign(**{hue: cl.hue_values(d, hue)})
        order = [v for v in cl.hue_order(colours) if v in set(d[hue])]
        fig = scatter(d, x=x, y=y, color=hue, title=title, opacity=opacity, color_discrete_map=colours, category_orders={hue: order}, hover_name="residue", **kw)
        for t in fig.data:
            if t.name == cl.BLANK:
                t.marker.opacity = cl.BLANK_OPACITY
    return hl.grey(fig, rest, x, y, kw.get("z"), residue_label(rest), style=rest_style)


def ramachandran(df, opts):
    hue = opts["hue"] if opts["hue"] in df.columns else "pdb_code"
    imgs = {f: Image.open(STATIC / f) for _, f in RAMA_PANELS}
    figs = []
    for name, d in structure_sets(df, opts["show"]):
        for panel, img in RAMA_PANELS:
            p = panel_rows(d, panel)
            title = f"{name}, {panel} ({len(p.index)})"
            fig = coloured(p, df, RAMA[0], RAMA[1], hue, title, opacity=0.6, rest_style="cream")
            fig.update_layout(width=SIZE, height=SIZE, plot_bgcolor="white",
                              xaxis=dict(range=[-180, 180], zeroline=False, showgrid=False, title="phi", tickvals=[-180, -90, 0, 90, 180]),
                              yaxis=dict(range=[-180, 180], zeroline=False, showgrid=False, title="psi", tickvals=[-180, -90, 0, 90, 180], scaleanchor="x", scaleratio=1))
            fig.add_layout_image(dict(source=imgs[img], xref="x", yref="y", x=-180, y=180, sizex=360, sizey=360, sizing="stretch", opacity=0.35, layer="below"))
            figs.append((title, fig))
    return figs


def eh_bins(values, ideal, n=30):
    vals = list(values) + ([ideal] if ideal != 0 else [])
    lo, hi = min(vals), max(vals)
    if hi == lo:
        lo, hi = lo - 0.5, hi + 0.5
    size = (hi - lo) / n
    return dict(start=lo, end=hi + size, size=size), [lo - size, hi + 2 * size]


def engh_huber(df, opts):
    geo = opts["measure"]
    ideals = EH_2006_median.get(geo, (0, 0, 0))
    colours = cl.structure_colours(df)
    # every structure in a column shares the bins and range of the column, so they line up
    bins = {c: eh_bins(panel_rows(df, p)[geo], ideals[c]) for c, p in enumerate(EH_PANELS) if len(panel_rows(df, p).index) > 0}
    figs = []
    for name, d in structure_sets(df, opts["show"]):
        for c, panel in enumerate(EH_PANELS):
            p = panel_rows(d, panel)
            p, rest = hl.split(p)
            title = f"{name}, {panel} ({len(p.index)}{' highlighted' if len(rest.index) > 0 else ''})"
            if len(p.index) + len(rest.index) == 0:
                continue
            groups = sorted({str(v) for v in p["pdb_code"]})
            fig = px.histogram(p.assign(pdb_code=p["pdb_code"].astype(str)), x=geo, color="pdb_code", title=title,
                               color_discrete_map=colours, category_orders={"pdb_code": groups}, opacity=0.6 if len(groups) > 1 else 1, barmode="overlay")
            fig.update_traces(xbins=bins[c][0], marker=dict(line=dict(width=0.3, color="white")))
            hl.grey_histogram(fig, rest, geo, bins[c][0])
            fig.update_xaxes(range=bins[c][1])
            if len(groups) == 1:
                for q, dash in [(0.5, "dash"), (0.25, "dot"), (0.75, "dot")]:
                    fig.add_vline(x=float(np.quantile(p[geo], q)), line_dash=dash, line_color="gold")
            if ideals[c] != 0:
                fig.add_vline(x=ideals[c], line_dash="dash", line_color="crimson", annotation_text="E&H", annotation_position="top")
            fig.update_layout(width=SIZE, height=SIZE * 0.7, plot_bgcolor="white")
            figs.append((title, fig))
    return figs


def hue_sets(df, opts):
    pdbs = sorted({str(v) for v in df["pdb_code"]})
    sets = []
    if "All" in opts["show"] and len(pdbs) > 1:
        sets.append(("All structures", df, opts["hue_all"]))
    if "Each" in opts["show"] or len(sets) == 0:
        sets += [(p, df[df.pdb_code.astype(str) == p], opts["hue_each"]) for p in pdbs]
    return sets


def correlation(df, opts):
    x, y = opts["x"], opts["y"]
    df = df.dropna(subset=[x, y])
    figs = []
    for name, d, hue in hue_sets(df, opts):
        hue = hue if hue in df.columns else "pdb_code"
        title = f"{name} ({len(d.index)}), hue {hue}"
        fig = coloured(d, df, x, y, hue, title)
        fig.update_layout(height=CORR_HEIGHT, plot_bgcolor="white")
        figs.append((title, fig))
    return figs


def contact(df, opts):
    df = df.dropna(subset=["rid", "contact residue"])
    figs = []
    for name, d, hue in hue_sets(df, opts):
        hue = hue if hue in df.columns else "distance"
        title = f"{name} ({len(d.index)}), hue {hue}"
        d = d.assign(atom1=d["info_distance"].map(lambda i: "|".join(info_part(i, 0))),
                     atom2=d["info_distance"].map(lambda i: "|".join(info_part(i, 1))))
        fig = coloured(d, df, "rid", "contact residue", hue, title, hover_data={"atom1": True, "atom2": True, "distance": ":.2f"})
        lo = int(min(d["rid"].min(), d["contact residue"].min()))
        hi = int(max(d["rid"].max(), d["contact residue"].max()))
        names = {}
        for rid, aa in zip(d["rid"], d["aa"]):
            names.setdefault(int(rid), aa)
        ticks = list(range(lo, hi + 1, TICK_EVERY))
        labels = [f"{names[t]} {t}" if t in names else str(t) for t in ticks]
        fig.update_traces(marker=dict(symbol="square"))
        fig.update_layout(height=CONTACT_HEIGHT, plot_bgcolor="white",
                          xaxis=dict(range=(lo - 0.5, hi + 0.5), side="top", title="residue", tickvals=ticks, ticktext=labels, tickangle=-90, showgrid=False),
                          yaxis=dict(range=(hi + 0.5, lo - 0.5), title="contact residue", tickvals=ticks, ticktext=labels, scaleanchor="x", scaleratio=1, showgrid=False))
        figs.append((title, fig))
    return figs


def atom_map(df, opts):
    ref = opts.get("ref")
    figs = []
    for name, d, hue in hue_sets(df, opts):
        hue = hue if hue in df.columns else "element"
        for view in opts["views"]:
            title = f"{name}, {view}, hue {hue}"
            figs.append((title, atom_fig(d, df, view, hue, ref, title)))
    return figs


def atom_fig(d, df_all, view, hue, ref, title):
    three = view == "3D"
    axes = dict(x="x", y="y", z="z") if three else dict(x=view[0], y=view[1])
    scatter = px.scatter_3d if three else px.scatter
    points = go.Scatter3d if three else go.Scattergl
    base = ATOM_SIZE_3D if three else ATOM_SIZE
    colours = cl.hue_colours(df_all, hue)
    if colours is not None:
        fig = coloured(d, df_all, axes["x"], axes["y"], hue, title, opacity=0.5, scatter=scatter, **({"z": "z"} if three else {}))
        if hue == "element":
            for t in fig.data:
                if t.name == hl.NAME:
                    continue
                t.marker.size = elements.size(t.name, base=base) if t.name != cl.NO_VALUE else base
                if t.name.upper() not in cl.SEE_THROUGH:
                    t.marker.opacity = 1
            fig.data = tuple(sorted(fig.data, key=lambda t: (t.name != hl.NAME, t.name.upper() not in cl.SEE_THROUGH)))
    else:
        # numbers: for a distance to the reference, the reference and atoms with no value are grey
        dist = ref is not None and hue in ["ca_dist", "atom_dist"]
        is_ref = (d["pdb_code"] == ref) if dist else pd.Series(False, index=d.index)
        none = d[hue].isna() & ~is_ref
        fig = coloured(d[~is_ref & ~none], df_all, axes["x"], axes["y"], hue, title, opacity=0.6, scatter=scatter, **({"z": "z"} if three else {}))
        for label, rows, colour, alpha in [(f"reference ({ref})", d[is_ref], cl.REF_GREY, 0.3), ("no value", d[none], cl.NO_MATCH_GREY, 0.5)]:
            if len(rows.index) > 0:
                fig.add_trace(points(**{k: rows[v] for k, v in axes.items()}, mode="markers", name=label, opacity=alpha, marker=dict(color=colour)))
        fig.update_layout(showlegend=True)
    fig.update_traces(marker=dict(line=dict(width=0)), selector=dict(mode="markers"))
    for t in fig.data:
        if t.marker.size is None:
            t.marker.size = base
    if three:
        fig.update_layout(scene=dict(aspectmode="data"), height=CORR_HEIGHT)
    else:
        fig.update_yaxes(scaleanchor="x", scaleratio=1)
        fig.update_layout(height=CORR_HEIGHT, plot_bgcolor="white", xaxis_title=f"{view[0]} (Å)", yaxis_title=f"{view[1]} (Å)")
    fig.update_layout(legend=dict(itemsizing="constant"))
    return fig


FIGURES = {"ramachandran": ramachandran, "engh_huber": engh_huber, "correlation": correlation, "contact": contact, "atom_map": atom_map}
