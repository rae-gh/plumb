# 2026-12-13	ralcraft	Self-contained HTML report from the Plotly figures; no internet needed to view
import html
from datetime import datetime, timezone
from pathlib import Path
from plumb.report import colours as cl

STYLE = f"""
body {{ font-family: sans-serif; margin: 2rem; color: #222; }}
h1 {{ color: {cl.PLUM}; }}
h2 {{ color: {cl.PLUM}; border-bottom: 1px solid #d9d4dc; padding-top: 1rem; }}
.small {{ color: grey; font-size: 0.85rem; }}
.figs {{ display: flex; flex-wrap: wrap; gap: 0.5rem; }}
"""


def make_html(structures, figures, stamp, title="PLUMB report", path=None):
    made = datetime.now(timezone.utc).strftime("Made %Y-%m-%d %H:%M UTC")
    parts = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{STYLE}</style></head><body>",
             f"<h1>{html.escape(title)}</h1><p class='small'>{made}<br>{html.escape(stamp)}</p>",
             f"<h3>Structures</h3><p>{html.escape(', '.join(structures))}</p><h3>Contents</h3><ol>"]
    parts += [f"<li>{html.escape(section)}</li>" for section, figs in figures]
    parts.append("</ol>")
    first = True
    for section, figs in figures:
        parts.append(f"<h2>{html.escape(section)}</h2><div class='figs'>")
        for name, fig in figs:
            # plotly.js is written once, into the first figure, so the file works offline
            parts.append(fig.to_html(full_html=False, include_plotlyjs=first))
            first = False
        parts.append("</div>")
    parts.append("</body></html>")
    text = "\n".join(parts)
    if path is not None:
        Path(path).write_text(text, encoding="utf-8")
    return text
