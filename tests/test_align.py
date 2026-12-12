# 2026-12-12	ralcraft	Tests for superposing structures on matching CA atoms
# 2026-12-12	ralcraft	Test reference_distances
# 2026-12-12	ralcraft	Chain pairing: renamed chain still matches
# 2026-12-12	ralcraft	residue_distances test has chain_2
import math
import numpy as np
import pandas as pd
from plumb.structure.loader import load_structure
from plumb.structure.align import atom_table, superpose, residue_distances, reference_distances


def crambin_and_moved_copy():
    pobj = load_structure("1ejg", text=open("tests/data/1ejg.cif").read())
    atoms = atom_table([pobj])
    t = math.radians(40)
    rot = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    xyz = atoms[["x", "y", "z"]].to_numpy() @ rot.T + [5.0, -3.0, 12.0]
    copy = atoms.assign(pdb_code="copy", x=xyz[:, 0], y=xyz[:, 1], z=xyz[:, 2])
    return atoms, pd.concat([atoms, copy], ignore_index=True)


def test_moved_copy_goes_back():
    atoms, both = crambin_and_moved_copy()
    aligned, summary = superpose(both, "1ejg")
    row = summary[summary.pdb_code == "copy"].iloc[0]
    assert row.n_ca == (atoms.atom_name == "CA").sum()
    assert row.rmsd < 1e-6
    back = aligned[aligned.pdb_code == "copy"][["x", "y", "z"]].to_numpy()
    assert np.abs(back - atoms[["x", "y", "z"]].to_numpy()).max() < 1e-6


def test_reference_does_not_move():
    atoms, both = crambin_and_moved_copy()
    aligned, summary = superpose(both, "copy")
    moved = both[both.pdb_code == "copy"][["x", "y", "z"]].to_numpy()
    assert np.abs(aligned[aligned.pdb_code == "copy"][["x", "y", "z"]].to_numpy() - moved).max() == 0
    assert summary[summary.pdb_code == "copy"].rmsd.iloc[0] == 0


def test_renamed_chain_still_matches():
    atoms, both = crambin_and_moved_copy()
    both.loc[both.pdb_code == "copy", "chain"] = "Z"
    aligned, summary = superpose(both, "1ejg")
    row = summary[summary.pdb_code == "copy"].iloc[0]
    assert row.chains == "Z→A"
    assert row.rmsd < 1e-6
    d = reference_distances(aligned, "1ejg")
    assert d[d.pdb_code == "copy"].ca_dist.max() < 1e-6


def test_too_few_matches_not_aligned():
    atoms, both = crambin_and_moved_copy()
    both.loc[both.pdb_code == "copy", "rid"] += 1000
    aligned, summary = superpose(both, "1ejg")
    assert math.isnan(summary[summary.pdb_code == "copy"].rmsd.iloc[0])
    assert set(aligned.pdb_code) == {"1ejg"}


def test_residue_distances():
    atoms, both = crambin_and_moved_copy()
    aligned, summary = superpose(both, "1ejg")
    diff = pd.DataFrame([["1ejg", "copy", "A", "A", 1, "", "THR"], ["1ejg", "copy", "A", "A", 2, "", "THR"]],
                        columns=["pdb_code_1", "pdb_code_2", "chain", "chain_2", "rid", "icode", "aa"])
    d = residue_distances(aligned, diff)
    assert len(d) == 2
    assert d.ca_dist.max() < 1e-6
    assert d.atom_dist.max() < 1e-6


def test_reference_distances():
    atoms, both = crambin_and_moved_copy()
    aligned, summary = superpose(both, "1ejg")
    d = reference_distances(aligned, "1ejg")
    assert len(d) == len(aligned)
    assert d.ca_dist.max() < 1e-6
    assert d.atom_dist.max() < 1e-6
    shifted = aligned.copy()
    shifted.loc[(shifted.pdb_code == "copy") & (shifted.rid == 5), "x"] += 2.0
    d = reference_distances(shifted, "1ejg")
    five = d[(d.pdb_code == "copy") & (d.rid == 5)]
    assert abs(five.ca_dist.iloc[0] - 2.0) < 1e-6
    assert abs(five.atom_dist.max() - 2.0) < 1e-6
    assert d[(d.pdb_code == "copy") & (d.rid == 6)].ca_dist.max() < 1e-6


def test_residue_distances_renamed_chain():
    atoms, both = crambin_and_moved_copy()
    both.loc[both.pdb_code == "copy", "chain"] = "X"
    aligned, summary = superpose(both, "1ejg")
    diff = pd.DataFrame([["1ejg", "copy", "A", "X", 1, "", "THR"]], columns=["pdb_code_1", "pdb_code_2", "chain", "chain_2", "rid", "icode", "aa"])
    d = residue_distances(aligned, diff)
    assert d.ca_dist.iloc[0] < 1e-6
