# 2026-12-13	ralcraft	Report data: load structures, filter chains and locations, calculate per section
# 2026-12-13	ralcraft	make_sections can take structures already loaded
# 2026-12-13	ralcraft	Uploaded files read from the set's folder, then a given folder
# 2026-12-13	ralcraft	Rows marked highlighted from the structure set
import os
from plumb import PLUMB_DATA_DIR
from plumb.structure.loader import load_structure
from plumb.structure.align import superpose, reference_distances
from plumb.geometry import maker as gg
from plumb.report import settings as rs
from plumb.report import highlight as hl
from plumb.report.colours import AAS

RAMA = ("C-1:N:CA:C", "N:CA:C:N+1")
BASE_COLS = ["pdb_code", "resolution", "aa", "altlocs", "covers", "dssp", "chain", "rid", "icode", "element", "element_from", "element_pair"]
PER_MEASURE = ["motif_", "occ_", "bf_", "rid2_", "rid3_", "rid4_"]

# taken from 18.3. STRUCTURE QUALITY AND TARGET PARAMETERS
# Table 18.3.2.3. Bond lengths (Å) and angles (°) of peptide backbone fragments: all but PRO and GLY, PRO, GLY
EH_2006_median = {
    "N:CA": (1.459, 1.468, 1.456),
    "CA:C": (1.525, 1.524, 1.514),
    "C:O": (1.229, 1.228, 1.232),
    "C:N+1": (1.336, 1.338, 1.326),
    "N:CA:C": (111.0, 112.1, 113.1),
    "CA:C:N+1": (117.2, 117.1, 116.2),
    "CA:C:O": (120.1, 120.2, 120.6),
    "O:C:N+1": (122.7, 121.1, 123.2),
    "C-1:N:CA": (121.7, 122, 122.3),
}

# element from an atom name: the first letter, unless the name starts with one of these two-letter elements,
# none of which begins a protein atom name; a lone ion named after itself (e.g. CA calcium) is that element
TWO_LETTER = ["FE", "ZN", "MG", "MN", "CU", "NI", "CO", "NA", "CL", "BR", "SE", "MO", "AS", "AL", "LI", "SR", "BA",
              "CS", "RB", "PT", "AU", "AG", "IR", "RU", "GD", "YB", "SM", "PB", "TL", "CR", "GA"]


def make_sections(settings, report, directory=None, pobjs=None, files=None):
    # one report's sections: (title, type, dataframe, options), ready for figures or the PDF;
    # pobjs, if given, are the structures already loaded (e.g. by the app, with uploads);
    # uploaded files (upload:name) are read from the set's folder, then from files
    codes, chains_off, locations_off = rs.structure_set(settings, report["structures"])
    lit = rs.highlight(settings, report["structures"])
    if pobjs is None:
        folders = [settings["structures"][report["structures"]].get("folder", ""), files]
        pobjs = load_codes(codes, directory, folders)
    if len(pobjs) == 0:
        raise ValueError(f"report {report['name']}: none of the structures could be loaded")
    items = [rs.with_defaults(i) for i in report["items"]]
    gm = gg.GeometryMaker(pobjs)
    geos = measures_needed(items)
    df = hl.mark(filtered(gm.calculateGeometry(geos), chains_off, locations_off), lit) if len(geos) > 0 else None
    sections = []
    for item in items:
        kind = item["type"]
        if kind == "ramachandran":
            sections.append(("Ramachandran", kind, df.dropna(subset=list(RAMA)), item))
        elif kind == "engh_huber":
            for m in item["measures"]:
                sections.append((f"Engh & Huber: {m}", kind, df.dropna(subset=[m]), dict(item, measure=m)))
        elif kind == "correlation":
            sections.append((f"Correlation: {item['x']} against {item['y']}", kind, df, item))
        elif kind == "contact":
            m = item["measure"]
            df_ct = filtered(gm.calculateGeometry([m]), chains_off, locations_off)
            sections.append((f"Contact map: {m}", kind, hl.mark(contact_table(df_ct, m, chains_off), lit, ("info_distance", "contact residue")), item))
        elif kind == "atom_map":
            atoms, ref = atom_table(gm, chains_off, locations_off)
            sections.append((f"Atom map: {', '.join(item['views'])}", kind, hl.mark(atoms, lit), dict(item, ref=ref)))
    return [p.pdb_code for p in pobjs], sections


def load_codes(codes, directory=None, folders=()):
    directory = str(directory or PLUMB_DATA_DIR)
    return [load_code(c, directory, folders) for c in codes]


def upload_path(code, folders):
    # upload:name.pdb, as the app lists an uploaded file, is name.pdb in the first folder that has it
    name = code[len("upload:"):]
    for folder in folders:
        if folder and os.path.exists(os.path.join(str(folder), name)):
            return os.path.join(str(folder), name)
    return ""


def load_code(code, directory, folders=()):
    # an uploaded file's name, a file path, an AlphaFold code (AF-...), or a PDB code, with .pdb for PDB format
    if code.startswith("upload:"):
        path = upload_path(code, folders)
        if path == "":
            raise ValueError(f"{code}: {code[len('upload:'):]} is not in the folders {', '.join(str(f) for f in folders if f) or '(none given)'}")
        code = path
    if os.path.exists(code):
        name, ext = os.path.splitext(os.path.basename(code))
        with open(code) as f:
            return load_structure(name, fmt="pdb" if ext in [".pdb", ".ent"] else "cif", text=f.read())
    source = "alphafold" if code.startswith("AF-") else "ebi"
    fmt = "cif"
    if "." in code:
        code, ext = code.split(".")
        fmt = "pdb" if ext in ["pdb", "ent"] else "cif"
    if source == "ebi":
        code = code.lower()
    return load_structure(code, source=source, fmt=fmt, directory=directory)


def measures_needed(items):
    geos = []
    for item in items:
        if item["type"] == "ramachandran":
            geos += list(RAMA)
        elif item["type"] == "engh_huber":
            geos += item["measures"]
        elif item["type"] == "correlation":
            geos += item["measures"] or measures_in([item["x"], item["y"], item["hue_all"], item["hue_each"]])
    return list(dict.fromkeys(geos))


def measures_in(cols):
    out = []
    for c in cols:
        for pre in PER_MEASURE:
            if c.startswith(pre):
                c = c[len(pre):]
        if c not in BASE_COLS:
            out.append(c)
    return out


def label(pdb_code, value):
    return f"{pdb_code} {value}"


def kept_location(pdb_code, covers, off):
    # a row stays if any location it covers is still on; "" means the residue has no alternates
    if covers == "" or covers != covers:
        return True
    return any(label(pdb_code, c) not in off for c in covers)


def filtered(df, chains_off=(), locations_off=()):
    # chains and alternate locations given as "pdb_code chain" and "pdb_code letter" are left out
    if df is None:
        return df
    if len(chains_off) > 0 and "chain" in df.columns:
        df = df[[label(p, c) not in chains_off for p, c in zip(df["pdb_code"], df["chain"])]]
    if len(locations_off) > 0 and "covers" in df.columns:
        df = df[[kept_location(p, c, locations_off) for p, c in zip(df["pdb_code"], df["covers"])]]
    return df


def info_part(info, i):
    parts = str(info).strip("()").split(")(")
    return parts[i].split("|") if i < len(parts) else []


def info_chain(info, i):
    f = info_part(info, i)
    return f[0] if len(f) > 0 else ""


def element_of(atom, residue):
    name = "".join(c for c in atom.upper() if c.isalpha())
    if name == residue.upper():
        return name
    if name[:2] in TWO_LETTER:
        return name[:2]
    return name[:1]


def info_element(info, i):
    f = info_part(info, i)
    return element_of(f[3], f[1]) if len(f) >= 4 else ""


def contact_table(df, geo, chains_off=()):
    # the contact's own chain is filtered too; columns renamed to distance, contact residue and elements
    df = df.dropna(subset=[geo])
    if len(chains_off) > 0:
        df = df[[label(p, info_chain(i, 1)) not in chains_off for p, i in zip(df["pdb_code"], df[f"info_{geo}"])]]
    df = df.assign(element_from=df[f"info_{geo}"].map(lambda i: info_element(i, 0)),
                   element=df[f"info_{geo}"].map(lambda i: info_element(i, 1)))
    df = df.assign(element_pair=df["element_from"] + "–" + df["element"])
    return df.rename(columns={geo: "distance", f"rid2_{geo}": "contact residue", f"bf_{geo}": "bf_distance", f"info_{geo}": "info_distance"})


def atom_table(gm, chains_off=(), locations_off=()):
    # superposed onto the first structure; unmatched chains, waters, ligands, ions and hydrogens left out
    df = filtered(gm.calculateData().rename(columns={"pdbCode": "pdb_code"}), chains_off, locations_off)
    ref = None
    if df.pdb_code.nunique() > 1:
        ref = str(df.pdb_code.iloc[0])
        aligned, summary = superpose(df.rename(columns={"atom": "atom_name"}), ref)
        df = reference_distances(aligned, ref).rename(columns={"atom_name": "atom"})
        df = df[(df.pdb_code == ref) | df.ref_chain.notna()]
    df = df[df["aa"].isin(AAS)]
    df = df[~df["element"].astype(str).str.upper().isin(["H", "D"])]
    return df, ref


def structure_sets(df, show):
    # "All structures" together when there is more than one, then each structure on its own
    pdbs = sorted({str(v) for v in df["pdb_code"]})
    sets = [("All structures", df)] if "All" in show and len(pdbs) > 1 else []
    if "Each" in show or len(sets) == 0:
        sets += [(p, df[df.pdb_code == p]) for p in pdbs]
    return sets


def panel_rows(df, panel):
    if panel == "PRO":
        return df[df.aa == "PRO"]
    if panel == "GLY":
        return df[df.aa == "GLY"]
    return df[~df.aa.isin(["PRO", "GLY"])]
