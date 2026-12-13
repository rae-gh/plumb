# 2026-12-13	ralcraft	PDF report pages drawn with matplotlib, Ramachandran first
# 2026-12-13	ralcraft	Sections chosen as All and/or Each; Engh & Huber histograms
# 2026-12-13	ralcraft	One page per section, as long as its structures need
# 2026-12-13	ralcraft	Correlation pages: All large, then Each three to a row
# 2026-12-13	ralcraft	Correlation plots square, All the same size as Each
# 2026-12-13	ralcraft	Contact map pages share the correlation grid
# 2026-12-13	ralcraft	Correlation axes can be text columns, e.g. aa, sorted and readable
# 2026-12-13	ralcraft	Element hues for contact maps, in the standard element colours
# 2026-12-13	ralcraft	Atom map pages: flat views, one row per structure
import io
from datetime import datetime, timezone
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import math
import numpy as np
import pandas as pd
import plotly.express as px
from matplotlib.lines import Line2D
from shared import config as cfg
from shared.geo_plotter import EH_2006_median, AA_COLOURS, with_elements, SEE_THROUGH
from plumb.structure import elements

A4 = (11.69, 8.27)
RAMA = ("C-1:N:CA:C", "N:CA:C:N+1")
RAMA_PANELS = [("Excluding PRO and GLY", "rama_all.png"), ("PRO", "rama_pro.png"), ("GLY", "rama_gly.png")]
RAMA_ROW_HEIGHT = 3.6
EH_ROW_HEIGHT = 2.6
HEADER_HEIGHT = 0.6
CORR_ROW_HEIGHT = 3.2
ATOM_ROW_HEIGHT = 3.6
ATOM_BASE = 2.2
REF_GREY = "#c8c8c8"
NO_MATCH_GREY = "#555555"
NO_VALUE = "no value"
NO_VALUE_COLOUR = "#bbbbbb"
EH_PANELS = ["Excluding PRO and GLY", "PRO", "GLY"]
PLUM = "#5b2a5e"


def make_report(structures, sections, stamp):
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        title_page(pdf, structures, sections, stamp)
        for name, df, opts in sections:
            if name == "Ramachandran":
                ramachandran_pages(pdf, df, opts)
            elif name.startswith("Engh & Huber"):
                engh_huber_pages(pdf, df, opts)
            elif name.startswith("Correlation"):
                grid_page(pdf, name, df, opts["x"], opts["y"], opts)
            elif name.startswith("Contact map"):
                contact_page(pdf, name, df, opts)
            elif name.startswith("Atom map"):
                atom_page(pdf, name, df, opts)
    return buf.getvalue()


def title_page(pdf, structures, sections, stamp):
    fig = plt.figure(figsize=A4)
    fig.text(0.08, 0.85, "PLUMB report", fontsize=28, color="#5b2a5e", weight="bold")
    fig.text(0.08, 0.79, datetime.now(timezone.utc).strftime("Made %Y-%m-%d %H:%M UTC"), fontsize=11)
    fig.text(0.08, 0.76, stamp, fontsize=9, color="grey")
    fig.text(0.08, 0.68, "Structures", fontsize=14, weight="bold")
    fig.text(0.08, 0.65, ", ".join(structures), fontsize=11, wrap=True, va="top")
    fig.text(0.08, 0.52, "Contents", fontsize=14, weight="bold")
    for i, (name, df, opts) in enumerate(sections):
        fig.text(0.08, 0.49 - i * 0.03, f"{i + 1}. {name}", fontsize=11)
    pdf.savefig(fig)
    plt.close(fig)


def structure_colours(df):
    order = sorted({str(v) for v in df["pdb_code"]})
    pal = px.colors.qualitative.Dark24
    return {v: pal[i % len(pal)] for i, v in enumerate(order)}


def ramachandran_pages(pdf, df, opts):
    df = df.dropna(subset=list(RAMA))
    colours = structure_colours(df)
    imgs = {f: plt.imread(cfg.STATIC + f) for _, f in RAMA_PANELS}
    rows = structure_sets(df, opts["show"])
    height = HEADER_HEIGHT + len(rows) * RAMA_ROW_HEIGHT
    fig, axes = plt.subplots(len(rows), 3, figsize=(A4[0], height), squeeze=False)
    fig.suptitle("Ramachandran", fontsize=16, color=PLUM, x=0.06, ha="left", y=1 - 0.25 / height)
    for r in range(len(rows)):
        for c, (panel, img) in enumerate(RAMA_PANELS):
            ax = axes[r][c]
            name, d = rows[r]
            d = panel_rows(d, panel)
            ax.imshow(imgs[img], extent=[-180, 180, -180, 180], alpha=0.35, aspect="equal")
            for pdb, g in d.groupby("pdb_code"):
                ax.scatter(g[RAMA[0]], g[RAMA[1]], s=14, alpha=0.85, color=colours[str(pdb)], label=str(pdb), edgecolors="white", linewidths=0.3)
            ax.set_xlim(-180, 180)
            ax.set_ylim(-180, 180)
            ax.set_xticks([-180, -90, 0, 90, 180])
            ax.set_yticks([-180, -90, 0, 90, 180])
            ax.tick_params(labelsize=7)
            ax.set_title(f"{name}, {panel} ({len(d.index)})", fontsize=9)
            if c == 0:
                ax.set_ylabel("psi", fontsize=8)
            ax.set_xlabel("phi", fontsize=8)
            if c == 2 and name == "All structures":
                ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def structure_sets(df, show):
    pdbs = sorted({str(v) for v in df["pdb_code"]})
    sets = [("All structures", df)] if "All" in show and len(pdbs) > 1 else []
    if "Each" in show or len(sets) == 0:
        sets += [(p, df[df.pdb_code == p]) for p in pdbs]
    return sets


def engh_huber_pages(pdf, df, opts):
    geo = opts["measure"]
    df = df.dropna(subset=[geo])
    colours = structure_colours(df)
    ideals = EH_2006_median.get(geo, (0, 0, 0))
    rows = structure_sets(df, opts["show"])
    height = HEADER_HEIGHT + len(rows) * EH_ROW_HEIGHT
    fig, axes = plt.subplots(len(rows), 3, figsize=(A4[0], height), squeeze=False)
    fig.suptitle(f"Engh & Huber: {geo}", fontsize=16, color=PLUM, x=0.06, ha="left", y=1 - 0.25 / height)
    for r in range(len(rows)):
        for c, panel in enumerate(EH_PANELS):
            ax = axes[r][c]
            name, d = rows[r]
            d = panel_rows(d, panel)
            ax.set_title(f"{name}, {panel} ({len(d.index)})", fontsize=9)
            ax.tick_params(labelsize=7)
            if len(d.index) == 0:
                continue
            bins = np.histogram_bin_edges(d[geo], bins=30)
            groups = list(d.groupby("pdb_code"))
            for pdb, g in groups:
                ax.hist(g[geo], bins=bins, alpha=0.6 if len(groups) > 1 else 1, color=colours[str(pdb)], label=str(pdb), edgecolor="white", linewidth=0.3)
            if len(groups) == 1:
                for q, style in [(0.5, "--"), (0.25, ":"), (0.75, ":")]:
                    ax.axvline(np.quantile(d[geo], q), color="gold", linestyle=style, linewidth=1.2)
            if ideals[c] != 0:
                ax.axvline(ideals[c], color="crimson", linestyle="--", linewidth=1.2, label="E&H")
            ax.set_xlabel(geo, fontsize=8)
            if c == 2 and name == "All structures":
                ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    fig.text(0.06, 0.15 / height, "Red dashed: Engh & Huber (2006) ideal. Gold: median (dashed) and quartiles (dotted) of one structure.", fontsize=7, color="grey")
    fig.tight_layout(rect=(0, 0.35 / height, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def panel_rows(df, panel):
    if panel == "PRO":
        return df[df.aa == "PRO"]
    if panel == "GLY":
        return df[df.aa == "GLY"]
    return df[~df.aa.isin(["PRO", "GLY"])]


def hue_values(df, hue):
    if pd.api.types.is_numeric_dtype(df[hue]):
        return df[hue]
    return pd.Series([NO_VALUE if pd.isna(v) else str(v) for v in df[hue]], index=df.index)


def hue_colours(df, hue):
    if pd.api.types.is_numeric_dtype(df[hue]):
        return None
    if hue == "pdb_code":
        return structure_colours(df)
    if hue in ["element", "element_from"]:
        colours = {e: elements.colour(e) for e in set(hue_values(df, hue))}
        colours[NO_VALUE] = NO_VALUE_COLOUR
        return colours
    values = sorted(set(hue_values(df, hue)) - {NO_VALUE})
    if hue == "aa":
        pal = px.colors.qualitative.Dark24
        colours = {v: AA_COLOURS.get(v, pal[i % len(pal)]) for i, v in enumerate(values)}
    else:
        pal = px.colors.qualitative.Dark24
        colours = {v: pal[i % len(pal)] for i, v in enumerate(values)}
    colours[NO_VALUE] = NO_VALUE_COLOUR
    return colours


def contact_page(pdf, title, df, opts):
    geo = opts["measure"]
    df = with_elements(df, f"info_{geo}")
    df = df.rename(columns={geo: "distance", f"rid2_{geo}": "contact residue", f"bf_{geo}": "bf_distance"})
    grid_page(pdf, title, df, "rid", "contact residue", opts, contact=True)


def grid_page(pdf, title, df, x, y, opts, contact=False):
    df = df.dropna(subset=[x, y])
    pdbs = sorted({str(v) for v in df["pdb_code"]})
    blocks = []
    if "All" in opts["show"] and len(pdbs) > 1:
        blocks.append(("All", [("All structures", df)], opts["hue_all"]))
    if "Each" in opts["show"] or len(blocks) == 0:
        blocks.append(("Each", [(p, df[df.pdb_code == p]) for p in pdbs], opts["hue_each"]))
    nrows = sum(1 if kind == "All" else math.ceil(len(sets) / 3) for kind, sets, hue in blocks)
    height = HEADER_HEIGHT + nrows * CORR_ROW_HEIGHT
    fig = plt.figure(figsize=(A4[0], height))
    gs = fig.add_gridspec(nrows, 3)
    fig.suptitle(title, fontsize=16, color=PLUM, x=0.06, ha="left", y=1 - 0.25 / height)
    xlim = padded(df[x])
    ylim = padded(df[y])
    # text columns are placed at sorted positions, the same in every plot
    cats = {}
    for col in (x, y):
        if not pd.api.types.is_numeric_dtype(df[col]):
            cats[col] = sorted({str(v) for v in df[col]})
            pos = {v: i for i, v in enumerate(cats[col])}
            df = df.assign(**{col: [pos[str(v)] for v in df[col]]})
    xlim = (-0.7, len(cats[x]) - 0.3) if x in cats else xlim
    ylim = (-0.7, len(cats[y]) - 0.3) if y in cats else ylim
    marker = dict(s=5, marker="s") if contact else dict(s=12)
    r = 0
    for kind, sets, hue in blocks:
        hue = hue if hue in df.columns else "pdb_code"
        colours = hue_colours(df, hue)
        norm = None if colours is not None else matplotlib.colors.Normalize(df[hue].min(), df[hue].max())
        first = None
        for i, (name, d) in enumerate(sets):
            ax = fig.add_subplot(gs[r, 0]) if kind == "All" else fig.add_subplot(gs[r + i // 3, i % 3])
            ax.set_box_aspect(1)
            first = first or ax
            if i == min(2, len(sets) - 1):
                right = ax
            vals = hue_values(d, hue)
            if colours is not None:
                ax.scatter(d[x], d[y], alpha=0.8, c=[colours[v] for v in vals], edgecolors="white", linewidths=0.3, **marker)
            else:
                ax.scatter(d[x], d[y], alpha=0.8, c=vals, cmap="viridis", norm=norm, edgecolors="white", linewidths=0.3, **marker)
            if contact:
                xlim, ylim = contact_limits(d, x, y)
            ax.set_xlim(xlim)
            ax.set_ylim(ylim)
            if x in cats:
                ax.set_xticks(range(len(cats[x])), cats[x], rotation=90, fontsize=6)
            if y in cats:
                ax.set_yticks(range(len(cats[y])), cats[y], fontsize=6)
            ax.tick_params(labelsize=7)
            ax.set_xlabel("residue" if contact else x, fontsize=8)
            ax.set_ylabel(y, fontsize=8)
            ax.set_title(f"{name} ({len(d.index)}), hue {hue}", fontsize=9)
        if colours is not None:
            shown = [v for v in colours if v in set(hue_values(df, hue))]
            handles = [Line2D([], [], marker="o", linestyle="", color=colours[v], label=v) for v in shown]
            if kind == "All":
                where = fig.add_subplot(gs[r, 1])
                where.axis("off")
                where.legend(handles=handles, fontsize=7, loc="center left", frameon=False, ncol=2 if len(handles) > 12 else 1)
            else:
                right.legend(handles=handles, fontsize=7, loc="upper left", bbox_to_anchor=(1.02, 1), frameon=False, ncol=2 if len(handles) > 12 else 1)
        else:
            fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap="viridis"), ax=right, label=hue)
        r += 1 if kind == "All" else math.ceil(len(sets) / 3)
    fig.tight_layout(rect=(0, 0, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def contact_limits(d, x, y):
    lo = min(d[x].min(), d[y].min()) - 0.5
    hi = max(d[x].max(), d[y].max()) + 0.5
    return (lo, hi), (hi, lo)


def padded(values):
    if not pd.api.types.is_numeric_dtype(values):
        return None
    lo, hi = float(values.min()), float(values.max())
    pad = (hi - lo) * 0.05 or 1
    return lo - pad, hi + pad


def atom_page(pdf, title, df, opts):
    views, ref = opts["views"], opts.get("ref")
    pdbs = list(dict.fromkeys(str(v) for v in df["pdb_code"]))
    blocks = []
    if "All" in opts["show"] and len(pdbs) > 1:
        blocks.append(("All structures", df, opts["hue_all"]))
    if "Each" in opts["show"] or len(blocks) == 0:
        blocks += [(p, df[df.pdb_code == p], opts["hue_each"]) for p in pdbs]
    height = HEADER_HEIGHT + len(blocks) * ATOM_ROW_HEIGHT
    fig, axes = plt.subplots(len(blocks), len(views), figsize=(A4[0], height), squeeze=False)
    fig.suptitle(title, fontsize=16, color=PLUM, x=0.06, ha="left", y=1 - 0.25 / height)
    limits = {a: padded(df[a]) for a in "xyz"}
    for r, (name, d, hue) in enumerate(blocks):
        hue = hue if hue in d.columns else "element"
        colours = hue_colours(df, hue)
        norm = None if colours is not None else matplotlib.colors.Normalize(df[hue].min(), df[hue].max())
        for c, view in enumerate(views):
            ax = axes[r][c]
            a, b = view[0], view[1]
            draw_atoms(ax, d, a, b, hue, colours, norm, ref)
            ax.set_xlim(limits[a])
            ax.set_ylim(limits[b])
            ax.set_aspect("equal", adjustable="box")
            ax.tick_params(labelsize=7)
            ax.set_xlabel(f"{a} (Å)", fontsize=8)
            ax.set_ylabel(f"{b} (Å)", fontsize=8)
            ax.set_title(f"{name}, {view}, hue {hue}", fontsize=9)
        last = axes[r][len(views) - 1]
        if colours is not None:
            shown = [v for v in colours if v in set(hue_values(d, hue))]
            handles = [Line2D([], [], marker="o", linestyle="", color=colours[v], label=v) for v in shown]
            last.legend(handles=handles, fontsize=7, loc="upper left", bbox_to_anchor=(1.02, 1), frameon=False, ncol=2 if len(handles) > 12 else 1)
        else:
            fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap="viridis"), ax=last, label=hue)
    fig.tight_layout(rect=(0, 0, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def draw_atoms(ax, d, a, b, hue, colours, norm, ref):
    if colours is not None:
        vals = hue_values(d, hue)
        # see-through elements first, so solid ones such as S and metals sit on top
        for v in sorted(colours, key=lambda v: hue == "element" and v.upper() not in SEE_THROUGH):
            g = d[vals == v]
            if len(g.index) == 0:
                continue
            size = elements.size(v, base=ATOM_BASE) if hue == "element" and v != NO_VALUE else ATOM_BASE
            alpha = 0.5 if hue != "element" or v.upper() in SEE_THROUGH else 1
            ax.scatter(g[a], g[b], s=size ** 2, c=colours[v], alpha=alpha, linewidths=0)
        return
    # numbers: for a distance to the reference, the reference and atoms with no value are grey
    if ref is not None and hue in ["ca_dist", "atom_dist"]:
        is_ref = d["pdb_code"] == ref
        ax.scatter(d[is_ref][a], d[is_ref][b], s=ATOM_BASE ** 2, c=REF_GREY, alpha=0.3, linewidths=0)
        d = d[~is_ref]
    none = d[hue].isna()
    ax.scatter(d[none][a], d[none][b], s=ATOM_BASE ** 2, c=NO_MATCH_GREY, alpha=0.5, linewidths=0)
    d = d[~none]
    ax.scatter(d[a], d[b], s=ATOM_BASE ** 2, c=d[hue], cmap="viridis", norm=norm, alpha=0.6, linewidths=0)
