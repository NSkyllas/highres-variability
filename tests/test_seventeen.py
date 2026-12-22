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


def test_error_owner():
    from src.highres_variability.seventeen_owner import assign

    assert assign(-30, -20, 0.4, (30, 5), 3) == "small error"
    assert assign(5, 15, 1.2, (30, 40), 3) == "added by CHELSA"
    assert assign(-15, -5, 1.2, (30, -20), 3) == "added by CHELSA"
    assert assign(-15, -5, 1.2, (30, 20), 3) == "ERA5's, partly repaired"
    assert assign(-4, 2, np.nan, (30, 29), 3) == "ERA5's, passed on"


def test_size_of_error():
    assert [S.size(q) for q in (0.5, 0.51, 1.0, 1.01)] == ["small", "moderate", "moderate", "large"]


def test_seasons_weigh_months_by_length():
    from src.highres_variability.seventeen_seasonal import seasons

    q = np.zeros((1, 3, 30, 12))
    q[:, :2, :, 11] = 31  # December only, minimum and maximum
    q[:, 2] = np.arange(12)
    x = seasons(q)[0, 1]  # 1991, no leap day
    np.testing.assert_allclose(x, [31 * 31 / 90, 0, 0, 0, 12, 9, 18, 27])


def test_parameter_register_matches_code():
    from pathlib import Path

    rows = [r.split("|")[1:-1] for r in Path("docs/parameters.md").read_text().splitlines() if r.startswith("|")][2:]
    assert len(rows) > 15
    for name, _, file, code, anchor, tested in ([c.strip() for c in r] for r in rows):
        assert code.strip("`") in Path("src/highres_variability", file.strip("`")).read_text(), name
        assert anchor.startswith(("Source", "Our data", "Judgement", "Convention", "Scale")) and tested, name
