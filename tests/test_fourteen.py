import numpy as np
import pandas as pd
from src.highres_variability.fourteen import calculate, shifted_days, FIELDS, INDEX, DATES


def runs(flag):
    s = pd.Series(np.asarray(flag, bool))
    return [len(g) for _, g in s[s].groupby((~s).cumsum()[s])]


def series(seed=1):
    r = np.random.default_rng(seed)
    day = DATES.day_of_year.to_numpy()
    tas = 9 - 11 * np.cos(2 * np.pi * (day - 15) / 365) + r.normal(0, 4, len(day))
    pr = np.where(r.random(len(day)) < 0.2, r.gamma(0.7, 12, len(day)), 0)
    return np.stack([tas, tas - 10, tas + 6, pr]).astype("f4")


def test_against_direct_pandas_reference():
    x = series()
    got = calculate(x[None])[0]
    df = pd.DataFrame(x.T, index=DATES, columns=["t", "lo", "hi", "p"])
    dry = df.p < 1
    length = dry.groupby((dry != dry.shift()).cumsum()).transform("size") * dry
    checked = 0
    for y in (1990, 1992, 2007, 2018):
        v = dict(zip(FIELDS, got[y - 1990]))
        gdd = (df.t[f"{y}-01-01":f"{y}-06-30"].astype(float) - 5).clip(lower=0).cumsum()
        cue = gdd.index[gdd >= 250][0]
        assert v["gdd250_date"] == (cue - pd.Timestamp(y, 3, 1)).days
        later = df.lo[cue + pd.Timedelta("1D") :].iloc[:60]
        np.testing.assert_allclose([v["gdd250_min14"], v["gdd250_min30"]], [later[:14].min(), later[:30].min()])
        assert v["gdd250_status"] == 1 + (later[:30] < 0).any()
        checked += (later[:30] < 0).any()
        s = slice(f"{y}-04-01", f"{y}-09-30")
        assert v["hot25_dry7"] == ((df.hi >= 25) & (length >= 7))[s].sum()
        ends = [t for t in df[s].index if dry[t] and not dry[t + pd.Timedelta("1D")] and length[t] >= 14]
        assert v["dry14_count"] == len(ends)
        rain = [df.p[t + pd.Timedelta("1D") :].iloc[:7].sum() for t in ends]
        np.testing.assert_allclose(v["dry14_rain7"], sum(rain), rtol=1e-5, atol=1e-4)
        for name, w in [
            ("apr_sep", df[s]),
            ("mam", df[f"{y}-03-01":f"{y}-05-31"]),
            ("moving", df[cue + pd.Timedelta("1D") :].iloc[:92]),
        ]:
            r = runs((w.t > 5) & (w.lo >= 0) & (w.p < 1))
            assert v[name + "_days"] == sum(r) and v[name + "_longest"] == max(r)
            assert v[name + "_q14"] == sum(a >= 14 for a in r)
            assert v[name + "_fit7"] == sum(a // 7 for a in r)
            assert v[name + "_longest_5mm"] == max(runs((w.t > 5) & (w.lo >= 0) & (w.p < 5)))
    assert checked


def constant(t=20.0):
    x = np.zeros((4, len(DATES)), "f4")
    x[0], x[1], x[2] = t, t - 10, t + 6
    return x


def test_missing_differs_from_absence_and_cue_day_frost_is_excluded():
    x = constant()
    a = dict(zip(FIELDS, calculate(x[None])[0, 1]))
    # 15 degree days accumulate daily, so 250 is reached on day 17.
    day = int(np.flatnonzero(DATES == "1991-01-17")[0])
    assert a["gdd250_date"] == 16 - 59 and a["gdd250_status"] == 1 and np.isnan(a["gdd250_wait"])
    x[1, day] = -5
    assert calculate(x[None])[0, 1, INDEX["gdd250_status"]] == 1
    x[1, day + 30] = -3
    a = dict(zip(FIELDS, calculate(x[None])[0, 1]))
    assert (a["gdd250_status"], a["gdd250_wait"], a["gdd250_min30"]) == (2, 30, -3)
    cold = dict(zip(FIELDS, calculate(constant(4)[None])[0, 1]))
    assert cold["gdd250_status"] == 0 and np.isnan(cold["gdd250_date"]) and np.isnan(cold["moving_days"])
    x[0, day] = np.nan
    assert np.isnan(calculate(x[None])[0, 1, INDEX["gdd250_status"]])


def test_one_interruption_is_bridged_once():
    x = constant()
    x[3] = 5
    start = int(np.flatnonzero(DATES == "1991-04-01")[0])
    for a, b in [(0, 6), (7, 12), (13, 16), (18, 27)]:
        x[3, start + a : start + b] = 0
    v = dict(zip(FIELDS, calculate(x[None])[0, 1]))
    assert (v["apr_sep_longest"], v["apr_sep_bridge"], v["apr_sep_spells"]) == (9, 12, 4)
    assert (v["apr_sep_q7"], v["apr_sep_fit7"], v["apr_sep_starts14"]) == (1, 1, 0)


def test_year_shift_keeps_the_calendar_day():
    for shift in (1, 7, 29):
        d = DATES[shifted_days(shift)]
        ordinary = ~((DATES.month == 2) & (DATES.day == 29))
        assert (d.month[ordinary] == DATES.month[ordinary]).all()
        assert (d.day[ordinary] == DATES.day[ordinary]).all()
        assert ((d.year - 1990) == (DATES.year - 1990 + shift) % 30).all()
    assert np.array_equal(shifted_days(0), np.arange(len(DATES)))
