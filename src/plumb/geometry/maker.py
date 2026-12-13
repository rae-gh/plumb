# 2026-12-12	ralcraft	Geometry on stru objects: seq neighbours, cross-chain searches, NaN rows
# 2026-12-12	ralcraft	Shorthands moved here from pdbgeometry
# 2026-12-12	ralcraft	DSSP removed for now
# 2026-12-12	ralcraft	Skip measures not 2-4 atoms; no repeated atoms; zero-length gives NaN
# 2026-12-12	ralcraft	Searches use a KD-tree spatial index
# 2026-12-12	ralcraft	Last atom criteria apply only to the last atom
# 2026-12-12	ralcraft	Atoms chain: each found from the atom before it
# 2026-12-12	ralcraft	altlocs column in geometry results
# 2026-12-12	ralcraft	At most one multi-match measure per request
# 2026-12-12	ralcraft	dssp column from copied pydssp_numpy
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	Renamed from geom/geometry.py to geometry/maker.py
# 2026-12-13	ralcraft	Every alternate measured; atoms joined only where covers overlap

import itertools
import math
from operator import itemgetter
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from plumb.geometry import geocalculator as calc
from plumb.structure.pdbobject import separation, parse_criteria, covers_text
from plumb.structure.dssp import assign_dssp

SHORTHANDS = {
    "phi": "C-1:N:CA:C",
    "psi": "N:CA:C:N+1",
    "omega": "CA:C:N+1:CA+1",
    "tau": "N:CA:C",
}
KINDS = {"MAXDIS|": "max", "MINDIS|": "min", "SUMDIS|": "sum"}
HUES = ["pdb_code", "resolution", "aa", "altlocs", "covers", "dssp", "chain", "rid", "icode"]
PARTS = ["info", "motif", "occ", "bf", "rid2", "rid3", "rid4"]
FIRST_RADIUS = 8.0
EMPTY = (math.nan, "", "", math.nan, math.nan, math.nan, math.nan, math.nan, None)


class GeometryMaker:
    def __init__(self, pobjs):
        self.pobjs = pobjs

    def calculateGeometry(self, geos, complete=False):
        names = [shorthand_name(g) for g in geos]
        measures = [parse_measure(expand_shorthand(g)) for g in geos]
        multi = [g for g, (kind, geo_atoms) in zip(geos, measures) if is_multi(geo_atoms)]
        if len(multi) > 1:
            raise ValueError(f"Only one measure can give several matches per residue, but these can: {', '.join(multi)}. "
                             "Calculate them separately, or chain them into one measure.")
        hues = HUES
        rows = []
        for pobj in self.pobjs:
            space = build_space(pobj)
            dssp = assign_dssp(pobj)
            for chain, resdic in pobj.chains.items():
                for res in resdic.values():
                    found = []
                    for kind, geo_atoms in measures:
                        matches = one_measure(space, res, geo_atoms, kind)
                        found.append(matches if matches else [EMPTY])
                    for combo in itertools.product(*found):
                        missing = [math.isnan(m[0]) for m in combo]
                        if all(missing) or (complete and any(missing)):
                            continue
                        # the measures in one row must share an alternate location
                        covers = space["everything"]
                        for m in combo:
                            if m[-1] is not None:
                                covers = covers & m[-1]
                        if len(covers) == 0:
                            continue
                        hue = {"pdb_code": pobj.pdb_code, "resolution": pobj.resolution, "aa": row_aa(res, covers), "altlocs": res.altlocs,
                               "covers": covers_text(covers), "dssp": dssp.get(id(res), ""), "chain": chain, "rid": res.rid, "icode": res.icode}
                        row = [hue[h] for h in hues] + [m[0] for m in combo]
                        for i in range(1, len(PARTS) + 1):
                            row += [m[i] for m in combo]
                        rows.append(row)
        cols = hues + names + [f"{p}_{n}" for p in PARTS for n in names]
        return pd.DataFrame(rows, columns=cols)

    def calculateData(self):
        return pd.concat([pobj.dataFrame() for pobj in self.pobjs], axis=0)

    def filterDataFrame(self, data, inclusions={}, exclusions={}):
        df = data
        for ky, vls in inclusions.items():
            df = df[df[ky].isin(vls)]
        for ky, vls in exclusions.items():
            df = df[~df[ky].isin(vls)]
        return df


def row_aa(res, covers):
    # at a position with two amino acids, the one of the alternate this row covers
    for a in res.all_atoms:
        if a.altloc != "" and len(a.covers & covers) > 0:
            return a.aa
    return res.amino_acid


def shorthand_name(geo):
    return geo.lower() if geo.lower() in SHORTHANDS else geo


def expand_shorthand(geo):
    return SHORTHANDS.get(geo.lower(), geo)


def parse_measure(geo):
    kind = "normal"
    if geo[:7].upper() in KINDS:
        kind = KINDS[geo[:7].upper()]
        geo = geo[7:]
    geo_atoms = []
    for g in geo.split(":"):
        offset = 0
        criteria = ""
        if "[" in g and "]" in g:
            g, criteria = g.split("[")
            criteria = criteria[:-1]
        if "+" in g:
            g, n = g.split("+")
            offset = int(n)
        elif "-" in g:
            g, n = g.split("-")
            offset = -int(n)
        geo_atoms.append(parse_atom(g, offset, criteria))
    return kind, geo_atoms


def parse_atom(g, offset, criteria):
    atom = {"names": [g], "element": False, "search": False, "nearest": 0, "farthest": 0,
            "offset": offset, "criteria": criteria}
    if g[:1] in "{(" and g[-1:] in "})":
        inner = g[1:-1]
        atom["element"] = g[0] == "("
        atom["search"] = True
        if "@" in inner:
            inner, n = inner.split("@")
            atom["nearest"] = -1 if n == "i" else int(n)
        if "&" in inner:
            inner, n = inner.split("&")
            atom["farthest"] = int(n)
        atom["names"] = inner.split(",")
    return atom


def is_multi(geo_atoms):
    first = geo_atoms[0]
    if first["element"] or len(first["names"]) > 1:
        return True
    return any(a["nearest"] == -1 for a in geo_atoms)


def build_space(pobj):
    index = {}
    atoms = []
    for resdic in pobj.chains.values():
        for res in resdic.values():
            if res.seq is not None:
                index[(res.label_chain, res.seq)] = res
            atoms += res.all_atoms
    coords = np.array([[a.x, a.y, a.z] for a in atoms]).reshape(-1, 3)
    tree = cKDTree(coords) if len(atoms) > 0 else None
    extent = float(np.linalg.norm(coords.max(axis=0) - coords.min(axis=0))) if len(atoms) > 0 else 0.0
    everything = frozenset(pobj.altloc_letters) if pobj.altloc_letters else frozenset([""])
    return {"index": index, "atoms": atoms, "tree": tree, "extent": extent, "everything": everything}


def offset_residue(index, res, offset):
    if offset == 0:
        return res
    if res.seq is None:
        return None
    return index.get((res.label_chain, res.seq + offset))


def atom_matches(atm, name, element):
    if element:
        return atm.atom_type == name.upper()
    return atm.atom_name == name


def start_atoms(index, res, geo_atom):
    target = offset_residue(index, res, geo_atom["offset"])
    if target is None:
        return []
    found = []
    for name in geo_atom["names"]:
        for atm in target.all_atoms:
            if atm.matchesCriteria(geo_atom["criteria"]) and atom_matches(atm, name, geo_atom["element"]):
                found.append(atm)
    return found


def candidate_atoms(index, res, geo_atom):
    target = offset_residue(index, res, geo_atom["offset"])
    if target is None:
        return []
    found = []
    for name in geo_atom["names"]:
        for atm in target.all_atoms:
            if atom_matches(atm, name, geo_atom["element"]):
                found.append(atm)
    return found


def name_rank(atm, geo_atom):
    for i, name in enumerate(geo_atom["names"]):
        if atom_matches(atm, name, geo_atom["element"]):
            return i
    return None


def dis_upper(criteria):
    uppers = [v[-1] for key, op, v in parse_criteria(criteria) if key == "dis" and op in ["<", "><", "="]]
    return min(uppers) if uppers else None


def search_atoms(space, atom, used, geo_atom, covers):
    if space["tree"] is None:
        return []
    taken = set(map(id, used))
    upper = dis_upper(geo_atom["criteria"])
    nearest = geo_atom["nearest"]
    farthest = geo_atom["farthest"]
    radius = upper + 1e-6 if upper is not None else FIRST_RADIUS
    while True:
        everything = radius >= space["extent"]
        idxs = range(len(space["atoms"])) if everything else space["tree"].query_ball_point([atom.x, atom.y, atom.z], radius)
        found = []
        for i in idxs:
            atm = space["atoms"][i]
            rank = name_rank(atm, geo_atom)
            if rank is None or id(atm) in taken or len(atm.covers & covers) == 0 or (farthest > 0 and separation(atom.res, atm.res) < farthest):
                continue
            dis = calc.getDistance(atom.x, atom.y, atom.z, atm.x, atm.y, atm.z)
            if atm.matchesCriteria(geo_atom["criteria"], residues=[atom.res], dis=dis):
                found.append((dis, rank, i, atm))
        if upper is not None or everything or (nearest != -1 and len(found) > nearest):
            break
        radius *= 2
    found.sort(key=lambda f: f[:3])
    return per_location([f[3] for f in found], covers, nearest)


def nearest_atoms(atom, used, candidates, geo_atom, covers):
    taken = set(map(id, used))
    disses = []
    for atm in candidates:
        if id(atm) in taken or len(atm.covers & covers) == 0:
            continue
        dis = calc.getDistance(atom.x, atom.y, atom.z, atm.x, atm.y, atm.z)
        if atm.matchesCriteria(geo_atom["criteria"], residues=[atom.res], dis=dis):
            disses.append((atm, dis))
    disses = sorted(disses, key=itemgetter(1))
    return per_location([atm for atm, dis in disses], covers, geo_atom["nearest"])


def per_location(ranked, covers, nearest):
    # nearest is chosen separately for each alternate location: each atom comes with the locations it was chosen for
    chosen = {}
    for letter in sorted(covers):
        fits = [a for a in ranked if letter in a.covers]
        picks = fits if nearest == -1 else (fits[nearest:nearest + 1] if nearest < len(fits) else [])
        for a in picks:
            chosen.setdefault(id(a), (a, set()))[1].add(letter)
    order = {id(a): i for i, a in enumerate(ranked)}
    return [(a, frozenset(ls)) for a, ls in sorted(chosen.values(), key=lambda c: order[id(c[0])])]


def one_measure(space, res, geo_atoms, kind):
    if len(geo_atoms) not in [2, 3, 4]:
        return []
    found = []
    for atom in start_atoms(space["index"], res, geo_atoms[0]):
        for atoms, covers in chains(space, [atom], atom.covers, res, geo_atoms[1:]):
            found.append(result_row(atoms, measure(atoms, kind)) + (covers,))
    return found


def chains(space, used, covers, anchor, rest):
    # atoms are joined only when they share an alternate location: covers is what they all share
    if len(rest) == 0:
        return [(used, covers)]
    prev = used[-1]
    geo_atom = rest[0]
    if geo_atom["search"]:
        nexts = search_atoms(space, prev, used, geo_atom, covers)
    else:
        nexts = nearest_atoms(prev, used, candidate_atoms(space["index"], anchor, geo_atom), geo_atom, covers)
    out = []
    for atm, letters in nexts:
        out += chains(space, used + [atm], letters, atm.res if geo_atom["search"] else anchor, rest[1:])
    return out


def measure(atoms, kind):
    try:
        return calculate(atoms, kind)
    except ZeroDivisionError:
        return math.nan


def calculate(atoms, kind):
    if len(atoms) == 2:
        return distance(atoms[0], atoms[1])
    if kind == "normal" and len(atoms) == 3:
        a, b, c = atoms
        return calc.getAngle(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z)
    if kind == "normal":
        a, b, c, d = atoms
        return calc.getDihedral(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z, d.x, d.y, d.z)
    disses = [distance(a, b) for a, b in itertools.combinations(atoms, 2)]
    if kind == "max":
        return max(disses)
    if kind == "min":
        return min(disses)
    return sum(disses)


def distance(a, b):
    return calc.getDistance(a.x, a.y, a.z, b.x, b.y, b.z)


def result_row(atoms, val):
    n = len(atoms)
    info = "".join(a.infoAtom() for a in atoms)
    motif = "|".join(a.aa for a in atoms)
    occ = sum(a.occupancy for a in atoms) / n
    bf = sum(a.bfactor for a in atoms) / n
    rids = [a.res.rid for a in atoms[1:]] + [0] * (4 - n)
    return (val, info, motif, occ, bf, rids[0], rids[1], rids[2])
