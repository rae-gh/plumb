# 2026-12-13	ralcraft	Highlight residues: the rest drawn grey and see-through behind
# 2026-12-13	ralcraft	Cream style for the rest on Ramachandran plots
# 2026-12-13	ralcraft	Cream more see-through, no edge
# 2026-12-13	ralcraft	Rest drawn as SVG unless plotly chose WebGL
# 2026-12-13	ralcraft	Cream smaller, more see-through, no outline
# 2026-12-13	ralcraft	Cream back to 0.6, with a faint outline
import re
import plotly.graph_objects as go

NAME = "not highlighted"
GREY = "#d0d0d0"
OPACITY = 0.25
# colour, opacity, size (times the usual) and outline; on a background that is already grey (the Ramachandran plots) the rest are cream
STYLES = {"grey": (GREY, OPACITY, 1, None), "cream": ("#f6e7b9", 0.6, 0.7, (180, 154, 90, 0.6))}
OUTLINE_WIDTH = 0.5
PLOTLY_SIZE = 6
HOW = "Residue numbers and amino acids, separated by commas, e.g. 22, 30-35, A 12, CYS. A number with no chain is in every chain; insertion codes are ignored."


def parse(text):
    # "22, 30-35, A 12, A 40-45, CYS" -> amino acids and (chain or None, first, last) ranges
    aas, ranges = set(), []
    for item in str(text or "").split(","):
        parts = item.split()
        if len(parts) == 0:
            continue
        if len(parts) == 1 and len(parts[0]) == 3 and parts[0].isalpha():
            aas.add(parts[0].upper())
            continue
        m = re.fullmatch(r"(-?\d+)(?:-(-?\d+))?", parts[-1]) if len(parts) <= 2 else None
        if m is None:
            raise ValueError(f"highlight: cannot read '{item.strip()}'. {HOW}")
        lo = int(m.group(1))
        hi = int(m.group(2)) if m.group(2) else lo
        ranges.append((parts[0] if len(parts) == 2 else None, min(lo, hi), max(lo, hi)))
    return {"aas": aas, "ranges": ranges}


def is_empty(spec):
    return len(spec["aas"]) == 0 and len(spec["ranges"]) == 0


def matches(spec, chain, aa, rid):
    if str(aa).upper() in spec["aas"]:
        return True
    if rid is None or rid != rid:
        return False
    r = int(rid)
    return any((c is None or c == str(chain)) and lo <= r <= hi for c, lo, hi in spec["ranges"])


def partner_residue(info):
    # the contact's atom in "(chain|aa|rid|atom|no)(chain|aa|rid|atom|no)" as chain, aa
    parts = str(info).strip("()").split(")(")
    f = parts[1].split("|") if len(parts) > 1 else []
    return (f[0], f[1]) if len(f) >= 2 else ("", "")


def mark(df, text, partner=None):
    # adds a "highlighted" column; partner is (info column, residue column) for contacts, where either residue counts
    spec = parse(text)
    if df is None or is_empty(spec):
        return df
    chains = df["chain"] if "chain" in df.columns else [""] * len(df.index)
    hit = [matches(spec, c, a, r) for c, a, r in zip(chains, df["aa"], df["rid"])]
    if partner is not None:
        info, rid2 = partner
        others = [partner_residue(i) for i in df[info]]
        hit = [h or matches(spec, c, a, r) for h, (c, a), r in zip(hit, others, df[rid2])]
    return df.assign(highlighted=hit)


def split(df):
    # (highlighted rows, the rest); everything is highlighted when there is no highlight column
    if df is None or "highlighted" not in df.columns:
        return df, df.iloc[0:0] if df is not None else df
    h = df["highlighted"].astype(bool)
    return df[h], df[~h]


def shown(df):
    return split(df)[0]


def grey(fig, rest, x, y, z=None, hover=None, style="grey"):
    # the rows not highlighted, grey (or cream) and see-through, drawn first so they sit behind
    if rest is None or len(rest.index) == 0:
        return fig
    colour, opacity, size, edge = STYLES[style]
    marker = dict(color=colour, line=dict(width=OUTLINE_WIDTH, color=f"rgba{edge}") if edge else dict(width=0))
    if size != 1:
        marker["size"] = PLOTLY_SIZE * size
    kw = dict(x=rest[x], y=rest[y], mode="markers", name=NAME, opacity=opacity, marker=marker,
              showlegend=True, hoverinfo="text" if hover is not None else "skip")
    if hover is not None:
        kw["text"] = list(hover)
    # the same kind of trace as the coloured points: WebGL only when plotly chose it, so the rest stay above any background image
    gl = any(t.type == "scattergl" for t in fig.data)
    trace = go.Scatter3d(z=rest[z], **kw) if z is not None else (go.Scattergl(**kw) if gl else go.Scatter(**kw))
    fig.add_trace(trace)
    fig.data = (fig.data[-1],) + fig.data[:-1]
    return fig


def grey_histogram(fig, rest, x, bins):
    if rest is None or len(rest.index) == 0:
        return fig
    fig.add_trace(go.Histogram(x=rest[x], name=NAME, opacity=OPACITY, marker=dict(color=GREY), xbins=bins))
    fig.data = (fig.data[-1],) + fig.data[:-1]
    return fig
