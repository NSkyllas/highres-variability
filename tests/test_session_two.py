import numpy as np
import pandas as pd

from src.highres_variability.session_two import calendar_days, summarise


def test_precipitation_interval_end_and_temperature_snapshot():
    hours = np.zeros((366*24+1, 14, 19))
    hours[0] = .002
    hours[24] = .003
    hours[25] = .004
    hours[-1] = .008
    assert calendar_days(hours, 1990, "tp")[:2, 0, 0].tolist() == [3, 4]
    temp = np.full((365*24, 14, 19), 273.15)
    temp[0] += 24
    np.testing.assert_allclose(calendar_days(temp, 1990, "t2m")[0], 1, atol=1e-10)


def test_same_years_and_sample_sd():
    a = pd.DataFrame(dict(metric="rain", station=[1, 1, 1, 2],
                          knmi=[1, 3, 500, 7], era5=[2, 6, np.nan, 3], chelsa=[1, 3, 1, 5]))
    sites, summary = summarise(a, minimum=2)
    assert list(sites.station) == [1]
    row = summary.iloc[0]
    assert row.station_years == 2 and row.chelsa_rmse == 0
    assert row.era5_sd_ratio == 2 and row.era5_bias == 2
    assert np.isclose(row.knmi_sd, np.sqrt(2))


def test_published_comparison():
    from src.highres_variability.session_two import OUT
    table = pd.read_csv(OUT/"annual.csv")
    sites, summary = summarise(table)
    expected = pd.read_csv(OUT/"summary.csv")
    pd.testing.assert_frame_equal(summary, expected, atol=1e-6)
    assert len(sites) == 31*5 + 29*4
    assert set(table.year) == set(range(1990, 2020))
    assert len(pd.read_csv(OUT/"range_check.csv")) == 10957
    assert pd.read_csv(OUT/"precipitation.csv").cell_days.sum() == 3*365*14*19
