# 2026-12-12	ralcraft	Tests for geometry differences between every pair of structures
# 2026-12-12	ralcraft	Chain pairing: a renamed chain still matches; unrelated chain does not
# 2026-12-13	ralcraft	Copy compared on matching covers
import math
import pandas as pd
from make_fixtures import geometry_df
from plumb.geometry.difference import differences


def table(rows, measures):
    cols = ["pdb_code", "chain", "rid", "icode", "aa"] + measures + [f"info_{m}" for m in measures]
    return pd.DataFrame([r + [""] * len(measures) for r in rows], columns=cols)


def test_pairs_and_matching():
    df = table([
        ["a", "A", 1, "", "GLY", 1.50],
        ["a", "A", 2, "", "ALA", 1.40],
        ["b", "A", 1, "", "GLY", 1.60],
        ["b", "A", 2, "", "SER", 1.30],
        ["c", "A", 1, "", "GLY", 1.45],
        ["c", "A", 1, "A", "GLY", 9.00],
        ["a", "A", 3, "", "THR", 1.50],
        ["b", "A", 3, "", "THR", 1.50],
        ["c", "A", 3, "", "THR", 1.50],
    ], ["N:CA"])
    d = differences(df)
    assert list(d.columns) == ["pdb_code_1", "pdb_code_2", "chain", "chain_2", "rid", "icode", "aa", "N:CA_1", "N:CA_2", "d_N:CA"]
    assert [(r.pdb_code_1, r.pdb_code_2) for r in d.itertuples()] == [("a", "b"), ("a", "b"), ("a", "c"), ("a", "c"), ("b", "c"), ("b", "c")]
    assert list(d.rid) == [1, 3, 1, 3, 1, 3]
    assert [round(x, 2) for x in d["d_N:CA"]] == [0.10, 0.0, -0.05, 0.0, -0.15, 0.0]


def test_dihedrals_wrap_angles_do_not():
    df = table([
        ["a", "A", 1, "", "GLY", 179.0, 170.0],
        ["b", "A", 1, "", "GLY", -179.0, 10.0],
    ], ["phi", "N:CA:C"])
    d = differences(df)
    assert round(d["d_phi"][0], 6) == 2.0
    assert round(d["d_N:CA:C"][0], 6) == -160.0


def test_multi_match_left_out():
    df = table([
        ["a", "A", 1, "", "GLY", 1.5, 3.0],
        ["a", "A", 1, "", "GLY", 1.5, 3.5],
        ["b", "A", 1, "", "GLY", 1.6, 3.1],
    ], ["N:CA", "N:{O@i}"])
    d = differences(df)
    assert len(d) == 1
    assert "d_N:{O@i}" not in d.columns
    assert round(d["d_N:CA"][0], 6) == 0.1


def test_real_structures():
    df = pd.concat([geometry_df("1ejg", ["phi", "N:CA"]), geometry_df("6eex", ["phi", "N:CA"])], ignore_index=True)
    df2 = df[df.pdb_code == "1ejg"].copy()
    df2["pdb_code"] = "copy"
    d = differences(pd.concat([df, df2], ignore_index=True))
    same = d[(d.pdb_code_1 == "1ejg") & (d.pdb_code_2 == "copy") & (d.covers_1 == d.covers_2)]
    assert len(same) == (df.pdb_code == "1ejg").sum()
    assert same["d_N:CA"].abs().max() == 0
    assert not math.isnan(same["d_phi"].abs().max())


def test_chains_paired_by_residues():
    rows = []
    for i, aa in enumerate(["GLY", "ALA", "SER", "THR"], start=1):
        rows.append(["a", "A", i, "", aa, 1.0 + i / 10])
        rows.append(["b", "X", i, "", aa, 1.1 + i / 10])
        rows.append(["b", "B", i, "", "TRP", 5.0])
    d = differences(table(rows, ["N:CA"]))
    assert len(d) == 4
    assert set(d.chain) == {"A"}
    assert set(d.chain_2) == {"X"}
    assert [round(x, 6) for x in d["d_N:CA"]] == [0.1] * 4
