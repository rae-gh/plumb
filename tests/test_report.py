# 2026-12-13	ralcraft	Tests for plumb.report: settings, filtering, figures, PDF and HTML
# 2026-12-13	ralcraft	Uploaded files found in the set folder, given folder or beside settings
# 2026-12-13	ralcraft	Highlighted residues: parsing, rows, figures and PDF
from pathlib import Path
import pandas as pd
import pytest
from plumb.report import run_reports, run_file, settings as rs, data, highlight as hl

DATA = str(Path(__file__).parent / "data")
CONTACT = "CA:{CA&2@i}[dis|0.5><8]"


def crambin(items, codes=("1ejg", "6eex"), **sset):
    return {"plumb_settings": 1,
            "structures": {"crambin": dict(codes=list(codes), **sset)},
            "reports": [{"name": "crambin test", "structures": "crambin", "items": items}]}


def pages(pdf):
    return pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages")


def test_check_rejects_bad_settings():
    good = crambin([{"type": "ramachandran"}])
    assert rs.check(good) is good
    with pytest.raises(ValueError, match="version"):
        rs.check(dict(good, plumb_settings=2))
    with pytest.raises(ValueError, match="not in structures"):
        rs.check(dict(good, reports=[{"name": "r", "structures": "nothing", "items": []}]))
    with pytest.raises(ValueError, match="type"):
        rs.check(crambin([{"type": "pie"}]))
    with pytest.raises(ValueError, match="needs x"):
        rs.check(crambin([{"type": "correlation", "y": "N:CA"}]))
    with pytest.raises(ValueError, match="All or Each"):
        rs.check(crambin([{"type": "ramachandran", "show": ["Some"]}]))


def test_save_and_load(tmp_path):
    s = crambin([{"type": "engh_huber", "measures": ["N:CA"]}], chains_off=["1ejg A"])
    rs.save(s, tmp_path / "s.json")
    assert rs.load(tmp_path / "s.json") == s
    assert rs.structure_set(s, "crambin") == (["1ejg", "6eex"], {"1ejg A"}, set())


def test_filtered_chains_and_locations():
    df = pd.DataFrame({"pdb_code": ["a", "a", "a", "a", "b"], "chain": ["A", "A", "A", "B", "A"],
                       "covers": ["AB", "A", "B", "AB", ""]})
    assert list(data.filtered(df, chains_off={"a B"}).index) == [0, 1, 2, 4]
    assert list(data.filtered(df, locations_off={"a B"}).index) == [0, 1, 3, 4]
    assert list(data.filtered(df, locations_off={"a A", "a B"}).index) == [4]


def test_measures_needed():
    items = [rs.with_defaults(i) for i in [{"type": "ramachandran"}, {"type": "engh_huber", "measures": ["N:CA"]},
                                           {"type": "correlation", "x": "N:CA:C", "y": "bf_CA:C", "hue_each": "aa"}]]
    assert data.measures_needed(items) == ["C-1:N:CA:C", "N:CA:C:N+1", "N:CA", "N:CA:C", "CA:C"]


def test_run_reports_figures_pdf_html(tmp_path):
    s = crambin([{"type": "ramachandran"},
                 {"type": "engh_huber", "measures": ["N:CA", "N:CA:C"], "show": ["Each"]},
                 {"type": "correlation", "x": "N:CA:C", "y": "CA:C:N+1", "hue_each": "covers"},
                 {"type": "contact", "measure": CONTACT, "show": ["Each"]}])
    r = run_reports(s, folder=tmp_path, directory=DATA)["crambin test"]
    assert r["structures"] == ["1ejg", "6eex"]
    titles = [t for t, figs in r["figures"]]
    assert titles == ["Ramachandran", "Engh & Huber: N:CA", "Engh & Huber: N:CA:C",
                      "Correlation: N:CA:C against CA:C:N+1", f"Contact map: {CONTACT}"]
    counts = [len(figs) for t, figs in r["figures"]]
    # Ramachandran: All plus 2 structures, 3 panels each; E&H: 6eex has no PRO; correlation: All plus 2
    assert counts == [9, 5, 5, 3, 2]
    assert pages(r["pdf"]) == 1 + 5
    assert (tmp_path / "crambin_test.pdf").exists() and (tmp_path / "crambin_test.html").exists()
    assert all(t in r["html"] for t in ["Ramachandran", "Engh &amp; Huber: N:CA"])


def test_locations_off_leaves_out_other_alternates():
    s = crambin([{"type": "correlation", "x": "N:CA:C", "y": "CA:CB"}], codes=["1ejg"], locations_off=["1ejg B", "1ejg C"])
    r = run_reports(s, formats=("figures",), directory=DATA)["crambin test"]
    df = r["sections"][0][2]
    assert set(df.covers) <= {"A", "AC", "ABC"} and "A" in set(df.covers)


def test_atom_map_one_structure():
    s = crambin([{"type": "atom_map", "views": ["xy", "3D"], "hue_each": "bfactor"}], codes=["1ejg"])
    r = run_reports(s, formats=("figures", "pdf"), directory=DATA)["crambin test"]
    figs = r["figures"][0][1]
    assert [t for t, f in figs] == ["1ejg, xy, hue bfactor", "1ejg, 3D, hue bfactor"]
    assert pages(r["pdf"]) == 2


def test_uploaded_files_read_from_folders(tmp_path):
    # the set's folder first, then files; run_file also looks beside the settings file
    s = crambin([{"type": "ramachandran", "show": ["Each"]}], codes=["upload:1ejg.pdb"], folder=DATA)
    r = run_reports(s, formats=("figures",))["crambin test"]
    assert r["structures"] == ["1ejg"]
    s = crambin([{"type": "ramachandran", "show": ["Each"]}], codes=["upload:1ejg.pdb"])
    with pytest.raises(ValueError, match="not in the folders"):
        run_reports(s, formats=("figures",))
    assert run_reports(s, formats=("figures",), files=DATA)["crambin test"]["structures"] == ["1ejg"]
    (tmp_path / "1ejg.pdb").write_text((Path(DATA) / "1ejg.pdb").read_text())
    rs.save(s, tmp_path / "s.json")
    assert run_file(tmp_path / "s.json", formats=("figures",))["crambin test"]["structures"] == ["1ejg"]


def test_highlight_parse_and_rows():
    spec = hl.parse("22, 30-32, A 12, cys")
    assert spec["aas"] == {"CYS"}
    assert spec["ranges"] == [(None, 22, 22), (None, 30, 32), ("A", 12, 12)]
    assert hl.is_empty(hl.parse(""))
    for bad in ["A", "22x", "A B 3"]:
        with pytest.raises(ValueError, match="cannot read"):
            hl.parse(bad)
    df = pd.DataFrame({"chain": ["A", "A", "B", "A", "B"], "aa": ["CYS", "THR", "THR", "ALA", "ALA"], "rid": [3, 31, 12, 12, 40],
                       "info_distance": ["", "", "", "", "(B|ALA|40|CA|1)(A|THR|31|CA|2)"], "contact residue": [0, 0, 0, 0, 31]})
    assert list(hl.mark(df, "CYS, 30-32, A 12")["highlighted"]) == [True, True, False, True, False]
    assert list(hl.mark(df, "30-32", ("info_distance", "contact residue"))["highlighted"]) == [False, True, False, False, True]
    assert "highlighted" not in hl.mark(df, "").columns


def test_highlight_in_reports():
    s = crambin([{"type": "ramachandran"}, {"type": "engh_huber", "measures": ["N:CA"]},
                 {"type": "correlation", "x": "N:CA:C", "y": "CA:C:N+1"}, {"type": "contact", "measure": CONTACT},
                 {"type": "atom_map"}], highlight="CYS, 30-35")
    r = run_reports(s, formats=("figures", "pdf"), directory=DATA)["crambin test"]
    for title, kind, df, opts in r["sections"]:
        assert 0 < df["highlighted"].sum() < len(df.index)
    for title, figs in r["figures"]:
        assert any(t.name == hl.NAME for _, f in figs for t in f.data)
    assert pages(r["pdf"]) == 1 + 5
    s["structures"]["crambin"]["highlight"] = "A B 3"
    with pytest.raises(ValueError):
        rs.check(s)
