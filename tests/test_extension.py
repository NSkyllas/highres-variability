import numpy as np
from src.highres_variability.extension_scores import monthly, reduce_months, indices, MONTHS
from src.highres_variability.extension_maps import blocks
from rasterio.transform import from_origin


def test_leap_months_weighted_and_strict():
    a = np.ones((10957, 1))
    a[0] = np.nan
    z = monthly(a, True)
    assert np.isnan(reduce_months(z, True)[0, 0])
    assert reduce_months(z, True, True)[0, 0] == 92
    assert reduce_months(z, True)[2, 0] == 366
    b = np.asarray(MONTHS.month == 2, float)
    np.testing.assert_allclose(reduce_months(b)[:3], [28 / 365, 28 / 365, 29 / 366])


def test_common_grid_and_strict_blocks():
    tr = from_origin(3, 54, 1 / 24, 1 / 24)
    r, c = np.array([0, 24, 215]), np.array([2, 31, 191])
    lon, lat = tr @ (c + 0.5, r + 0.5)
    i, j = indices("WorldClim", lon, lat)
    np.testing.assert_array_equal(i, r)
    np.testing.assert_array_equal(j, c)
    a = np.arange(49, dtype=float).reshape(7, 7)
    assert blocks(a, 3, 3) == 24
    a[1, 1] = np.nan
    assert np.isnan(blocks(a, 3, 3))


def test_neighbour_contrast_removes_fixed_offsets():
    from src.highres_variability.extension_local import contrast

    x = np.arange(30, dtype=float)
    a = np.column_stack([x, x + 5, np.ones(30), -x])
    np.testing.assert_allclose(contrast(a), [1, 0, -3])
    assert contrast(np.ones_like(a)) is None
