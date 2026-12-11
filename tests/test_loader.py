import pandas as pd
import pytest
from make_fixtures import atoms_df, FIXTURES, CODES


@pytest.mark.parametrize("code", CODES)
def test_atoms_match_fixture(code):
    expected = pd.read_csv(FIXTURES / f"{code}_atoms.csv")
    df = atoms_df(code)
    pd.testing.assert_frame_equal(df.reset_index(drop=True), expected, check_dtype=False)
