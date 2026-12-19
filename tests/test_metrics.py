import numpy as np

from src.highres_variability.metrics import annual, cv, variability


def test_rain():
    x = np.array([0, .9, 1, 2, 0, 0, 0, 5, 6, 7])
    a = annual(x, "pr")
    assert a["dry"] == 3 and a["rx1"] == 7
    assert a["rx5"] == 18
    assert np.isclose(a["rain"], 21.9)
    assert annual(x[:5], "pr")["dry"] == 2
    assert annual(x[5:], "pr")["dry"] == 2


def test_missing_and_leap():
    x = np.zeros((366, 2))
    x[0] = -1
    x[-1, 1] = np.nan
    assert annual(x, "tasmin")["frost"][0] == 1
    assert np.isnan(annual(x, "tasmin")["frost"][1])
    assert np.isnan(annual(x, "pr")["dry"][1])
    assert annual(x, "pr")["dry"][0] == 366
    assert annual(x, "tasmax")["hot"][0] == 0


def test_trend():
    x = np.array([[1., 3], [2, 3], [3, 3]])
    sd, trend, residual = variability(x, [1999, 2000, 2001])
    np.testing.assert_allclose(sd, [1, 0])
    np.testing.assert_allclose(trend, [10, 0])
    np.testing.assert_allclose(residual, 0)
    assert np.isnan(cv(np.array(0.), np.array(0.)))
