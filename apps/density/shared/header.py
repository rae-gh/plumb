# 2026-12-12	ralcraft	FATHOM header with acronym tooltip, mirrors PLUMB
# 2026-12-12	ralcraft	FATHOM icon in the header
# 2026-12-12	ralcraft	Help link in the header
import streamlit as st

DEEP = "#385e93"
HEIGHT = "3.5rem"
TAGLINE = "Electron density from models and back"
ACRONYM = "Fourier Analysis, THere and back, Of Models"
DOCS_URL = "https://rae-gh.github.io/plumb/"
CODE_URL = "https://github.com/rae-gh/plumb"
ICON_URL = "app/static/fathom_icon.png"


def header(title=""):
    if title:
        title_html = f'<span class="title">{title}</span>'
    else:
        title_html = f'<span class="tagline">{TAGLINE}</span>'
    st.markdown(f"""
<style>
.fathom-header {{
    position: fixed; top: 0; left: 0; right: 0; height: {HEIGHT};
    z-index: 1000000; background: {DEEP}; color: #ffffff;
    display: flex; align-items: center; gap: 1.5rem; padding: 0 1.5rem;
}}
.fathom-header .icon {{ height: 2.75rem; width: 2.75rem; margin-right: -0.75rem; }}
.fathom-header .name {{ font-size: 1.5rem; font-weight: 700; letter-spacing: 0.12em; cursor: help; }}
.fathom-header .title {{ font-size: 1.2rem; font-weight: 600; padding-left: 1.5rem; border-left: 1px solid rgba(255,255,255,0.5); }}
.fathom-header .tagline {{ font-size: 0.95rem; opacity: 0.85; }}
@media (max-width: 900px) {{ .fathom-header .tagline {{ display: none; }} }}
.fathom-header .links {{ margin-left: auto; display: flex; gap: 1.25rem; }}
.fathom-header a {{ color: #ffffff !important; text-decoration: none; font-size: 0.95rem; }}
.fathom-header a:hover {{ text-decoration: underline; }}
header[data-testid="stHeader"] {{ top: {HEIGHT}; }}
section[data-testid="stSidebar"] {{ top: {HEIGHT}; height: calc(100vh - {HEIGHT}); }}
[data-testid="stMainBlockContainer"], .block-container {{ padding-top: calc({HEIGHT} + 4rem); }}
</style>
<div class="fathom-header">
    <img class="icon" src="{ICON_URL}" alt="">
    <span class="name" title="{ACRONYM}">FATHOM</span>
    {title_html}
    <span class="links">
        <a href="/Help" target="_self">Help</a>
        <a href="{DOCS_URL}" target="_blank">Docs</a>
        <a href="{CODE_URL}" target="_blank">GitHub</a>
    </span>
</div>
""", unsafe_allow_html=True)
