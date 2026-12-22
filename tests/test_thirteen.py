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


def test_overlap_tolerance_fragmentation_and_merging():
    from src.highres_variability.thirteen_scores import scores, match

    a = scan([1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1], "dry")[0]
    b = scan([1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1], "dry")[0]
    v, _ = scores(a, b)
    assert (v["hits"], v["fragmented"], v["false_alarms"]) == (1, 1, 2)
    assert len(match(a, b, 1)[0]) == 2
    assert scores(b, a)[0]["merged"] == 1


def test_pooled_persistence_and_censoring():
    from src.highres_variability.thirteen_maps import pool, POOL

    a = np.r_[np.zeros(20), 1, np.zeros(7), 1, np.zeros(14), 1, np.zeros(3)]
    p = dict(zip(POOL, pool(*scan(a, "dry"))[0]))
    assert p["n"] == 2 and p["n7"] == 2 and p["pct14_given7"] == 50
    assert p["p50_days"] == 10.5
    p = dict(zip(POOL, pool(*scan([0, 0, 0], "dry"))[0]))
    assert p["n"] == 0 and np.isnan(p["pct14_given7"])


def test_extract_reads_one_series(tmp_path, monkeypatch):
    import h5py
    import pytest
    from src.highres_variability import thirteen_extract as module

    e, _ = scan([1, 0, 0, 1, 0, 1], "dry")
    with h5py.File(tmp_path / "stations.h5", "w") as f:
        f["station"] = np.array([b"260", b"260"])
        f["product"] = np.array([b"Station", b"CHELSA"])
        f["country"] = np.array([b"NLD", b"NLD"])
        f["lat"] = f["lon"] = np.array([52.0, 52.0])
        f["dry/offset"] = np.array([0, 0, len(e)])
        f["dry/events"] = e
    monkeypatch.setattr(module, "CACHE", tmp_path)
    assert module.extract("stations", "dry", "260").empty
    t = module.extract("stations", "dry", "260", "CHELSA")
    assert t.duration.tolist() == [2, 1]
    assert t.start.dt.strftime("%m-%d").tolist() == ["01-02", "01-05"]
    with pytest.raises(ValueError):
        module.extract("stations", "dry", "JUN")
