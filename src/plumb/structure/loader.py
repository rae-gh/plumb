# 2026-12-11	ralcraft	New structure loader: parser and format factory
# 2026-12-11	ralcraft	Moved from geom/structloader.py to stru/loader.py
# 2026-12-11	ralcraft	gemmi builds stru PdbObject; model and altloc options
# 2026-12-12	ralcraft	Dropped Biopython parser; gemmi only
# 2026-12-12	ralcraft	alphafold_latest moved here from geom/pdbloader
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)

import json
import urllib.request
from os.path import exists
from plumb import PLUMB_DATA_DIR

FORMATS = ["cif", "pdb"]


def load_structure(code, source="ebi", parser="gemmi", fmt="cif", directory=str(PLUMB_DATA_DIR), text="", model=1, altloc="A"):
    if parser not in PARSERS:
        raise ValueError(f"parser must be one of {list(PARSERS)}, not {parser}")
    if fmt not in FORMATS:
        raise ValueError(f"fmt must be one of {FORMATS}, not {fmt}")
    path = ""
    if text == "":
        code, path = fetch(code, source, fmt, directory)
    return PARSERS[parser](code, path, text, fmt, model, altloc)


def fetch(code, source, fmt, directory):
    if source == "alphafold" and "-model_v" not in code:
        latest = alphafold_latest(code)
        if latest != "":
            code = latest
    path = f"{directory}/{code}.{fmt}"
    if not exists(path):
        urllib.request.urlretrieve(file_url(code, source, fmt), path)
    return code, path


def alphafold_latest(code):
    acc = code.replace("AF-", "").split("-F1")[0]
    try:
        with urllib.request.urlopen(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}", timeout=10) as r:
            data = json.load(r)
    except Exception:
        return ""
    for entry in data:
        if entry["entryId"] == f"AF-{acc}-F1":
            return f"AF-{acc}-F1-model_v{entry['latestVersion']}"
    return ""


def file_url(code, source, fmt):
    if source == "alphafold":
        return f"https://alphafold.ebi.ac.uk/files/{code}.{fmt}"
    if fmt == "cif":
        return f"https://www.ebi.ac.uk/pdbe/entry-files/download/{code}.cif"
    return f"https://www.ebi.ac.uk/pdbe/entry-files/download/pdb{code}.ent"


def parse_gemmi(code, path, text, fmt, model, altloc):
    import gemmi
    from plumb.structure import pdbobject as po
    if text == "":
        structure = gemmi.read_structure(path)
    elif fmt == "cif":
        structure = gemmi.make_structure_from_block(gemmi.cif.read_string(text).sole_block())
    else:
        structure = gemmi.read_pdb_string(text)
    structure.setup_entities()
    pobj = po.PdbObject(code, path)
    pobj.add_atoms(structure, model, altloc)
    return pobj


PARSERS = {"gemmi": parse_gemmi}
