# 2026-12-12	ralcraft	Geometry fixtures compared for four test structures

import io
import pandas as pd
import pytest
from make_fixtures import geometry_df, FIXTURES, GEO_CODES, GEOS

CASES = [(code, name) for code in GEO_CODES for name in GEOS]


@pytest.mark.parametrize("code,name", CASES)
def test_geometry_matches_fixture(code, name):
    expected = pd.read_csv(FIXTURES / f"{code}_geo_{name}.csv")
    df = pd.read_csv(io.StringIO(geometry_df(code, GEOS[name]).to_csv(index=False)))
    pd.testing.assert_frame_equal(df, expected, check_dtype=False)
