# 2026-12-12	ralcraft	Moved from apps/structures/shared to the library
# Side chain layouts from the PDBe 2D drawings of the chemical components (pdbechem_v2, *_400_names.svg),
# with atom names from the PDB Chemical Component Dictionary. Made by scripts/make_aa_layout.py.
# Positions are relative to CA with CB straight up; the picker flips them for residues drawn downwards.
AA_LAYOUT = {
    "ALA": {
        "atoms": [('CB', 0.0, 0.9)],
        "bonds": [('CA', 'CB')],
    },
    "ARG": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -1.04, 1.23), ('CD', -0.91, 2.15), ('NE', -1.96, 2.48), ('CZ', -1.95, 3.38), ('NH1', -3.01, 3.71), ('NH2', -1.0, 3.94)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD'), ('CD', 'NE'), ('NE', 'CZ'), ('CZ', 'NH1'), ('CZ', 'NH2')],
    },
    "ASN": {
        "atoms": [('CB', -0.0, 0.9), ('CG', -0.78, 1.35), ('OD1', -1.45, 0.71), ('ND2', -0.9, 2.46)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'OD1'), ('CG', 'ND2')],
    },
    "ASP": {
        "atoms": [('CB', -0.0, 0.9), ('CG', -0.78, 1.35), ('OD1', -0.91, 2.47), ('OD2', -1.45, 0.71)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'OD1'), ('CG', 'OD2')],
    },
    "CYS": {
        "atoms": [('CB', 0.0, 0.9), ('SG', -1.03, 1.23)],
        "bonds": [('CA', 'CB'), ('CB', 'SG')],
    },
    "GLN": {
        "atoms": [('CB', -0.0, 0.9), ('CG', -1.05, 1.22), ('CD', -1.05, 2.12), ('OE1', -0.11, 2.68), ('NE2', -2.07, 2.43)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD'), ('CD', 'OE1'), ('CD', 'NE2')],
    },
    "GLU": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -1.05, 1.21), ('CD', -1.05, 2.11), ('OE1', -2.06, 2.44), ('OE2', -0.11, 2.68)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD'), ('CD', 'OE1'), ('CD', 'OE2')],
    },
    "GLY": {
        "atoms": [],
        "bonds": [],
    },
    "HIS": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -0.61, 1.28), ('ND1', -0.7, 2.18), ('CD2', -1.32, 0.92), ('CE1', -1.59, 2.55), ('NE2', -2.06, 1.89)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'ND1'), ('CG', 'CD2'), ('ND1', 'CE1'), ('CD2', 'NE2'), ('CE1', 'NE2')],
    },
    "ILE": {
        "atoms": [('CB', 0.0, 0.9), ('CG1', 0.78, 1.35), ('CG2', -0.67, 1.55), ('CD1', 0.88, 2.43)],
        "bonds": [('CA', 'CB'), ('CB', 'CG1'), ('CB', 'CG2'), ('CG1', 'CD1')],
    },
    "LEU": {
        "atoms": [('CB', 0.0, 0.9), ('CG', 0.94, 1.12), ('CD1', 0.94, 2.02), ('CD2', 1.79, 0.47)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD1'), ('CG', 'CD2')],
    },
    "LYS": {
        "atoms": [('CB', 0.0, 0.9), ('CG', 1.05, 1.1), ('CD', 1.03, 2.0), ('CE', 2.09, 2.19), ('NZ', 2.08, 3.09)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD'), ('CD', 'CE'), ('CE', 'NZ')],
    },
    "MET": {
        "atoms": [('CB', 0.0, 0.9), ('CG', 1.04, 1.1), ('SD', 1.03, 2.0), ('CE', 2.09, 2.19)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'SD'), ('SD', 'CE')],
    },
    "PHE": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -0.84, 1.25), ('CD1', -0.72, 2.35), ('CD2', -1.73, 0.61), ('CE1', -1.51, 2.78), ('CE2', -2.5, 1.08), ('CZ', -2.4, 2.15)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD1'), ('CG', 'CD2'), ('CD1', 'CE1'), ('CD2', 'CE2'), ('CE1', 'CZ'), ('CE2', 'CZ')],
    },
    "PRO": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -1.04, 1.27), ('CD', -1.59, 0.56)],
        "bonds": [('N', 'CD'), ('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD')],
    },
    "SER": {
        "atoms": [('CB', 0.0, 0.9), ('OG', 1.03, 1.24)],
        "bonds": [('CA', 'CB'), ('CB', 'OG')],
    },
    "THR": {
        "atoms": [('CB', -0.0, 0.9), ('OG1', -0.99, 1.35), ('CG2', 1.0, 1.35)],
        "bonds": [('CA', 'CB'), ('CB', 'OG1'), ('CB', 'CG2')],
    },
    "TRP": {
        "atoms": [('CB', -0.0, 0.9), ('CG', -0.72, 1.18), ('CD1', -1.47, 0.66), ('CD2', -0.78, 2.18), ('NE1', -1.98, 1.42), ('CE2', -1.57, 2.3), ('CE3', -0.3, 2.58), ('CZ2', -1.87, 2.87), ('CZ3', -0.53, 3.52), ('CH2', -1.31, 3.69)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD1'), ('CG', 'CD2'), ('CD1', 'NE1'), ('CD2', 'CE2'), ('CD2', 'CE3'), ('NE1', 'CE2'), ('CE2', 'CZ2'), ('CE3', 'CZ3'), ('CZ2', 'CH2'), ('CZ3', 'CH2')],
    },
    "TYR": {
        "atoms": [('CB', 0.0, 0.9), ('CG', -0.84, 1.25), ('CD1', -0.72, 2.35), ('CD2', -1.73, 0.61), ('CE1', -1.51, 2.79), ('CE2', -2.5, 1.08), ('CZ', -2.4, 2.16), ('OH', -3.24, 2.51)],
        "bonds": [('CA', 'CB'), ('CB', 'CG'), ('CG', 'CD1'), ('CG', 'CD2'), ('CD1', 'CE1'), ('CD2', 'CE2'), ('CE1', 'CZ'), ('CE2', 'CZ'), ('CZ', 'OH')],
    },
    "VAL": {
        "atoms": [('CB', 0.0, 0.9), ('CG1', 0.89, 1.54), ('CG2', -0.67, 1.55)],
        "bonds": [('CA', 'CB'), ('CB', 'CG1'), ('CB', 'CG2')],
    },
}
