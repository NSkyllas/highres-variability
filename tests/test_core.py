import numpy as np

from src.highres_variability import core
from src.highres_variability.ten import DATES


def test_summaries_recover_a_known_trend_and_shift():
    t = np.arange(30.0)
    noise = np.tile([0.5, -0.5], 15)
    v = (10 + 0.2 * t + noise)[None]
    s = core.summaries(v)
    assert np.isclose(s["mean"][0], 10 + 0.2 * 14.5)
    assert np.isclose(s["trend"][0], 10 * np.polyfit(t, v[0], 1)[0])
    assert abs(s["trend"][0] - 2.0) < 0.05
    early, late = v[0, :15].mean(), v[0, 15:].mean()
    assert np.isclose(s["shift"][0], (late - early) / v[0].std(ddof=1))
    assert s["detrended_sd"][0] < s["sd"][0]


def test_summaries_need_twenty_years_and_both_halves():
    v = np.full((2, 30), 1.0)
    v[0, :11] = np.nan  # 19 years
    v[1, 15:] = np.nan  # no late half
    s = core.summaries(v)
    assert np.isnan(s["mean"]).all()


def test_limits_on_known_values():
    n = len(DATES)
    x = np.zeros((1, 1, 4, n), "f4")
    x[0, 0, 2] = np.where(core.SUMMER, np.arange(n) % 100, 50)  # summer maxima 0..99
    x[0, 0, 3] = np.where(np.arange(n) % 2 == 0, (np.arange(n) // 2) % 100 + 1, 0)  # wet days 1..100
    lim = core.limits(x)
    assert abs(lim["hot_limit"][0, 0] - 89.1) < 1
    assert abs(lim["heavy_limit"][0, 0] - 95.05) < 1


def test_yearly_counts_frost_and_dry_spell():
    n = len(DATES)
    x = np.ones((1, 1, 4, n), "f4") * 5
    first = core.YEAR == 0
    x[0, 0, 1, np.flatnonzero(first)[:10]] = -1  # ten frost days in 1990
    x[0, 0, 3] = 2.0
    x[0, 0, 3, np.flatnonzero(first)[20:27]] = 0  # a seven-day dry spell in 1990
    z = core.yearly(x)
    assert z["frost"][0, 0, 0] == 10 and z["frost"][0, 0, 1] == 0
    assert z["dry"][0, 0, 0] == 7
    assert z["cold"][0, 0, 0] == -1
