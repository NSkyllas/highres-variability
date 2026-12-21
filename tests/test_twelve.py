import numpy as np
from src.highres_variability.twelve_export import bounds
from src.highres_variability.twelve_scores import overlap, matched, ranks
from src.highres_variability.twelve_grids import summary


def test_window_calendar():
    assert bounds("djf", 0) == (0, 0)
    for w, n in [("djf", 91), ("annual", 366), ("m02", 29), ("mam", 92), ("apr_sep", 183)]:
        a, b = bounds(w, 10)
        assert b - a == n


def test_quantiles_counts_and_missing():
    x = np.arange(30.0)[None, :].repeat(2, 0)
    x[0, 2] = np.nan
    x[1, :11] = np.nan
    z = summary(x, "dry")
    assert list(z["years"]) == [29, 19]
    assert list(z["count"]) == [16, 16]
    assert np.isnan(z["probability"][1])
    np.testing.assert_allclose(z["probability"][0], 1600 / 29)
    np.testing.assert_allclose(z["p90"][0], np.nanquantile(x[0], 0.9))
    np.testing.assert_allclose(z["trend"][0], 10)
    assert z["residual_sd"][0] < 1e-6


def test_same_distribution_reversed_years():
    a = np.arange(30.0)
    x = np.array([[a, a[::-1], np.ones(30)]])
    r = ranks(x)
    np.testing.assert_allclose((r[:, 0] * r[:, 1]).sum(), -1)
    np.testing.assert_allclose(overlap(x), [[1, 0, np.nan]])
    x[0, 1, 1] = np.nan
    assert np.isnan(matched(x)[:, :, 1]).all()


def test_fractional_decile_ties():
    x = np.arange(20.0)[None, None, :].repeat(2, 1)
    x[0, 1, 17:] = 19
    np.testing.assert_allclose(overlap(x), [[1, 2 / 3]])
