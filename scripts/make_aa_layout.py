import math
import re
import sys
import urllib.request

AAS = ["ALA", "ARG", "ASN", "ASP", "CYS", "GLN", "GLU", "GLY", "HIS", "ILE",
       "LEU", "LYS", "MET", "PHE", "PRO", "SER", "THR", "TRP", "TYR", "VAL"]
BACKBONE = ["N", "C", "O", "OXT"]
CA_CB = 0.9


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("latin-1")


def heavy_atoms(aa):
    cif = get(f"https://files.rcsb.org/ligands/view/{aa}.cif")
    names = []
    for line in cif.splitlines():
        parts = line.split()
        if len(parts) > 3 and parts[0] == aa and parts[3] != "H":
            names.append(parts[1].strip('"'))
    return names


def svg_layout(aa):
    svg = get(f"https://www.ebi.ac.uk/pdbe/static/files/pdbechem_v2/{aa}_400_names.svg")
    pts = {}
    bonds = set()
    for cls, d in re.findall(r"class='([^']*)' d='([^']*)'", svg):
        vals = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
        nums = list(zip(vals[0::2], vals[1::2]))
        parts = cls.split()
        if parts[0].startswith("bond-"):
            a, b = sorted(int(p.split("-")[1]) for p in parts[1:3])
            bonds.add((a, b))
        elif len(parts) == 1 and parts[0].startswith("atom-"):
            pts.setdefault(int(parts[0].split("-")[1]), []).extend(nums)
    pos = {}
    for i, p in pts.items():
        xs = [x for x, y in p]
        ys = [y for x, y in p]
        pos[i] = ((min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2)
    return pos, bonds


def layout(aa):
    names = heavy_atoms(aa)
    pos, bonds = svg_layout(aa)
    named = {names[i]: p for i, p in pos.items()}
    if "CB" not in named:
        return [], []
    cax, cay = named["CA"]
    vx, vy = named["CB"][0] - cax, named["CB"][1] - cay
    turn = math.pi / 2 - math.atan2(vy, vx)
    scale = CA_CB / math.hypot(vx, vy)
    atoms = []
    for n, (x, y) in named.items():
        if n in BACKBONE or n == "CA":
            continue
        dx, dy = (x - cax) * scale, (y - cay) * scale
        atoms.append((n, round(dx * math.cos(turn) - dy * math.sin(turn), 2), round(dx * math.sin(turn) + dy * math.cos(turn), 2)))
    keep = set(n for n, x, y in atoms) | {"CA", "N"}
    bond_names = [(names[a], names[b]) for a, b in sorted(bonds) if names[a] in keep and names[b] in keep and not {names[a], names[b]} == {"CA", "N"}]
    return atoms, bond_names


lines = [
    "# Side chain layouts from the PDBe 2D drawings of the chemical components (pdbechem_v2, *_400_names.svg),",
    "# with atom names from the PDB Chemical Component Dictionary. Made by scripts/make_aa_layout.py.",
    "# Positions are relative to CA with CB straight up; the picker flips them for residues drawn downwards.",
    "AA_LAYOUT = {",
]
for aa in AAS:
    atoms, bonds = layout(aa)
    print(aa, len(atoms), "atoms", file=sys.stderr)
    lines.append(f'    "{aa}": {{')
    lines.append(f"        \"atoms\": {atoms},")
    lines.append(f"        \"bonds\": {bonds},")
    lines.append("    },")
lines.append("}")
print("\n".join(lines))
