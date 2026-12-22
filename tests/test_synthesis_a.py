import numpy as np

from src.highres_variability import synthesis_a as s
from src.highres_variability.synthesis_a_impact import trend


def test_slopes_recover_a_lapse_rate_with_gaps():
    h = np.linspace(-1, 2, 40)
    y = np.stack([5.5 * h + 1, -2 * h], 1)
    y[:5, 0] = np.nan
    b, r2 = s.slopes(y, h)
    assert np.allclose(b, [5.5, -2]) and np.allclose(r2, 1)
    y[10:, 1] = np.nan
    assert np.isnan(s.slopes(y, h)[0][1])


def test_night_contrast_pools_years_and_covers_the_truth():
    rng = np.random.default_rng(1)
    sites, truth = 24, 1.5
    count = np.stack([rng.integers(0, 6, (sites, 30)), np.full((sites, 30), 150)]).astype(float)
    mean = np.stack([np.full((sites, 30), truth), np.zeros((sites, 30))]) + rng.normal(0, 0.3, (2, sites, 30))
    d = s.ratio_draws(mean * count, count, np.repeat(np.arange(8), 3))
    low, high = np.quantile(d, [0.025, 0.975])
    assert low < truth < high and high - low < 0.3


def test_trend_ignores_the_omitted_year():
    v = 0.05 * np.arange(30.0)[None] + 8
    v[0, 26] = np.nan
    assert np.allclose(trend(v), 0.5)


def test_groups_do_not_overlap():
    assert not (s.LOW & s.HIGH).any()
    assert (s.CHE & s.LOW).sum() == 36 and (s.CHE & s.HIGH).sum() == 12
