import numpy as np

from src.highres_variability import weather
from src.highres_variability.ten import DATES


def test_departures_remove_the_seasonal_cycle_and_offset():
    t = 2 * np.pi * np.asarray(DATES.day_of_year) / 365.25
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 2, len(t))
    a = 10 + 8 * np.cos(t) + noise
    d = weather.departures(np.stack([a, a + 5]))
    assert np.allclose(d[0], d[1])  # a constant offset does not enter
    assert abs(d[0].std() - 2) < 0.05 and abs(d[0].mean()) < 1e-6


def test_lag_one_of_an_ar1_series():
    rng = np.random.default_rng(2)
    x = np.zeros(20000)
    for i in range(1, len(x)):
        x[i] = 0.6 * x[i - 1] + rng.normal()
    assert abs(weather.lag_one(x[None])[0] - 0.6) < 0.02


def test_weighted_median_with_equal_weights_is_the_median():
    e = np.array([3.0, 1.0, 2.0, 5.0, 4.0])
    assert weather.weighted_median(e, np.ones((1, 5)))[0] == 3.0
