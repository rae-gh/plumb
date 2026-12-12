# 2026-12-12	ralcraft	Secondary structure (H, E, -) from pydssp_numpy on PLUMB backbone atoms
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)

import numpy as np
from plumb.structure import pydssp_numpy as pyd

BACKBONE = ["N", "CA", "C", "O"]
C3 = np.array(["-", "H", "E"])
MIN_RESIDUES = 5


def assign_dssp(pobj):
    chains = {}
    for resdic in pobj.chains.values():
        for res in resdic.values():
            if res.seq is not None and all(a in res.atoms for a in BACKBONE):
                chains.setdefault(res.label_chain, []).append(res)
    codes = {}
    for residues in chains.values():
        residues = sorted(residues, key=lambda r: r.seq)
        if len(residues) < MIN_RESIDUES:
            continue
        coord = np.array([[[r.atoms[a].x, r.atoms[a].y, r.atoms[a].z] for a in BACKBONE] for r in residues])
        donor = np.array([r.amino_acid != "PRO" for r in residues])
        onehot = pyd.assign(coord, donor_mask=donor, residue_index=[r.seq for r in residues])
        for res, code in zip(residues, C3[np.argmax(onehot, axis=-1)]):
            codes[id(res)] = str(code)
    return codes
