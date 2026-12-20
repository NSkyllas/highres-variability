import numpy as np
import pandas as pd
import pytest
from src.highres_variability.coverage_sites import complete, DATES
from src.highres_variability.coverage_score import networks, pair_counts, sphere, km


def test_missing_leap_day_breaks_only_affected_year():
    d = pd.DataFrame({"rain": np.ones(len(DATES))}, index=DATES)
    result = complete(d.drop(pd.Timestamp("2000-02-29")))
    assert result.sum() == 29 and not result[10, 0]
    with pytest.raises(ValueError):
        complete(pd.concat([d, d.iloc[:1]]))


def test_swiss_shared_identifiers_count_once():
    d = pd.DataFrame(
        dict(
            country=["CHE"] * 3,
            network=["auto", "nime", "smn"],
            station=["ABO"] * 3,
            years=[25, 26, 29],
        )
    )
    groups = dict(networks(d, "CHE"))
    assert len(groups["auto"]) == 1
    assert groups["rain"].years.tolist() == [29]


def test_pair_requires_common_years():
    s = pd.DataFrame(dict(lon=[5.0, 5.03], lat=[52.0, 52.0]))
    xyz = sphere(s.lon, s.lat)
    assert 2 < km(np.linalg.norm(xyz[0] - xyz[1])) < 2.1
    ok = np.ones((30, 2), bool)
    ok[:10, 0] = False
    ok[20:, 1] = False
    assert pair_counts(s, ok, xyz)["pairs10"] == 0
    ok[:, 1] = True
    assert pair_counts(s, ok, xyz)["same_cell"] == 1
