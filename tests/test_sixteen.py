import numpy as np
import pandas as pd

from src.highres_variability import sixteen, sixteen_archive, sixteen_sites
from src.highres_variability.sixteen_sites import VARS
from src.highres_variability.ten import DATES


def test_screen_removes_impossible_values_only():
    d = pd.DataFrame([[10, 5, 15, 0], [10, 16, 15, 2], [99, 5, 15, -1]], columns=VARS)
    x, bad = sixteen_sites.screen(d)
    assert bad == 1
    assert x.loc[0].tolist() == [10, 5, 15, 0]
    assert np.isnan(x.loc[1, ["tasmin", "tasmax"]]).all() and x.loc[1, "pr"] == 2
    assert np.isnan(x.loc[2, "tas"]) and np.isnan(x.loc[2, "pr"])


def test_shift_finds_year_and_size():
    d = np.random.default_rng(1).normal(0, 0.05, 30)
    d[18:] += 1
    t, at, size = sixteen_sites.shift(d)
    assert at == 18 and abs(size - 1) < 0.1 and t > sixteen_sites.critical(30, 2000)


def test_critical_level_is_five_percent():
    level = sixteen_sites.critical(30, 4000)
    z = np.random.default_rng(3).normal(size=(2000, 30))
    assert abs(np.mean([sixteen_sites.shift(a)[0] > level for a in z]) - 0.05) < 0.02


def test_pixels_contain_their_station():
    s = sixteen_archive.SITES
    lon, lat = sixteen_archive.centre(*sixteen_archive.pixels(s.lon.to_numpy(), s.lat.to_numpy()))
    assert abs(lon - s.lon).max() <= 1 / 240 + 1e-9 and abs(lat - s.lat).max() <= 1 / 240 + 1e-9


def test_bilinear_corners_reproduce_a_plane():
    lon, lat = sixteen_archive.centre(*sixteen_archive.pixels(sixteen_archive.SITES.lon.to_numpy(), sixteen_archive.SITES.lat.to_numpy()))
    w = sixteen_archive.corners()
    np.testing.assert_allclose(sum(k for *_, k in w), 1)
    np.testing.assert_allclose(sum((2 * i / 4 + 3 * j / 4) * k for i, j, k in w), 2 * lat + 3 * lon)


def test_complete_years_drops_partial_and_excluded_years():
    x = np.ones((2, 2, 4, len(DATES)), "f4")
    x[0, 1, 2, 5] = np.nan
    x[1, :, :, : 11 * 365] = np.nan
    y, good = sixteen.complete_years(x, (26,))
    assert good[0].sum() == 28 and not good[0, 0] and not good[0, 26]
    assert not good[1].any() and np.isnan(y[1]).all()


def test_france_uses_no_measure_that_needs_a_daily_mean():
    assert not {"temp_sd", "daily_change", "late_frost", "window14"} & set(sixteen.measures("FRM"))
    assert len(sixteen.measures("DEC")) == 12


def test_ratio_interval_contains_a_constant_ratio():
    e = np.random.default_rng(2).uniform(1, 2, 40)
    lo, hi = sixteen.interval(0.5 * e, np.repeat(np.arange(10), 4), e)
    np.testing.assert_allclose([lo, hi], 0.5)
