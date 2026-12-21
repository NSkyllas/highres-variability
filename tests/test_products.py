import numpy as np

from src.highres_variability.product_ranges import Remote
from src.highres_variability.product_scores import intervals, overlap, stats


def test_ties_split_extreme_year_membership():
    x = np.arange(20, dtype=float)
    y = x.copy()
    y[-3:] = 20
    a = np.column_stack([x, x, y, -x])
    np.testing.assert_allclose(overlap(a), [1, 2 / 3, 0])


def test_sd_separate_from_offset():
    x = np.cos(np.arange(30))
    s = stats(np.column_stack([x, x + 5, x * 2]), np.arange(30))
    np.testing.assert_allclose(s["sd_error"], [0, x.std(ddof=1)], atol=1e-10)
    np.testing.assert_allclose(s["bias"][0], 5)


def test_joint_constant_interval():
    x = np.full((30, 4), 2.0)
    x[:5, 0] = np.nan
    x[:15, 1] = np.nan
    np.testing.assert_allclose(intervals(x, np.array([1, 1, 2, 3])), [2, 2])


def test_cached_range_seek():
    f = Remote.__new__(Remote)
    f.length = 8
    f.pos = 0
    f.buffers = [(0, b"abcdefgh")]
    f.seek(-4, 2)
    assert f.read(3) == b"efg"
    assert f.tell() == 7
    f.client = type("Mock", (), {"close": lambda self: None})()
    f.close()


def test_shorter_w5_draws():
    from src.highres_variability.contrast_scores import year_weights

    w = year_weights(n=20, years=27)
    assert w.shape == (20, 27)
    np.testing.assert_array_equal(w.sum(1), 27)


def test_swiss_forecast_window_across_chunks(tmp_path, monkeypatch):
    from src.highres_variability import swiss_edh

    monkeypatch.setattr(swiss_edh, "DIR", tmp_path)
    for i in range(2):
        values = np.arange(swiss_edh.HOURS, dtype="f4") + i * swiss_edh.HOURS
        np.save(tmp_path / f"mn2t-{i}.npy", values)
    np.testing.assert_allclose(swiss_edh.window("mn2t", 1078, 1082), np.arange(1078, 1082) - 273.15)
