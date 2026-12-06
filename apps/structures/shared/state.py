import requests
from streamlit import session_state as ss
from plumb.geom import pdbloader as pl

AF_API = "https://alphafold.ebi.ac.uk/api/prediction/P04637"
AF_DEFAULT = 6


def init():
    if "df_geos" not in ss:
        ss.df_geos = None
    if "df_geos_xtra" not in ss:
        ss.df_geos_xtra = None
    if "df_atoms" not in ss:
        ss.df_atoms = None
    if "ls_structures" not in ss:
        ss.ls_structures = []
    if "str_structures" not in ss:
        ss.str_structures = " ".join(ss.ls_structures)
    if "ls_geos" not in ss:
        ss.ls_geos = ["C-1:N:CA:C", "N:CA:C:N+1", "N:O", "N:N+1", "N:CA:C"]
    if "ls_contacts" not in ss:
        ss.ls_contacts = ["CA[aa|20]:{CA@i}[dis|0.5><10,rid|>1,aa|20"]
    if "ls_criteria" not in ss:
        ss.ls_criteria = ["SG:{N}+2", "SG:{SG@1}", "SG:{SG@2}", "SG:SG", "SG:(N)", "SG:N"]
    if "search" not in ss:
        ss.search = None
    if "pdb_search" not in ss:
        ss.pdb_search = None
    if "uploads" not in ss:
        ss.uploads = {}
    if "upload_version" not in ss:
        ss.upload_version = 0
    if "chosen_version" not in ss:
        ss.chosen_version = 0
    if "editing" not in ss:
        ss.editing = False
    af_version()


def af_version():
    if "af_version" not in ss:
        try:
            ss.af_version = requests.get(AF_API, timeout=10).json()[0]["latestVersion"]
        except Exception:
            ss.af_version = AF_DEFAULT
    return ss.af_version


def structures():
    return ss.ls_structures


def set_structures(ls):
    ss.ls_structures = ls
    ss.str_structures = " ".join(ls)
    ss.chosen_version = ss.get("chosen_version", 0) + 1
    ss.structure_text = "\n".join(ls)


def add_upload(name, text, cif):
    ss.uploads[name] = {"text": text, "cif": cif}
    if name not in ss.ls_structures:
        set_structures(ss.ls_structures + [name])


def latest_if_af(s):
    if s.startswith("AF-") and "-model_v" not in s:
        latest = pl.alphafold_latest(s)
        if latest != "":
            return latest
    return s


def edit_start():
    ss.structure_text = "\n".join(ss.ls_structures)
    ss.editing = True


def edit_save():
    text = ss.structure_text.replace(",", " ")
    set_structures([latest_if_af(s) for s in text.split()])
    ss.editing = False


def edit_cancel():
    ss.editing = False
