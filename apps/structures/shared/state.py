# 2026-12-12	ralcraft	alphafold_latest from stru loader
# 2026-12-12	ralcraft	structure_link: PDBe or AlphaFold DB page for a structure
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	chain_off: chains hidden from results
# 2026-12-12	ralcraft	clear_structures for the sidebar Clear button
# 2026-12-12	ralcraft	Ensembles for comparing structures, opened on Atom Map
# 2026-12-13	ralcraft	BRCA1 example opens Ramachandran
# 2026-12-13	ralcraft	Try Iron makes a contact map report
# 2026-12-13	ralcraft	Try Iron report: all structures on one map, hue aa
# 2026-12-13	ralcraft	Try Iron report coloured by contact atom element
# 2026-12-13	ralcraft	Try Iron report coloured by element pair
# 2026-12-13	ralcraft	Altloc suffix (1ejg:B) kept in links and AlphaFold lookup
# 2026-12-13	ralcraft	1ejg:B removed; loc_off: alternate locations hidden
# 2026-12-13	ralcraft	Try Iron report item in the plumb.report format
# 2026-12-13	ralcraft	highlight and hl_on: residues highlighted on every plot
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
    if "loc_off" not in ss:
        ss.loc_off = set()
    if "highlight" not in ss:
        ss.highlight = ""
        ss.hl_on = True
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
    ss.go_to = "Ramachandran"


# Iron-sulphur proteins: every protein N, O or S within 3 Å of an iron (iron is element F in PLUMB)
def load_iron():
    from shared.search_builder import PRESETS
    set_structures(["5d8v", "4u9h", "5jsk"])
    ss.editing = False
    ss.rep_items = [{"type": "contact", "show": ["All"], "measure": PRESETS["contacts"]["Iron sites"], "hue_all": "element_pair", "hue_each": "element_pair"}]
    ss.rep_auto = True
    ss.go_to = "Report"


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


# Ensembles for comparing structures: each opens Atom Map superposed onto the first entry
ENSEMBLES = [
    ("Myoglobin", ["1a6n", "1a6m", "1a6g", "1a6k"],
     "Sperm whale myoglobin with the heme iron deoxy, oxy, carbonmonoxy and aquomet (Vojtechovsky et al., 1999), 1.0-1.15 Å. "
     "Expected: small changes at the iron, the distal His64, the proximal His93 and the F-helix."),
    ("Azurin", ["4azu", "5azu", "1e5y", "1e5z", "1e67"],
     "Pseudomonas aeruginosa azurin: Cu(II) and Cu(I), each at pH 5.5 and 9.0, and zinc-substituted (Nar et al., 1991-92), 1.9-2.14 Å. "
     "Expected: a few tenths of an ångström at the copper ligands (Gly45, His46, Cys112, His117, Met121) and a pH change around His35."),
    ("Cytochrome c redox", ["1ycc", "2ycc"],
     "Yeast iso-1-cytochrome c reduced and oxidised (Brayer lab), 1.23 and 1.9 Å. "
     "Expected: subtle changes round the heme: the internal water near Asn52, Tyr67 and the Met80 side."),
    ("Thioredoxin", ["1ert", "1eru", "1erv", "1erw"],
     "Human thioredoxin reduced, oxidised, C73S reduced and C32S/C35S (Weichsel et al., 1996), 1.65-2.1 Å. "
     "Expected: the Cys32-Cys35 disulfide opening and closing with only local backbone change; C32S/C35S cannot form it."),
    ("DsbA", ["1fvk", "1a2j", "1a2l"],
     "E. coli DsbA oxidised in two crystal forms and reduced (Guddat et al., 1997-98), 1.7-2.7 Å. "
     "Expected: the Cys30-Cys33 disulfide changing state with small domain shifts; the two oxidised forms separate packing from redox."),
    ("PTP1B", ["1oem", "1oeo", "1oes", "1oet", "1oeu", "1oev"],
     "PTP1B with its catalytic Cys215 in several oxidation states, 1.8-2.5 Å. 1OEM is the sulfenyl-amide and 1OEO the sulfonic acid; "
     "the other four are from van Montfort et al. and their titles do not say which state. Expected: the active-site loop rearranges more than in the sets above."),
    ("OxyR", ["1i69", "1i6a"],
     "OxyR regulatory domain reduced and oxidised, 2.7 and 2.3 Å. Expected: the Cys199-Cys208 disulfide forming with a large regional rearrangement."),
]


def load_ensemble(codes):
    set_structures(codes)
    ss.editing = False
    ss.atom_ref = codes[0]
    ss.atom_auto = True
    ss.go_to = "Atom Map"


def add_upload(name, text, cif):
    ss.uploads[name] = {"text": text, "cif": cif}
    if name not in ss.ls_structures:
        set_structures(ss.ls_structures + [name])


def active_highlight():
    # the residues to highlight, or "" when highlighting is switched off
    return ss.get("highlight", "") if ss.get("hl_on", True) else ""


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


def clear_structures():
    set_structures([])
    ss.editing = False


def edit_save():
    text = ss.structure_text.replace(",", " ")
    set_structures([latest_if_af(s) for s in text.split()])
    ss.editing = False


def edit_cancel():
    ss.editing = False
