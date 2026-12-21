import numpy as np
from src.highres_variability.eleven import CAL, KEEP, DATES, curve, distribution, KEYS, window
from src.highres_variability.eleven_maps import fields
from src.highres_variability.eleven_variation import decompose, season_indices
from src.highres_variability.eleven_uncertainty import probabilities


def test_calendar_wrap_and_leap_alignment():
    assert KEEP.sum() == 30 * 365
    np.testing.assert_array_equal(window(15)[0], np.r_[358:365, 0:8])
    assert (
        DATES[KEEP].strftime("%m-%d").to_numpy().reshape(30, 365)
        == CAL.strftime("%m-%d").to_numpy()
    ).all()
    assert len(season_indices("djf")) == 90


def test_threshold_ties_and_wet_conditioning():
    x = np.array([[[0, 0.1, 0.9, 1, 1, 10, 20, 30, 40, np.nan]]])
    z = dict(zip(KEYS["pr"], distribution(x, "pr")[0]))
    assert z["days"] == 9 and z["wet_days"] == 6 and z["ties50"] == 2
    np.testing.assert_allclose(z["wet_q95"], np.percentile([1, 1, 10, 20, 30, 40], 95))
    np.testing.assert_allclose([z["heavy10"], z["wet"], z["trace"]], np.array([3, 6, 2]) * 100 / 9)
    z = dict(zip(KEYS["pr"], distribution(np.zeros_like(x), "pr")[0]))
    assert z["wet"] == 0 and np.isnan(z["wet_q95"])


def test_support_cutoff_and_quantiles():
    x = np.zeros((30, 365, 1), "f4")
    x[0, :4] = np.nan
    x[1, :3] = np.nan
    x[2:] = 1
    z = curve(x, "tasmin", 31)[0, 15]
    assert z[1] == 29 and z[0] == 29 * 31 - 3
    assert z[KEYS["tasmin"].index("below0")] == 0
    assert z[KEYS["tasmin"].index("above5")] == 0


def test_maps_and_balanced_decomposition():
    z = np.array([[[2731, 2732, 2733, 2734]]], dtype="u2")
    frost, q = fields(z, "tasmin")
    assert frost.item() == 25
    np.testing.assert_allclose(q, np.percentile(z, 5) / 10 - 273.15)
    a = np.arange(12.0).reshape(2, 3, 2)
    w, b = decompose(a)
    np.testing.assert_allclose(w * w + b * b, a.var((0, 1)))


def test_paired_year_support():
    x = np.ones((30, 31, 2, 6))
    x[0, :4] = np.nan
    x[1, :3] = np.nan
    x[:, :, 1, 1] = 0
    p, ok = probabilities(x, "pr", np.ones((1, 30)))
    assert ok.all() and p[0, 0, 1] == 100 and p[0, 1, 1] == 0
