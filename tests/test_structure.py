# 2026-12-12	ralcraft	6eex fixture compared on old columns only
# 2026-12-12	ralcraft	AlphaFold latest version and load (network)
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-12	ralcraft	Renamed from test_stru.py


import pandas as pd
import pytest
from make_fixtures import DATA, FIXTURES
from plumb.structure.loader import load_structure

OLD = ["pdbCode", "resolution", "chain", "aa", "rid", "ridx", "atom", "atomNo", "element", "bfactor", "occupancy", "x", "y", "z"]


def residue(df, rid):
    return df[df.rid == rid]


@pytest.mark.parametrize("fmt", ["cif", "pdb"])
def test_6eex_matches_fixture(fmt):
    df = load_structure("6eex", fmt=fmt, directory=str(DATA)).dataFrame()
    expected = pd.read_csv(FIXTURES / "6eex_atoms.csv")
    pd.testing.assert_frame_equal(df[OLD], expected[OLD], check_dtype=False)


@pytest.mark.parametrize("fmt", ["cif", "pdb"])
def test_1ejg_default_altloc_a(fmt):
    p = load_structure("1ejg", fmt=fmt, directory=str(DATA))
    df = p.dataFrame()
    assert p.available_altlocs() == ["A", "B", "C"]
    assert set(df.altloc) == {"", "A"}
    assert residue(df, 22).aa.unique().tolist() == ["PRO"]
    assert residue(df, 25).aa.unique().tolist() == ["LEU"]
    assert residue(df, 22).altlocs.iloc[0] == "A:PRO,B:SER,C:SER"
    assert residue(df, 38).altlocs.iloc[0] == ""


def test_1ejg_no_mixing():
    df = load_structure("1ejg", directory=str(DATA)).dataFrame()
    assert "HB" not in residue(df, 39).atom.tolist()


def test_1ejg_altloc_b_takes_shared_atoms():
    df = load_structure("1ejg", directory=str(DATA), altloc="B").dataFrame()
    ser = residue(df, 22)
    assert ser.aa.unique().tolist() == ["SER"]
    assert "N" in ser.atom.tolist()
    assert set(ser.altloc) == {"", "B"}


def test_1ejg_altloc_c_falls_back_per_residue():
    df = load_structure("1ejg", directory=str(DATA), altloc="C").dataFrame()
    assert set(residue(df, 1).altloc) == {"", "A"}
    assert set(residue(df, 25).altloc) == {"C"}


def test_seq_pdb_fallback_matches_cif():
    a = load_structure("1ejg", fmt="cif", directory=str(DATA)).dataFrame()
    b = load_structure("1ejg", fmt="pdb", directory=str(DATA)).dataFrame()
    assert a.seq.tolist() == b.seq.tolist()


def test_water_has_no_seq():
    df = load_structure("6eex", directory=str(DATA)).dataFrame()
    assert df[df.aa == "HOH"].seq.isna().all()
    assert df[df.aa != "HOH"].seq.notna().all()


def test_text_upload_matches_file():
    text = (DATA / "1ejg.cif").read_text()
    a = load_structure("1ejg", text=text).dataFrame()
    b = load_structure("1ejg", directory=str(DATA)).dataFrame()
    assert len(a) == len(b)


def test_model_choice():
    p = load_structure("1ejg", directory=str(DATA))
    assert p.available_models() == [1]
    assert p.model == 1
    with pytest.raises(ValueError):
        load_structure("1ejg", directory=str(DATA), model=2)


def test_alphafold_latest_and_load():
    from plumb.structure.loader import alphafold_latest
    from plumb.geometry import maker as gg
    latest = alphafold_latest("AF-P01542-F1")
    assert latest.startswith("AF-P01542-F1-model_v")
    pobj = load_structure("AF-P01542-F1", source="alphafold", directory=str(DATA))
    assert pobj.pdb_code == latest
    df = pobj.dataFrame()
    assert len(df) > 0 and df.bfactor.between(0, 100).all()
    tau = gg.GeometryMaker([pobj]).calculateGeometry(["tau"])
    assert len(tau) == df.drop_duplicates(["chain", "rid"]).shape[0]
