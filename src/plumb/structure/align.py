# 2026-12-12	ralcraft	Superpose structures onto one reference on matching CA atoms (gemmi)
# 2026-12-12	ralcraft	reference_distances: each atom's CA and own distance to the reference
# 2026-12-12	ralcraft	Chains paired to the reference by matching residues, not by name
# 2026-12-12	ralcraft	residue_distances matches structure 2 on chain_2 from the difference table
import math
import gemmi
import numpy as np
import pandas as pd

KEY = ["chain", "rid", "icode", "aa"]
REF_KEY = ["ref_chain", "rid", "icode", "aa"]
PAIR_FRACTION = 0.5


def atom_table(pobjs):
    rows = []
    for pobj in pobjs:
        for chain, rs in pobj.chains.items():
            for r in rs.values():
                for a in r.atoms.values():
                    rows.append([pobj.pdb_code, chain, r.rid, r.icode, r.amino_acid, a.atom_name, a.x, a.y, a.z])
    return pd.DataFrame(rows, columns=["pdb_code"] + KEY + ["atom_name", "x", "y", "z"])


def chain_pairs(ref_ca, ca):
    res = ["rid", "icode", "aa"]
    counts = []
    for chain, rows in ca.groupby("chain", sort=False):
        for ref_chain, ref_rows in ref_ca.groupby("chain", sort=False):
            n = len(rows[res].merge(ref_rows[res], on=res))
            if n > PAIR_FRACTION * min(len(rows), len(ref_rows)):
                counts.append((n, chain == ref_chain, chain, ref_chain))
    pairs = {}
    for n, same, chain, ref_chain in sorted(counts, reverse=True):
        if chain not in pairs and ref_chain not in pairs.values():
            pairs[chain] = ref_chain
    return pairs


def superpose(atoms, ref):
    ref_ca = atoms[(atoms.pdb_code == ref) & (atoms.atom_name == "CA")].drop_duplicates(subset=KEY)
    mine = atoms[atoms.pdb_code == ref]
    moved = [mine.assign(ref_chain=mine.chain)]
    summary = [[ref, ref, "", len(ref_ca), 0.0]]
    for code in list(dict.fromkeys(atoms.pdb_code)):
        if code == ref:
            continue
        mine = atoms[atoms.pdb_code == code]
        ca = mine[mine.atom_name == "CA"].drop_duplicates(subset=KEY)
        pairs = chain_pairs(ref_ca, ca)
        mine = mine.assign(ref_chain=mine.chain.map(pairs))
        ca = ca.assign(chain=ca.chain.map(pairs)).dropna(subset=["chain"])
        both = ref_ca.merge(ca, on=KEY, suffixes=("_ref", ""))
        shown = ", ".join(f"{c}→{r}" for c, r in pairs.items())
        if len(both) < 3:
            summary.append([code, ref, shown, len(both), math.nan])
            continue
        fixed = [gemmi.Position(*p) for p in both[["x_ref", "y_ref", "z_ref"]].to_numpy()]
        movable = [gemmi.Position(*p) for p in both[["x", "y", "z"]].to_numpy()]
        sup = gemmi.superpose_positions(fixed, movable)
        mat = np.array(sup.transform.mat.tolist())
        vec = np.array(sup.transform.vec.tolist())
        xyz = mine[["x", "y", "z"]].to_numpy() @ mat.T + vec
        moved.append(mine.assign(x=xyz[:, 0], y=xyz[:, 1], z=xyz[:, 2]))
        summary.append([code, ref, shown, len(both), sup.rmsd])
    return pd.concat(moved, ignore_index=True), pd.DataFrame(summary, columns=["pdb_code", "reference", "chains", "n_ca", "rmsd"])


def residue_distances(aligned, df_diff):
    frames = []
    for (code1, code2), rows in df_diff.groupby(["pdb_code_1", "pdb_code_2"], sort=False):
        one = aligned[aligned.pdb_code == code1].drop_duplicates(subset=KEY + ["atom_name"])
        two = aligned[aligned.pdb_code == code2].drop_duplicates(subset=KEY + ["atom_name"])
        two = two.rename(columns={"chain": "chain_2"})
        chains = rows[["chain", "chain_2"]].drop_duplicates()
        two = two.merge(chains, on="chain_2")
        both = one.merge(two, on=KEY + ["atom_name"], suffixes=("_1", "_2"))
        both["dist"] = np.sqrt((both.x_1 - both.x_2) ** 2 + (both.y_1 - both.y_2) ** 2 + (both.z_1 - both.z_2) ** 2)
        ca = both[both.atom_name == "CA"][KEY + ["dist"]].rename(columns={"dist": "ca_dist"})
        mean = both.groupby(KEY, as_index=False)["dist"].mean().rename(columns={"dist": "atom_dist"})
        frames.append(rows.merge(ca, on=KEY, how="left").merge(mean, on=KEY, how="left"))
    if len(frames) == 0:
        return df_diff.assign(ca_dist=math.nan, atom_dist=math.nan)
    return pd.concat(frames, ignore_index=True)


def reference_distances(aligned, ref):
    ref_atoms = aligned[aligned.pdb_code == ref].drop_duplicates(subset=REF_KEY + ["atom_name"])[REF_KEY + ["atom_name", "x", "y", "z"]]
    ref_ca = ref_atoms[ref_atoms.atom_name == "CA"].drop(columns="atom_name")
    out = aligned.merge(ref_ca, on=REF_KEY, how="left", suffixes=("", "_ca"))
    out = out.merge(ref_atoms, on=REF_KEY + ["atom_name"], how="left", suffixes=("", "_ref"))
    ca = out[out.atom_name == "CA"].drop_duplicates(subset=["pdb_code"] + KEY)
    ca = ca.assign(ca_dist=np.sqrt((ca.x - ca.x_ca) ** 2 + (ca.y - ca.y_ca) ** 2 + (ca.z - ca.z_ca) ** 2))[["pdb_code"] + KEY + ["ca_dist"]]
    out["atom_dist"] = np.sqrt((out.x - out.x_ref) ** 2 + (out.y - out.y_ref) ** 2 + (out.z - out.z_ref) ** 2)
    out = out.drop(columns=["x_ca", "y_ca", "z_ca", "x_ref", "y_ref", "z_ref"])
    return out.merge(ca, on=["pdb_code"] + KEY, how="left")
