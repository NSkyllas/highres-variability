import numpy as np
import pandas as pd

from src.highres_variability.swiss_archive import GRID
from src.highres_variability.swiss_panel import era, reduce, stencil
from src.highres_variability.swiss_scores import station_stats


def test_stencil_and_bilinear_linear_surface():
    site = pd.DataFrame({"lon": [7.35, 8.01], "lat": [46.93, 47.02]})
    r, c = stencil(site)
    assert r.shape == (2, 28)
    lat, lon = np.meshgrid(45.25 + np.arange(12) / 4, 5.5 + np.arange(23) / 4, indexing="ij")
    a = era((lat + 2 * lon)[None], r, c)
    x, y = GRID @ (c + 0.5, r + 0.5)
    np.testing.assert_allclose(a[0], reduce(y + 2 * x), atol=0.00001)


def test_matched_spread_and_bias():
    years = np.delete(np.arange(1990, 2020), [3, 12])
    obs = np.sin(years)
    q = station_stats(np.column_stack([obs, obs + 3, obs * 2]), years)
    np.testing.assert_allclose(q["mae"][0], 3)
    np.testing.assert_allclose(q["sd_error"], [0, np.std(obs, ddof=1)], atol=1e-10)
    np.testing.assert_allclose(q["resid_error"], [0, q["resid_obs"]], atol=1e-10)
    np.testing.assert_allclose(q["r"], 1)


def test_spread_gain_rewards_matching_variability_even_with_bias():
    from src.highres_variability.swiss_spread import spread

    y = np.arange(30, dtype=float)
    a = np.stack([y, y + 20, y * 2], axis=1)[:, None, :]
    a[:3, 0, 1] = np.nan
    result = spread(a, np.array([7]))
    np.testing.assert_allclose(result["gain"], y[3:].std(ddof=1))
    assert result["low"] > 0
