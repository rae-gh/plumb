# 2026-12-13	ralcraft	PDF report pages with matplotlib, moved from the app's report_pdf
# 2026-12-13	ralcraft	Highlighted rows coloured, the rest grey behind
# 2026-12-13	ralcraft	Ramachandran: residues not highlighted are cream
# 2026-12-13	ralcraft	Cream smaller in the PDF too
# 2026-12-13	ralcraft	Cream faint outline in the PDF too
import io
import math
from datetime import datetime, timezone
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from plumb.structure import elements
from plumb.report import colours as cl
from plumb.report import highlight as hl
from plumb.report.data import RAMA, EH_2006_median, structure_sets, panel_rows

STATIC = Path(__file__).parent / "static"
A4 = (11.69, 8.27)
RAMA_PANELS = [("Excluding PRO and GLY", "rama_all.png"), ("PRO", "rama_pro.png"), ("GLY", "rama_gly.png")]
RAMA_ROW_HEIGHT = 3.6
EH_ROW_HEIGHT = 2.6
HEADER_HEIGHT = 0.6
CORR_ROW_HEIGHT = 3.2
ATOM_ROW_HEIGHT = 3.6
ATOM_BASE = 2.2
EH_PANELS = ["Excluding PRO and GLY", "PRO", "GLY"]


def make_pdf(structures, sections, stamp, path=None):
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        title_page(pdf, structures, sections, stamp)
        for title, kind, df, opts in sections:
            if kind == "ramachandran":
                ramachandran_pages(pdf, df, opts)
            elif kind == "engh_huber":
                engh_huber_pages(pdf, df, opts)
            elif kind == "correlation":
                grid_page(pdf, title, df, opts["x"], opts["y"], opts)
            elif kind == "contact":
                grid_page(pdf, title, df, "rid", "contact residue", opts, contact=True)
            elif kind == "atom_map":
                atom_page(pdf, title, df, opts)
    if path is not None:
        Path(path).write_bytes(buf.getvalue())
    return buf.getvalue()


def title_page(pdf, structures, sections, stamp):
    fig = plt.figure(figsize=A4)
    fig.text(0.08, 0.85, "PLUMB report", fontsize=28, color=cl.PLUM, weight="bold")
    fig.text(0.08, 0.79, datetime.now(timezone.utc).strftime("Made %Y-%m-%d %H:%M UTC"), fontsize=11)
    fig.text(0.08, 0.76, stamp, fontsize=9, color="grey")
    fig.text(0.08, 0.68, "Structures", fontsize=14, weight="bold")
    fig.text(0.08, 0.65, ", ".join(structures), fontsize=11, wrap=True, va="top")
    fig.text(0.08, 0.52, "Contents", fontsize=14, weight="bold")
    for i, (title, kind, df, opts) in enumerate(sections):
        fig.text(0.08, 0.49 - i * 0.03, f"{i + 1}. {title}", fontsize=11)
    pdf.savefig(fig)
    plt.close(fig)


def page_title(fig, title, height):
    fig.suptitle(title, fontsize=16, color=cl.PLUM, x=0.06, ha="left", y=1 - 0.25 / height)


def ramachandran_pages(pdf, df, opts):
    hue = opts["hue"] if opts["hue"] in df.columns else "pdb_code"
    colours = cl.hue_colours(df, hue)
    norm = None if colours is not None else matplotlib.colors.Normalize(hl.shown(df)[hue].min(), hl.shown(df)[hue].max())
    imgs = {f: plt.imread(STATIC / f) for _, f in RAMA_PANELS}
    rows = structure_sets(df, opts["show"])
    height = HEADER_HEIGHT + len(rows) * RAMA_ROW_HEIGHT
    fig, axes = plt.subplots(len(rows), 3, figsize=(A4[0], height), squeeze=False)
    page_title(fig, "Ramachandran", height)
    for r in range(len(rows)):
        for c, (panel, img) in enumerate(RAMA_PANELS):
            ax = axes[r][c]
            name, d = rows[r]
            d = panel_rows(d, panel)
            ax.imshow(imgs[img], extent=[-180, 180, -180, 180], alpha=0.35, aspect="equal")
            scatter(ax, d, RAMA[0], RAMA[1], hue, colours, norm, dict(s=14), alpha=0.85, rest_style="cream")
            ax.set_xlim(-180, 180)
            ax.set_ylim(-180, 180)
            ax.set_xticks([-180, -90, 0, 90, 180])
            ax.set_yticks([-180, -90, 0, 90, 180])
            ax.tick_params(labelsize=7)
            ax.set_title(f"{name}, {panel} ({len(d.index)})", fontsize=9)
            if c == 0:
                ax.set_ylabel("psi", fontsize=8)
            ax.set_xlabel("phi", fontsize=8)
        if r == 0:
            key(fig, axes[r][2], df, hue, colours, norm)
    fig.tight_layout(rect=(0, 0, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def engh_huber_pages(pdf, df, opts):
    geo = opts["measure"]
    colours = cl.structure_colours(df)
    ideals = EH_2006_median.get(geo, (0, 0, 0))
    rows = structure_sets(df, opts["show"])
    height = HEADER_HEIGHT + len(rows) * EH_ROW_HEIGHT
    fig, axes = plt.subplots(len(rows), 3, figsize=(A4[0], height), squeeze=False)
    page_title(fig, f"Engh & Huber: {geo}", height)
    # every structure in a column shares the bins and range of the column, so they line up
    col_bins = {}
    for c, panel in enumerate(EH_PANELS):
        vals = list(panel_rows(df, panel)[geo]) + ([ideals[c]] if ideals[c] != 0 else [])
        if len(vals) > 0:
            lo, hi = min(vals), max(vals)
            if hi == lo:
                lo, hi = lo - 0.5, hi + 0.5
            col_bins[c] = np.linspace(lo, hi, 31)
    for r in range(len(rows)):
        for c, panel in enumerate(EH_PANELS):
            ax = axes[r][c]
            name, d = rows[r]
            d, rest = hl.split(panel_rows(d, panel))
            ax.set_title(f"{name}, {panel} ({len(d.index)}{' highlighted' if len(rest.index) > 0 else ''})", fontsize=9)
            ax.tick_params(labelsize=7)
            if len(d.index) + len(rest.index) == 0:
                continue
            bins = col_bins[c]
            step = bins[1] - bins[0]
            ax.set_xlim(bins[0] - step, bins[-1] + step)
            if len(rest.index) > 0:
                ax.hist(rest[geo], bins=bins, alpha=0.5, color=hl.GREY, label=hl.NAME, edgecolor="white", linewidth=0.3)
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


def scatter(ax, d, x, y, hue, colours, norm, marker, alpha=0.8, rest_style="grey"):
    d, rest = hl.split(d)
    colour, opacity, size, edge = hl.STYLES[rest_style]
    small = dict(marker, s=marker["s"] * size ** 2) if "s" in marker else marker
    edgecolor = tuple(c / 255 for c in edge[:3]) + (edge[3],) if edge else "none"
    ax.scatter(rest[x], rest[y], alpha=opacity, c=colour, edgecolors=[edgecolor] if edge else "none", linewidths=hl.OUTLINE_WIDTH if edge else 0, **small)
    vals = cl.hue_values(d, hue)
    if colours is None:
        ax.scatter(d[x], d[y], alpha=alpha, c=vals, cmap=cl.SEQUENTIAL, norm=norm, edgecolors="white", linewidths=0.3, **marker)
        return
    blank = vals == cl.BLANK
    ax.scatter(d[x][blank], d[y][blank], alpha=cl.BLANK_OPACITY, c=cl.BLANK_GREY, linewidths=0, **marker)
    ax.scatter(d[x][~blank], d[y][~blank], alpha=alpha, c=[colours[v] for v in vals[~blank]], edgecolors="white", linewidths=0.3, **marker)


def key(fig, ax, df, hue, colours, norm, where=None):
    # a legend for text hues, beside the axis or in its own space; a colour bar for numbers
    if colours is None:
        fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cl.SEQUENTIAL), ax=ax, label=hue)
        return
    present = set(cl.hue_values(hl.shown(df), hue))
    handles = [Line2D([], [], marker="o", linestyle="", color=colours[v], label=v) for v in cl.hue_order(colours) if v in present]
    ncol = 2 if len(handles) > 12 else 1
    if where is not None:
        where.axis("off")
        where.legend(handles=handles, fontsize=7, loc="center left", frameon=False, ncol=ncol)
    else:
        ax.legend(handles=handles, fontsize=7, loc="upper left", bbox_to_anchor=(1.02, 1), frameon=False, ncol=ncol)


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
    page_title(fig, title, height)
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
        colours = cl.hue_colours(df, hue)
        norm = None if colours is not None else matplotlib.colors.Normalize(hl.shown(df)[hue].min(), hl.shown(df)[hue].max())
        for i, (name, d) in enumerate(sets):
            ax = fig.add_subplot(gs[r, 0]) if kind == "All" else fig.add_subplot(gs[r + i // 3, i % 3])
            ax.set_box_aspect(1)
            if i == min(2, len(sets) - 1):
                right = ax
            scatter(ax, d, x, y, hue, colours, norm, marker)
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
        where = fig.add_subplot(gs[r, 1]) if kind == "All" and colours is not None else None
        key(fig, right, df, hue, colours, norm, where)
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
    views, ref = [v for v in opts["views"] if v != "3D"], opts.get("ref")
    pdbs = list(dict.fromkeys(str(v) for v in df["pdb_code"]))
    blocks = []
    if "All" in opts["show"] and len(pdbs) > 1:
        blocks.append(("All structures", df, opts["hue_all"]))
    if "Each" in opts["show"] or len(blocks) == 0:
        blocks += [(p, df[df.pdb_code == p], opts["hue_each"]) for p in pdbs]
    height = HEADER_HEIGHT + len(blocks) * ATOM_ROW_HEIGHT
    fig, axes = plt.subplots(len(blocks), len(views), figsize=(A4[0], height), squeeze=False)
    page_title(fig, title, height)
    limits = {a: padded(df[a]) for a in "xyz"}
    for r, (name, d, hue) in enumerate(blocks):
        hue = hue if hue in d.columns else "element"
        colours = cl.hue_colours(df, hue)
        norm = None if colours is not None else matplotlib.colors.Normalize(hl.shown(df)[hue].min(), hl.shown(df)[hue].max())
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
        key(fig, axes[r][len(views) - 1], d, hue, colours, norm)
    fig.tight_layout(rect=(0, 0, 1, 1 - HEADER_HEIGHT / height))
    pdf.savefig(fig)
    plt.close(fig)


def draw_atoms(ax, d, a, b, hue, colours, norm, ref):
    d, rest = hl.split(d)
    ax.scatter(rest[a], rest[b], s=ATOM_BASE ** 2, c=hl.GREY, alpha=hl.OPACITY, linewidths=0)
    if colours is not None:
        vals = cl.hue_values(d, hue)
        # see-through elements first, so solid ones such as S and metals sit on top
        for v in sorted(colours, key=lambda v: hue == "element" and v.upper() not in cl.SEE_THROUGH):
            g = d[vals == v]
            if len(g.index) == 0:
                continue
            size = elements.size(v, base=ATOM_BASE) if hue == "element" and v != cl.NO_VALUE else ATOM_BASE
            alpha = 0.5 if hue != "element" or v.upper() in cl.SEE_THROUGH else 1
            ax.scatter(g[a], g[b], s=size ** 2, c=colours[v], alpha=alpha, linewidths=0)
        return
    # numbers: for a distance to the reference, the reference and atoms with no value are grey
    if ref is not None and hue in ["ca_dist", "atom_dist"]:
        is_ref = d["pdb_code"] == ref
        ax.scatter(d[is_ref][a], d[is_ref][b], s=ATOM_BASE ** 2, c=cl.REF_GREY, alpha=0.3, linewidths=0)
        d = d[~is_ref]
    none = d[hue].isna()
    ax.scatter(d[none][a], d[none][b], s=ATOM_BASE ** 2, c=cl.NO_MATCH_GREY, alpha=0.5, linewidths=0)
    d = d[~none]
    ax.scatter(d[a], d[b], s=ATOM_BASE ** 2, c=d[hue], cmap=cl.SEQUENTIAL, norm=norm, alpha=0.6, linewidths=0)
