# 2026-12-12	ralcraft	Atoms from stru loader, compared after CSV round trip

import io
import pandas as pd
import pytest
from make_fixtures import atoms_df, FIXTURES, CODES


@pytest.mark.parametrize("code", CODES)
def test_atoms_match_fixture(code):
    expected = pd.read_csv(FIXTURES / f"{code}_atoms.csv")
    df = pd.read_csv(io.StringIO(atoms_df(code).to_csv(index=False)))
    pd.testing.assert_frame_equal(df, expected, check_dtype=False)
