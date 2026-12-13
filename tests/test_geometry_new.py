# 2026-12-12	ralcraft	Tests for the new stru geometry: NaN rows, seq neighbours, chains, elements
# 2026-12-12	ralcraft	Use make_fixtures helpers; compare script removed
# 2026-12-12	ralcraft	Tests for review fixes: long measures, decimal rid, repeated atoms
# 2026-12-12	ralcraft	Tests for criteria parsing and limits
# 2026-12-12	ralcraft	Spatial index checked against brute force
# 2026-12-12	ralcraft	Insertion codes and gaps on 1ppb (downloads on first run)
# 2026-12-12	ralcraft	Last atom criteria and dis on angles
# 2026-12-12	ralcraft	Chaining rules: from the atom before, no reuse, branching
# 2026-12-12	ralcraft	altlocs column in geometry results
# 2026-12-12	ralcraft	One multi-match measure per request
# 2026-12-12	ralcraft	dssp column
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-13	ralcraft	Alternates: rows per covers, never mixed; two amino acids at one position

import math
from make_fixtures import geometry_df as new_geometry


def test_missing_measure_kept_as_nan():
    df = new_geometry("6eex", ["phi", "tau"])
    first = df[df.rid == df.rid.min()].iloc[0]
    assert math.isnan(first["phi"]) and not math.isnan(first["tau"])


def test_complete_drops_rows_with_any_nan():
    df = new_geometry("6eex", ["phi", "tau"], complete=True)
    assert len(df) > 0 and df[["phi", "tau"]].notna().all().all()


def test_rows_with_no_measure_are_dropped():
    df = new_geometry("1ejg", ["N[aa|PRO]:CA"])
    assert set(df.aa) == {"PRO"}


def test_partial_occupancy_residues_measured():
    df = new_geometry("1ejg", ["tau"])
    assert df.covers.str.contains("A").sum() == 46
    assert len(df) > 46


def test_next_residue_stays_in_chain():
    df = new_geometry("1jm7", ["tau", "C:N+1"])
    for chain in ["A", "B"]:
        last = df[df.chain == chain].sort_values("rid").iloc[-1]
        assert math.isnan(last["C:N+1"])
    assert df["C:N+1"].max() < 2


def test_searches_cross_chains():
    geo = "CA[aa|20]:{CA&2@i}[dis|0.5><10,aa|20]"
    df = new_geometry("1jm7", [geo])
    partner = df["info_" + geo].str.split(")(", regex=False).str[1].str[0]
    assert (partner != df.chain).sum() > 0


def test_iron_found_by_element():
    df = new_geometry("6rk0", ["(FE):(N,O,S&1@i)[dis|1.5><3,aa|20]"])
    assert df.covers.str.contains("A").sum() == 2 and set(df.aa) == {"HEM"}
    assert sorted(df.covers) == ["A", "A", "B", "B"]
    assert df["(FE):(N,O,S&1@i)[dis|1.5><3,aa|20]"].between(1.9, 2.1).all()


def test_occupancy_criterion_works():
    df = new_geometry("1ejg", ["N:CA[occ|<0.9]"])
    assert 0 < len(df) < 46


def test_five_atoms_skipped_not_crash():
    df = new_geometry("6eex", ["N:CA:C:O:CB", "phi"])
    assert df["N:CA:C:O:CB"].isna().all() and df["phi"].notna().sum() == 5


def test_rid_criterion_decimal():
    df = new_geometry("6eex", ["CA:{CA@i}[rid|>2.5]"])
    assert len(df) > 0


def test_search_skips_atoms_already_used():
    df = new_geometry("6eex", ["N:{N}", "CA:{CA}:C"])
    assert (df["N:{N}"] > 0).all()
    atoms = df["info_CA:{CA}:C"].str.split(")(", regex=False)
    assert (atoms.str[0] != atoms.str[1]).all()


def test_criteria_limits():
    from plumb.structure.pdbobject import parse_criteria, in_limits
    parsed = parse_criteria("aa|gly, dis|2.5><3.5,occ|<0.5,rid|2<>5,dis|>3")
    assert parsed == (("aa", "", "GLY"), ("dis", "><", (2.5, 3.5)), ("occ", "<", (0.5,)), ("rid", "<>", (2.0, 5.0)), ("dis", ">", (3.0,)))
    assert in_limits(2.5, "><", (2.5, 3.5)) and in_limits(3.5, "><", (2.5, 3.5)) and not in_limits(3.6, "><", (2.5, 3.5))
    assert in_limits(2, "<>", (2, 5)) and in_limits(5, "<>", (2, 5)) and not in_limits(3, "<>", (2, 5))
    assert in_limits(math.inf, ">", (3,)) and not in_limits(math.inf, "<", (3,))


def test_criterion_without_bar_is_an_error():
    import pytest
    with pytest.raises(ValueError):
        new_geometry("6eex", ["N:CA[dis<3]"])


def test_spatial_index_matches_brute_force(monkeypatch):
    from plumb.geometry import maker as gg
    geos = ["N:{O&1@2}", "N:(O&1)", "OG[aa|SER]:{O,N&1@i}[dis|2.4><3.4]", "CA:{CA&3@i}[dis|<7]", "SG:{SG&1}", "(N):(O&1@1)[dis|>3]"]
    fast = [new_geometry("6rk0", [g]) for g in geos]
    monkeypatch.setattr(gg, "FIRST_RADIUS", 1e9)
    for g, df in zip(geos, fast):
        brute = new_geometry("6rk0", [g])
        assert df.equals(brute), g


def test_insertion_codes_and_gaps_1ppb():
    from plumb.structure.loader import load_structure
    from plumb.geometry import maker as gg
    from make_fixtures import DATA
    pobj = load_structure("1ppb", directory=str(DATA))
    residues = [r for d in pobj.chains.values() for r in d.values()]
    assert any(r.icode != "" for r in residues)
    df = gg.GeometryMaker([pobj]).calculateGeometry(["tau", "C:N+1"])
    assert df["C:N+1"].dropna().max() < 2.0
    byseq = {(r.label_chain, r.seq): r for r in residues if r.seq is not None}
    checked = 0
    for (chain, seq), r in byseq.items():
        nxt = byseq.get((chain, seq + 1))
        if nxt is not None and nxt.icode != "":
            info = df["info_C:N+1"].dropna()
            mine = info[info.str.contains(f"|{r.amino_acid}|{r.label}|C|", regex=False)]
            assert len(mine) > 0 and mine.str.contains(f"|{nxt.label}|N|", regex=False).all()
            checked += 1
    assert checked > 0


def test_last_atom_criteria_only_on_last_atom():
    df = new_geometry("1ejg", ["CA:C:N+1[aa|PRO]"])
    nxt = df["info_CA:C:N+1[aa|PRO]"].str.split(")(", regex=False).str[2]
    assert len(df) > 0 and nxt.str.contains("|PRO|", regex=False).all() and (df.aa != "PRO").any()


def test_dis_is_from_the_atom_before():
    df = new_geometry("1ejg", ["N:CA:C[dis|<1.527]", "N:CA:C", "CA:C"])
    kept = df["N:CA:C[dis|<1.527]"].notna()
    assert 0 < kept.sum() < len(df)
    assert (df.loc[kept, "CA:C"] <= 1.527).all() and (df.loc[~kept, "CA:C"] > 1.527).all()
    assert (df.loc[kept, "N:CA:C[dis|<1.527]"] == df.loc[kept, "N:CA:C"]).all()


def residue_of(info, i):
    return info.str.split(")(", regex=False).str[i].str.split("|").str[2]


def test_plain_atom_after_search_is_in_found_residue():
    geo = "N:{O&2}[dis|2.5><3.5]:C"
    df = new_geometry("6rk0", [geo]).dropna()
    assert len(df) > 0 and (residue_of(df["info_" + geo], 1) == residue_of(df["info_" + geo], 2)).all()


def test_offset_after_search_is_from_found_residue():
    geo = "N:{O&2}[dis|2.5><3.5]:N+1"
    df = new_geometry("1ejg", [geo]).dropna()
    o = residue_of(df["info_" + geo], 1).astype(int)
    n = residue_of(df["info_" + geo], 2).astype(int)
    assert len(df) > 0 and (n == o + 1).all()


def test_all_matches_in_the_middle_branch():
    hb = new_geometry("6rk0", ["N:{O&2@i}[dis|2.5><3.5]"]).dropna()
    chained = new_geometry("6rk0", ["N:{O&2@i}[dis|2.5><3.5]:C"]).dropna()
    waters = hb["info_N:{O&2@i}[dis|2.5><3.5]"].str.contains("|HOH|", regex=False).sum()
    assert len(chained) == len(hb) - waters


def test_altlocs_column_in_geometry():
    df = new_geometry("1ejg", ["tau"])
    assert df[df.rid == 22].altlocs.iloc[0] == "A:PRO,B:SER,C:SER"
    assert df[df.rid == 1].altlocs.iloc[0] == "A:THR,B:THR"
    assert 0 < (df.altlocs == "").sum() < len(df)


def test_alternates_never_mix():
    from make_fixtures import atoms_df
    atoms = atoms_df("1ejg")
    covers = dict(zip(atoms.atomNo, atoms.covers))
    df = new_geometry("1ejg", ["phi", "psi", "omega", "N:{O&2}[dis|2.5><3.5]"])
    checked = 0
    for col in [c for c in df.columns if c.startswith("info_")]:
        for row_covers, info in zip(df.covers, df[col]):
            if not isinstance(info, str) or info == "":
                continue
            for part in info.strip("()").split(")("):
                assert set(row_covers) <= set(covers[int(part.split("|")[-1])])
                checked += 1
    assert checked > 0


def test_two_amino_acids_at_one_position():
    df = new_geometry("1ejg", ["tau"])
    assert sorted(zip(df[df.rid == 22].aa, df[df.rid == 22].covers)) == [("PRO", "A"), ("SER", "B"), ("SER", "C")]
    assert set(new_geometry("1ejg", ["N[aa|PRO]:CA"]).query("rid == 22").covers) == {"A"}


def test_two_multi_match_measures_is_an_error():
    import pytest
    with pytest.raises(ValueError, match="several matches"):
        new_geometry("6eex", ["CA:{CA&2@i}[dis|<8]", "(N):(O&1)"])
    df = new_geometry("6eex", ["CA:{CA&2@i}[dis|<8]", "phi"])
    assert len(df) > 0


def test_dssp_column():
    df = new_geometry("1ejg", ["tau"]).set_index("rid")
    assert (df.loc[7:17, "dssp"] == "H").all() and (df.loc[23:30, "dssp"] == "H").all()
    assert (df.loc[[2, 3, 33, 34], "dssp"] == "E").all()
    assert (new_geometry("6eex", ["tau"]).dssp == "-").all()
