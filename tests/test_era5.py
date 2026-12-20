from datetime import date

import numpy as np
import pandas as pd

from src.highres_variability.attribution import aggregate, differences, sample
from src.highres_variability.era5 import LAT, LON, request_info, jobs


def test_forecast_spans():
    assert len(jobs([1990])) == 84
    start, days, url = request_info(2000, 2, 16, "MN2T")
    assert start == date(2000, 2, 16) and days == 14
    assert "2000021606_2000030106" in url
    assert "2019121606_2020010106" in request_info(2019, 12, 16, "MX2T")[2]


def test_daily():
    x = np.arange(24).reshape(1, 24, 1, 1)
    assert np.isclose(aggregate(x+273.15, "tasmin"), 0)
    assert np.isclose(aggregate(x+273.15, "tasmax"), 23)
    assert np.isclose(aggregate(x+273.15, "tas"), 11.5)
    assert np.isclose(aggregate(np.ones_like(x)/3600, "pr"), 24)


def test_sampling():
    a = (LAT[:, None]+LON[None, :])[None, ...]
    sites = pd.DataFrame(dict(lat=[52.1], lon=[4.1]))
    assert np.isclose(sample(a, sites, "linear"), 56.2)
    assert np.isclose(sample(a, sites, "nearest"), 56)


def test_contrasts():
    result = differences(np.array([1., 2.]), np.array([3., 4.]), np.array([2., 1.]))
    assert result["era_bias"] + result["increment"] == result["chelsa_bias"] == 0
    assert result["delta_mae"] == -1


def test_forecast_window():
    from src.highres_variability.timing import daily_window
    x = np.arange(24*4).reshape(4, 24, 1, 1)+273.15
    np.testing.assert_allclose(daily_window(x, "tasmin", 0).ravel(), [18, 42])
    np.testing.assert_allclose(daily_window(x, "tasmin", 6).ravel(), [24, 48])
    np.testing.assert_allclose(daily_window(x, "tasmax", 0).ravel(), [41, 65])


def test_midnight_uses_previous_december(tmp_path, monkeypatch):
    from src.highres_variability import attribution
    previous = tmp_path / "dec.npz"
    current = tmp_path / "jan.npz"
    np.savez(previous, hourly=np.full((1, 24, 1, 1), 270.15))
    np.savez(current, hourly=np.full((2, 24, 1, 1), 275.15))
    monkeypatch.setattr(attribution, "files", lambda *_: [previous])
    results = dict(attribution.windows(2017, "tasmin", [current]))
    np.testing.assert_allclose(results[0].ravel(), [-3, 2])
    np.testing.assert_allclose(results[6].ravel(), [2, 2])


def test_endpoint_hours(tmp_path, monkeypatch):
    from src.highres_variability import attribution
    previous = tmp_path / "dec.npz"
    current = tmp_path / "jan.npz"
    np.savez(previous, hourly=np.arange(24).reshape(1, 24, 1, 1)+273.15)
    np.savez(current, hourly=np.arange(24, 48).reshape(1, 24, 1, 1)+273.15)
    monkeypatch.setattr(attribution, "files", lambda *_: [previous])
    results = dict(attribution.windows(2017, "tasmin", [current]))
    np.testing.assert_allclose([results[h].item() for h in [-1, 0, 6]], [17., 18., 24.])


def test_forecast_dap_grid_and_calendar():
    from src.highres_variability.era5 import decode
    import pytest

    def pack(x, dtype=">i4"):
        a = np.asarray(x, dtype=dtype)
        return np.array([a.size, a.size], dtype=">i4").tobytes()+a.tobytes()

    x = np.full((1, 24, 14, 19), 273.)
    data = (b"Float32 MN2T[forecast_initial_time = 2]\nData:\n" + pack(x, ">f4")
            + pack([1, 2]) + pack(range(1, 13)) + pack(LAT, ">f8")
            + pack(LON, ">f8") + pack([2000022906, 2000022918]))
    np.testing.assert_array_equal(decode(data, "MN2T", date(2000, 2, 29), 1), x)
    with pytest.raises(AssertionError):
        decode(data, "MN2T", date(2000, 2, 28), 1)
    with pytest.raises(ValueError):
        decode(data[:-1], "MN2T", date(2000, 2, 29), 1)


def test_cache_requires_boundary_and_correct_source(tmp_path):
    import pytest
    from src.highres_variability.era5_audit import inventory, verify

    with pytest.raises(FileNotFoundError, match="1989-12-16_MN2T"):
        inventory([1990], True, tmp_path)
    job = (1989, 12, 16, "MN2T")
    start, days, url = request_info(*job)
    path = tmp_path / f"era5/1989/{start}_MN2T.npz"
    path.parent.mkdir(parents=True)
    values = np.full((days, 24, len(LAT), len(LON)), 273, dtype=np.float32)
    np.savez(path, hourly=values, source=url)
    assert verify(job, tmp_path) == (16, 273, 273)
    np.savez(path, hourly=values, source="wrong")
    with pytest.raises(ValueError, match="Unexpected source"):
        verify(job, tmp_path)
