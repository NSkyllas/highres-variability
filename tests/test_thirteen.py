import numpy as np
from src.highres_variability.thirteen import scan, aggregate, DATES


def test_missing_breaks_runs_and_waits():
    e, _ = scan([0, 1, 0, np.nan, 0, 1, 0, 1], "dry")
    assert e["flags"].tolist() == [1, 2, 1, 0]
    assert e["gap"].tolist() == [-1, 1, -1, 1]
    b, _ = scan([0, 1, 0, np.nan, 0, 1, 0, 1], "dry", bridge=True)
    assert b["interruptions"].tolist() == [1, 1]
    assert b["active"].tolist() == [2, 2]
    assert b["severity"].tolist() == [2, 2]


def test_cross_year_and_absence():
    x = np.ones((1, len(DATES)), dtype="f4")
    x[0, 363:368] = 0
    x[0, 740] = np.nan
    e, o = scan(x, "dry")
    assert len(e) == 1
    a = aggregate(x, e, o)[0, 0]
    assert list(a[:2, 1]) == [1, 0]
    assert list(a[:2, 2]) == [2, 3]
    assert a[0, 5] == 5 and a[0, 9] == 2
    assert np.isnan(a[2, 1]) and a[3, 1] == 0 and np.isnan(a[3, 7])


def test_local_heat_and_extrema():
    v = [24, 25, 30, 30, 30, 25, 24]
    e, _ = scan(v, "heatwave")
    assert len(e) == 1 and e[0]["severity"] == 15
    assert not len(scan(v, "heatwave", alt=6)[0])
    e, _ = scan([0, -1, -5, 0], "frost", np.array([[0, 4, 8, 0]]))
    assert tuple(e[["peak", "mean", "severity", "flags"]][0]) == (-5, -3, 6, 12)
