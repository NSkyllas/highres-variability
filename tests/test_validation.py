import numpy as np

from src.highres_variability.validate import scores


def test_paired_missing():
    a = np.array([1., 2., np.nan, 3., 12.])
    b = np.array([2., 4., 7., 6., np.nan])
    s = scores(a, b)
    assert s["n"] == 3 and s["bias"] == s["mae"] == 2
    assert np.isclose(s["rmse"], np.sqrt(14/3))
    assert np.isclose(s["pearson"], 1) and s["sd_ratio"] == 2


def test_constant_series():
    s = scores(np.ones(10), np.arange(10))
    assert np.isnan(s["sd_ratio"]) and np.isnan(s["pearson"])
