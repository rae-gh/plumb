# 2026-12-12	ralcraft	Build date stamp as a hover next to Help
# 2026-12-12	ralcraft	Stamp shown with a CSS tooltip, an i in a circle
import os
from datetime import datetime, timezone
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path
import streamlit as st

PLUM = "#7a3a7a"
HEIGHT = "3.5rem"
TAGLINE = "Patterns and outliers in protein geometry"
ACRONYM = "Patterns, Landscapes and Unusual Measures in Biomolecules"
DOCS_URL = "https://rae-gh.github.io/plumb/"
CODE_URL = "https://github.com/rae-gh/plumb"
ICON_URL = "app/static/plumcrop.png"

APP = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]

def build_stamp():
    stamp = ROOT / "BUILD_DATE"
    if stamp.exists():
        text = f"Built {stamp.read_text().strip()}"
    else:
        newest = max(p.stat().st_mtime for p in APP.rglob("*.py"))
        text = f"Local run, app files last changed {datetime.fromtimestamp(newest, timezone.utc):%Y-%m-%d %H:%M} UTC"
    try:
        text += f" · plumb-bio {version('plumb-bio')}"
    except PackageNotFoundError:
        pass
    commit = os.environ.get("RENDER_GIT_COMMIT", "")
    if commit:
        text += f" · commit {commit[:7]}"
    return text


def header(title=""):
    if title:
        title_html = f'<span class="title">{title}</span>'
    else:
        title_html = f'<span class="tagline">{TAGLINE}</span>'
    st.markdown(f"""
<style>
.plumb-header {{
    position: fixed; top: 0; left: 0; right: 0; height: {HEIGHT};
    z-index: 1000000; background: {PLUM}; color: #ffffff;
    display: flex; align-items: center; gap: 1.5rem; padding: 0 1.5rem;
}}
.plumb-header .icon {{ height: 2.75rem; width: 2.75rem; margin-right: -0.75rem; }}
.plumb-header .name {{ font-size: 1.5rem; font-weight: 700; letter-spacing: 0.12em; cursor: help; }}
.plumb-header .title {{ font-size: 1.2rem; font-weight: 600; padding-left: 1.5rem; border-left: 1px solid rgba(255,255,255,0.5); }}
.plumb-header .tagline {{ font-size: 0.95rem; opacity: 0.85; }}
@media (max-width: 900px) {{ .plumb-header .tagline {{ display: none; }} }}
.plumb-header .links {{ margin-left: auto; display: flex; gap: 1.25rem; }}
.plumb-header a {{ color: #ffffff !important; text-decoration: none; font-size: 0.95rem; }}
.plumb-header a:hover {{ text-decoration: underline; }}
.plumb-header .stamp {{ position: relative; cursor: help; margin-left: -0.75rem; width: 1.1rem; height: 1.1rem; border: 1px solid rgba(255,255,255,0.8);
    border-radius: 50%; font-size: 0.75rem; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; }}
.plumb-header .stamp:hover::after {{ content: attr(data-tip); position: absolute; top: 1.6rem; right: 0; background: #333333; color: #ffffff;
    padding: 0.35rem 0.6rem; border-radius: 0.3rem; font-size: 0.8rem; font-weight: 400; white-space: nowrap; }}
header[data-testid="stHeader"] {{ top: {HEIGHT}; }}
section[data-testid="stSidebar"] {{ top: {HEIGHT}; height: calc(100vh - {HEIGHT}); }}
[data-testid="stMainBlockContainer"], .block-container {{ padding-top: calc({HEIGHT} + 4rem); }}
</style>
<div class="plumb-header">
    <img class="icon" src="{ICON_URL}" alt="">
    <span class="name" title="{ACRONYM}">PLUMB</span>
    {title_html}
    <span class="links">
        <a href="/Help" target="_self">Help</a>
        <span class="stamp" data-tip="{build_stamp()}">i</span>
        <a href="{DOCS_URL}" target="_blank">Docs</a>
        <a href="{CODE_URL}" target="_blank">GitHub</a>
    </span>
</div>
""", unsafe_allow_html=True)
