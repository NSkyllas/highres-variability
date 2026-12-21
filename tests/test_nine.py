import numpy as np
import pandas as pd
from src.highres_variability.nine import correct, interval
from src.highres_variability.nine_sync import split, compare


def test_local_offset_and_ratio_use_only_training():
    d = pd.date_range("1999-01-01", "2000-12-31")
    a = np.full((len(d), 2, 3), 2.0)
    a[:, :, 1] = 4
    a[d.year == 2000, :, 1] = 900
    a[d.year == 2000, :, 2] = 3
    np.testing.assert_allclose(correct(a, d)[-1], 5)
    np.testing.assert_allclose(correct(a, d, True)[-1], 6)


def test_reconstruction_and_synchrony():
    x = np.random.default_rng(42).normal(size=(20, 365, 3))
    mu, s, y, r = split(x)
    np.testing.assert_allclose(mu + s + y[:, None] + r, x, atol=1e-12)
    np.testing.assert_allclose(r.mean(1), 0, atol=1e-12)
    corr, sd, err = compare(y, y + 3)
    np.testing.assert_allclose(corr, 1)
    np.testing.assert_allclose(sd, 0, atol=1e-12)
    np.testing.assert_allclose(err, 0, atol=1e-12)


def test_block_gain_direction_and_missing_years():
    a = np.zeros((20, 4, 3))
    a[:, :, 2] = 5
    a[:4, 0] = np.nan
    np.testing.assert_allclose(interval(a, np.array([0, 0, 1, 1])), [5, 5, 0, 0], atol=1e-8)
