from pathlib import Path
from plumb.geom import pdbloader as pl

TESTS = Path(__file__).parent
DATA = TESTS / "data"
FIXTURES = TESTS / "fixtures"
CODES = ["1ejg", "6eex"]


def atoms_df(code):
    return pl.PdbLoader(code, directory=str(DATA)).load_pdb().dataFrame()


def main(codes):
    FIXTURES.mkdir(exist_ok=True)
    for code in codes:
        df = atoms_df(code)
        df.to_csv(FIXTURES / f"{code}_atoms.csv", index=False)
        print(code, len(df), "atoms")


# ---------------------------------------------------------------- CLI
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Save the loader's atom table for each test structure as a fixture")
    parser.add_argument("codes", nargs="*", default=CODES)
    args = parser.parse_args()
    main(args.codes)
