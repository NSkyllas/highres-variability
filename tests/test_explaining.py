import numpy as np
import pandas as pd

from src.highres_variability import explaining as ex


def test_year_draws_are_three_year_blocks():
    w = ex.year_draws(50)
    assert w.shape == (50, 30)
    assert (w.sum(1) == 30).all()
    # each block of three years is drawn together
    assert (w[:, 0::3] == w[:, 1::3]).all() and (w[:, 1::3] == w[:, 2::3]).all()


def test_weighted_mean_and_sd_match_numpy_with_equal_weights():
    v = np.random.default_rng(1).normal(size=(4, 30))
    mask = np.ones_like(v, bool)
    mask[0, :5] = False
    mean, sd = ex.weighted(v, mask, np.ones((1, 30)))
    assert np.allclose(mean[0, 0], v[0, 5:].mean()) and np.allclose(sd[0, 0], v[0, 5:].std(ddof=1))
    assert np.allclose(mean[0, 1:], v[1:].mean(1)) and np.allclose(sd[0, 1:], v[1:].std(1, ddof=1))


def test_pairs_within_distance():
    g = pd.DataFrame(dict(lat=[52.0, 52.3, 53.0], lon=[5.0, 5.0, 5.0]))
    i, j, d = ex.pairs_of(g, km=50)
    assert list(zip(i, j)) == [(0, 1)]
    assert 30 < d[0] < 35


def test_small_uses_the_sd_band():
    assert ex.small("sd", 0.2) and not ex.small("sd", 0.3)
    assert ex.small("mean", 0.5) and not ex.small("mean", 0.6)
