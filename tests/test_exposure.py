import numpy as np
import pandas as pd
from src.highres_variability.exposure import reduce_daily
from src.highres_variability.knmi_grids import filename


def test_frost_boundaries_and_seasons():
    d = pd.date_range("2000-01-01", "2000-12-31")
    x = np.ones((366, 2))
    x[[60, 300], 0] = -1
    s = reduce_daily(x, "tasmin", d, np.zeros((31, 2)))
    assert s["annual_last"][0] == 0
    assert s["annual_ffp"][0] == 239
    assert np.isnan(s["annual_ffp"][1])
    assert s["mam_frost"][0] == 1
    assert s["djf_frost"][0] == 0
    g = reduce_daily(x + 6, "tas", d)
    assert g["annual_gdd5"][1] == 732
    assert "djf_temp" not in g


def test_knmi_filename():
    assert filename("Rd1", pd.Timestamp("1999-12-31")).endswith(
        "19991231T080000_20000101T080000_0005.nc"
    )


def test_idw_missing_and_coverage():
    from src.highres_variability.station_surface import interpolate, operator

    w = operator(np.array([[0, 0], [500, 0]]), np.array([[-1, 0], [1, 0]]))
    x = interpolate(w, np.array([[1.0, 3.0], [np.nan, 2.0]]))
    np.testing.assert_array_equal(x[:, 0], [2.0, 2.0])
    assert np.isnan(x[:, 1]).all()


def test_paired_grid_scores():
    from src.highres_variability.added_value import compare

    t = np.arange(1990, 2020)
    y = np.column_stack([np.arange(30.0), np.arange(30.0)])
    a = y.copy()
    b = y + 1
    a[:11, 1] = np.nan
    s = compare(y, a, b, t)
    assert s["av_mae"][0] == 1
    assert np.isnan(s["av_mean"][1])
    assert s["years"][1] == 19
    assert s["obs_resid"][0] < 1e-6
    np.testing.assert_allclose(s["era_r"][0], 1)


def test_area_and_temporal_blocks():
    from src.highres_variability.scale import aggregate, interval
    from scipy.sparse import csr_matrix

    w = csr_matrix([[1, 2], [0, 0]])
    a = aggregate(w, np.array([[1.0, 4.0], [1.0, np.nan]]))
    np.testing.assert_allclose(a[:, 0], [3.0, 1.0])
    assert np.isnan(a[:, 1]).all()
    np.testing.assert_allclose(interval(np.ones((30, 3)), np.arange(3)), 1)


def test_schedule_complete_and_unique():
    from src.highres_variability.knmi_grids import schedule

    rows = list(schedule())
    assert len(set(rows)) == len(rows) == 43828
    assert len({d for _, d in rows[:80]}) == 20


def test_revision_selection(monkeypatch, tmp_path):
    from src.highres_variability import knmi_grids as k

    d = pd.Timestamp("2018-01-15")
    expected = k.preferred("Tg1", d)
    revision = expected.replace("_0005.nc", "_0006.nc")
    choices = k.revisions([revision, k.preferred("Tn1", d), "../" + expected])
    monkeypatch.setattr(k, "ARCHIVE", tmp_path)
    monkeypatch.setattr(k, "listing", lambda product: choices)
    assert k.filename("Tg1", d) == revision
    assert k.filename("Tg1", d + pd.Timedelta(days=1)) != revision
    choices[expected[:-7]].add(expected)
    assert k.filename("Tg1", d) == expected


def test_memory_wait(monkeypatch, tmp_path):
    from src.highres_variability import memory

    path = tmp_path / "meminfo"
    path.write_text("MemAvailable: 524288 kB\n")
    waits = []

    def recover(seconds):
        waits.append(seconds)
        path.write_text("MemAvailable: 1048576 kB\n")

    monkeypatch.setattr(memory.time, "sleep", recover)
    memory.wait_for_ram(1024, path)
    assert waits == [30]
