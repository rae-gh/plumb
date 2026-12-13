# 2026-12-11	ralcraft	Geometry fixtures from the old loader and geometry, before step 4
# 2026-12-12	ralcraft	Fixtures now from stru loader and new geometry
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-13	ralcraft	Fixtures regenerated: every alternate, covers column

from pathlib import Path
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg

TESTS = Path(__file__).parent
DATA = TESTS / "data"
FIXTURES = TESTS / "fixtures"
CODES = ["1ejg", "6eex"]
GEO_CODES = ["1ejg", "6eex", "6rk0", "1jm7"]
GEOS = {
    "measures": ["phi", "psi", "omega", "tau", "N:N+1", "N:O"],
    "hbonds": ["N:{O&2}[dis|2.5><3.5]"],
    "acceptor": ["N:{O&1@1}"],
    "disulfides": ["SG:{SG&1}"],
    "contacts": ["CA[aa|20]:{CA&2@i}[dis|0.5><10,aa|20]"],
    "iron": ["(FE):(N,O,S&1@i)[dis|1.5><3,aa|20]"],
}


def load(code):
    fmt = "cif" if (DATA / f"{code}.cif").exists() else "pdb"
    return load_structure(code, fmt=fmt, directory=str(DATA))


def atoms_df(code):
    return load(code).dataFrame()


def geometry_df(code, geos, complete=False):
    return gg.GeometryMaker([load(code)]).calculateGeometry(geos, complete).reset_index(drop=True)


def main(codes):
    FIXTURES.mkdir(exist_ok=True)
    for code in codes:
        if code in CODES:
            df = atoms_df(code)
            df.to_csv(FIXTURES / f"{code}_atoms.csv", index=False)
            print(code, "atoms", len(df))
        if code in GEO_CODES:
            for name, geos in GEOS.items():
                df = geometry_df(code, geos)
                df.to_csv(FIXTURES / f"{code}_geo_{name}.csv", index=False)
                print(code, name, len(df))


# ---------------------------------------------------------------- CLI
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Save the atom table and geometry for each test structure as fixtures")
    parser.add_argument("codes", nargs="*", default=GEO_CODES)
    args = parser.parse_args()
    main(args.codes)
