from datetime import date

import numpy as np

from src.highres_variability import earthhub as hub
from src.highres_variability.attribution import files


def test_interval_ends():
    assert hub.first_hour(date(1940, 1, 1)) == 7
    first = date(2000, 2, 16)
    start = hub.first_hour(first)
    assert hub.first_hour(date(2000, 3, 1)) == start+14*24
    for i, s in hub.ranges(first, 14):
        assert i*1080+s.start == start
        start += s.stop-s.start
    assert start == hub.first_hour(date(2000, 3, 1))


def test_cloud_window_across_chunks(tmp_path, monkeypatch):
    monkeypatch.setattr(hub, "CACHE", tmp_path)
    monkeypatch.setenv("HIGHRES_ERA5_WINDOWS", str(tmp_path/"windows"))
    start = date(1990, 1, 1)
    for i in [405, 406]:
        a = np.full((1080, 14, 19), i-130, dtype="f4")
        np.save(tmp_path/f"mn2t-{i}.npy", a)
    hub.export(None, "mn2t", start, 15)
    with np.load(files(1990, "MN2T")[0]) as data:
        assert data["source"].item() == hub.BASE+"mn2t"
        hourly = data["hourly"].reshape(-1, 14, 19)
        assert np.all(hourly[:161] == 275)
        assert np.all(hourly[161:] == 276)
    assert not files(1990, "MX2T")[0].exists()


def test_last_frost_and_missing_event():
    from src.highres_variability.precision import frost_changes

    a = np.full((365, 1, 1, 2), 275.)
    a[0] = 270
    b = a.copy()
    b[0, 0, 0, 1] = 275
    b[180, 0, 0, 0] = 270
    a[181] = 270
    result = frost_changes(a, b)
    assert result["paired_dates"] == result["changed_dates"] == result["one_missing"] == 1
    assert result["largest_shift"] == 180
    assert result["changed_days"] == 4
