import numpy as np
import pytest
from src.highres_variability.grid_daily import weights, LAT, LON
from src.highres_variability.grid_comparison import aligned


def test_bilinear_surface():
    lat = np.array([LAT[0], LAT[1] - 0.12, LAT[-1]])
    lon = np.array([LON[0], LON[1] + 0.07, LON[-1]])
    w = weights(lat, lon)
    np.testing.assert_allclose(w @ (LAT[:, None] * LON).ravel(), lat * lon)
    np.testing.assert_allclose(w.sum(axis=1), 1)
    with pytest.raises(ValueError):
        weights(lat + 1, lon)


def test_shared_years():
    a = np.arange(42.0, dtype=float).reshape(21, 2)
    b = a + 5
    a[0, :] = np.nan
    b[1, 1] = np.nan
    (c, s), (e, t), n = aligned(a, b)
    np.testing.assert_array_equal(n, [20, 19])
    assert np.isnan(c[1]) and np.isnan(t[1])
    assert e[0] - c[0] == 5
    assert s[0] == t[0] == np.std(a[1:, 0], ddof=1)
