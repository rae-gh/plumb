import streamlit as st

PLUM = "#6b2d6b"
HEIGHT = "3.5rem"
TAGLINE = "Patterns and outliers in protein geometry"
ACRONYM = "Patterns, Landscapes and Unusual Measures in Biomolecules"
DOCS_URL = "https://rae-gh.github.io/plumb/"
CODE_URL = "https://github.com/rae-gh/plumb"


def header():
    st.markdown(f"""
<style>
.plumb-header {{
    position: fixed; top: 0; left: 0; right: 0; height: {HEIGHT};
    z-index: 1000000; background: {PLUM}; color: #ffffff;
    display: flex; align-items: center; gap: 1.5rem; padding: 0 1.5rem;
}}
.plumb-header .name {{ font-size: 1.5rem; font-weight: 700; letter-spacing: 0.12em; cursor: help; }}
.plumb-header .tagline {{ font-size: 0.95rem; opacity: 0.85; }}
.plumb-header .links {{ margin-left: auto; display: flex; gap: 1.25rem; }}
.plumb-header a {{ color: #ffffff !important; text-decoration: none; font-size: 0.95rem; }}
.plumb-header a:hover {{ text-decoration: underline; }}
header[data-testid="stHeader"] {{ top: {HEIGHT}; }}
section[data-testid="stSidebar"] {{ top: {HEIGHT}; height: calc(100vh - {HEIGHT}); }}
[data-testid="stMainBlockContainer"], .block-container {{ padding-top: calc({HEIGHT} + 4rem); }}
</style>
<div class="plumb-header">
    <span class="name" title="{ACRONYM}">PLUMB</span>
    <span class="tagline">{TAGLINE}</span>
    <span class="links">
        <a href="/Help" target="_self">Help</a>
        <a href="{DOCS_URL}" target="_blank">Docs</a>
        <a href="{CODE_URL}" target="_blank">GitHub</a>
    </span>
</div>
""", unsafe_allow_html=True)
