import numpy as np
import pandas as pd
import pytest

from src.highres_variability import seventeen as S
from src.highres_variability import seventeen_monthly as M
from src.highres_variability import seventeen_reanalysis as R
from src.highres_variability.reanalysis_archive import bilinear, dods


def test_skill_is_one_for_a_perfect_product_and_zero_for_the_alternative():
    alt, w = np.array([1.0, 2.0, 3.0]), np.ones((5, 3))
    assert S.skill(np.zeros(3), alt, w)[0] == 1
    assert S.skill(alt, alt, w) == pytest.approx((0, 0, 0))


def test_leave_block_never_uses_the_own_block():
    v, b = np.array([1.0, 1.0, 5.0, 7.0]), np.array([0, 0, 1, 1])
    np.testing.assert_allclose(S.leave_block(v, b), [6, 6, 1, 1])


def test_month_sums_marks_incomplete_months():
    a = np.ones(len(S.DATES))
    a[3] = np.nan
    m = S.month_sums(a)
    assert np.isnan(m[0]) and m[1] == 28 and len(m) == 360


def test_hit_rates_perfect_product():
    rng = np.random.default_rng(1)
    o = rng.random((2, len(S.DATES))) < 0.1
    d, chance = S.hit_rates(o, o[:, None], np.ones_like(o))
    assert d[0] == 1 and chance[0] == pytest.approx(0.1, abs=0.03)


def test_rescale_keeps_days_and_takes_monthly_totals():
    rng = np.random.default_rng(2)
    rain = rng.gamma(0.3, 5, (1, len(S.DATES))) * (rng.random((1, len(S.DATES))) < 0.5)
    target = rng.gamma(0.3, 5, (1, len(S.DATES)))
    y = R.rescale(rain, target)
    np.testing.assert_allclose(S.month_sums(y), S.month_sums(target), rtol=1e-6)
    np.testing.assert_array_equal(y == 0, rain == 0)


@pytest.mark.parametrize("errors, half, label", [
    ([10, 9, 6], 1, "common"), ([10, 9, 4], 1, "mixed"), ([10, 1, -2], 1, "specific to ERA5"), ([10, -9, 9], 1, "mixed"), ([0.5, 9, 9], 1, "too small to judge")])
def test_owner(errors, half, label):
    assert R.owner(errors, half) == label


def test_bilinear_reproduces_a_plane():
    lat, lon = np.arange(42, 54, 0.5), np.arange(1, 16, 0.625)
    s = pd.DataFrame(dict(lat=[43.21, 50.0], lon=[3.3, 14.9]))
    a = (2 * lat[:, None] + 3 * lon[None])[None]
    np.testing.assert_allclose(bilinear(a, lat, lon, s)[0], 2 * s.lat + 3 * s.lon)


def test_dods_reads_big_endian_and_rejects_other_lengths():
    v = np.arange(6, dtype=">f4")
    raw = b"Dataset {} x;\nData:\n" + np.array([6, 6], ">u4").tobytes() + v.tobytes()
    np.testing.assert_array_equal(dods(raw, (2, 3)), v.reshape(2, 3))
    with pytest.raises(AssertionError):
        dods(raw, (2, 2))


def test_ridge_recovers_a_line_without_penalty():
    x = np.random.default_rng(3).normal(size=(50, 2))
    y = 1 + x @ [2, -1]
    np.testing.assert_allclose(M.ridge(x, y, x[:5], penalty=0), y[:5])


def test_error_owner_and_other_foundation():
    from src.highres_variability.seventeen_foundation import assign, verdict

    assert assign(30, 5, -30, -20, 100, False, (30, 5), 3) == "small error"
    assert assign(30, 40, 5, 15, 100, False, (30, 40), 3) == "added by CHELSA"
    assert assign(30, 20, -15, -5, 100, False, (30, -20), 3) == "added by CHELSA"
    assert assign(30, 20, -15, -5, 100, False, (30, 20), 3) == "ERA5's, partly repaired"
    assert assign(30, 29, -4, 2, 100, False, (30, 29), 3) == "ERA5's, passed on"
    assert assign(1.5, 0.4, -2, -1, 8, True, (1.5, 0.4), 0.1) == "small error"
    assert verdict(10, 8, -3, -1) == "better"
    assert verdict(10, 9.5, -0.8, -0.2) == "no clear difference"
    assert verdict(10, 12, 1, 3) == "worse"
