import numpy as np
import pandas as pd
from src.highres_variability.sequences import anomalies, first, runs, timing, opportunity
from src.highres_variability.spring_trial import window


def test_threshold_and_heat():
    t = np.array([25, 30, 30, 30, 25, 26, 24, 30])[:, None]
    length, n, heat = runs(t >= 25, t >= 30)
    assert (length[0], n[0], heat[0]) == (6, 2, 6)
    assert runs(t[:4] >= 25, t[:4] >= 30)[2][0] == 0
    assert first(t >= 30, 3)[0] == 1
    assert np.isnan(first(t >= 30, 4)[0])


def test_frost_windows():
    cold, longest = window(np.array([-1.0, 0.0, 1.0, np.nan])[:, None], 2)
    np.testing.assert_equal(cold[:, 0], [-1.0, 0.0, np.nan])
    np.testing.assert_equal(longest[:, 0], [1, 2, -1])


def test_timing_and_opportunities():
    d = pd.date_range("2000-01-01", "2000-12-31")
    x = np.full((366, 1), 10.0)
    x[250:] = 4
    m = timing(x, d)
    assert m["gdd250"][0] == 49 - 60
    assert m["length"][0] == 250
    assert np.isnan(m["spring"][0])
    x = np.full((8, 1), 6.0)
    p = np.zeros_like(x)
    p[2] = 1
    a = opportunity(x, x, p)
    assert (a["days"][0], a["longest"][0], a["spells"][0]) == (7, 5, 2)
    p[1] = np.nan
    assert np.isnan(opportunity(x, x, p)["days"][0])


def test_target_year_excluded():
    dates = pd.date_range("1990-01-01", "2001-12-31")
    x = np.ones((len(dates), 1, 3))
    x[dates.year == 2000] = 4
    a = anomalies(x, dates, 31)
    np.testing.assert_allclose(a[dates.year == 2000], 3)


def test_published_cue_and_window_counts():
    from src.highres_variability.sequences import OUT

    y = pd.read_csv(OUT / "years.csv").query("metric=='gdd250'")
    s = pd.read_csv(OUT / "spring_years.csv").query("days==14 and shift==0")
    moving = s.query("rule=='own_cue'").merge(y, on=["year", "station"], validate="one_to_one")
    assert len(moving) > 0
    for name in ("knmi", "chelsa", "era"):
        available = moving[name].notna()
        np.testing.assert_array_equal(
            moving.loc[available, name + "_start"], moving.loc[available, name]
        )
    fixed = s.query("rule=='fixed'")
    scores = (
        pd.read_csv(OUT / "spring_scores.csv")
        .query("days==14 and shift==0 and rule=='fixed' and case=='all'")
        .set_index("source")
    )
    for model in ("era", "chelsa"):
        assert len(fixed) == scores.loc[model, "years"]
        assert ((fixed.knmi_min < 0) & (fixed[model + "_min"] >= 0)).sum() == scores.loc[
            model, "false_safe"
        ]
