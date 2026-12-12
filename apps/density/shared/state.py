# 2026-12-12	ralcraft	FATHOM session state and sidebar structure editing
from streamlit import session_state as ss


def init():
    ss.structures = ss.get("structures", [])
    ss.pdb_search = ss.get("pdb_search", None)
    ss.loaded = ss.get("loaded", {})
    ss.paths = ss.get("paths", {})
    ss.load_errors = ss.get("load_errors", {})
    ss.editing = ss.get("editing", False)


def structure_link(code):
    return f"https://www.rcsb.org/structure/{code}"


def add_selected():
    rows = ss.search_table["selection"]["rows"]
    for code in ss.pdb_search["df"].iloc[rows]["pdb"]:
        if code not in ss.structures:
            ss.structures.append(code)


def edit_start():
    ss.codes_text = "\n".join(ss.structures)
    ss.editing = True


def edit_save():
    ss.structures = [s.lower() for s in ss.codes_text.replace(",", " ").split()]
    ss.editing = False


def edit_cancel():
    ss.editing = False
