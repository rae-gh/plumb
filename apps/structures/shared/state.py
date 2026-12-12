# 2026-12-12	ralcraft	alphafold_latest from stru loader
# 2026-12-12	ralcraft	structure_link: PDBe or AlphaFold DB page for a structure
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	chain_off: chains hidden from results
import requests
from streamlit import session_state as ss
from plumb.structure import loader as pl

AF_API = "https://alphafold.ebi.ac.uk/api/prediction/P04637"
AF_DEFAULT = 6


def init():
    if "ls_structures" not in ss:
        ss.ls_structures = []
    if "str_structures" not in ss:
        ss.str_structures = " ".join(ss.ls_structures)
    if "ls_geos" not in ss:
        ss.ls_geos = ["phi", "psi", "N:O", "N:N+1", "tau"]
    if "ls_contacts" not in ss:
        ss.ls_contacts = ["CA[aa|20]:{CA&2@i}[dis|0.5><10,aa|20]"]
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
    if "chain_off" not in ss:
        ss.chain_off = set()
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


# BRCA1: the AlphaFold model and the experimental structures of its RING (1JM7) and BRCT (1JNX) domains
SAMPLE = ["AF-P38398-F1", "1jm7", "1jnx"]


def load_sample():
    set_structures([latest_if_af(s) for s in SAMPLE])
    ss.editing = False
    ss.go_to = "Validation"


# Iron-sulphur proteins: every protein N, O or S within 3 Å of an iron (iron is element F in PLUMB)
def load_iron():
    set_structures(["5d8v", "4u9h", "5jsk"])
    ss.editing = False
    ss["keep_qc_contacts_how"] = "Quick choice"
    ss["keep_qc_contacts_quick"] = "Iron sites"
    ss.ct_hue = "aa"
    ss.ct_auto = True
    ss.go_to = "Contact Map"


# Cytochrome c, the Bittrich et al. (2019) example: CA contacts 3 to 8.5 Å, at least 10 residues apart, coloured by amino acid
def load_cytc():
    set_structures(["1hrc"])
    ss.editing = False
    ex = dict(frm="CA", frm_aa="standard 20", to=["CA"], to_aa="standard 20", skip=10, dis=(3.0, 8.5))
    for k, v in ex.items():
        ss["keep_sb_contacts_" + k] = v
    ss["keep_qc_contacts_how"] = "Selection"
    ss.ct_hue = "aa"
    ss.ct_auto = True
    ss.go_to = "Contact Map"


def add_upload(name, text, cif):
    ss.uploads[name] = {"text": text, "cif": cif}
    if name not in ss.ls_structures:
        set_structures(ss.ls_structures + [name])


def structure_link(s):
    if s.startswith("upload:"):
        return ""
    code = s.split(".")[0]
    if code.upper().startswith("AF-"):
        return "https://alphafold.ebi.ac.uk/entry/" + code[3:].split("-F")[0]
    return "https://www.ebi.ac.uk/pdbe/entry/pdb/" + code.lower()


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
