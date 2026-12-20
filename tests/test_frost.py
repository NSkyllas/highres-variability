import numpy as np
import pandas as pd

from src.highres_variability.frost import last_frost


def test_last_frost():
    for year in (1999, 2000):
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        x = np.zeros((len(dates), 4))
        x[dates.month == 7] = -1
        x[dates == f"{year}-03-02", 0] = -.1
        x[0, 1] = -1
        x[3, 1] = np.nan
        x[dates == f"{year}-02-28", 2] = -1
        days, complete = last_frost(x, dates)
        assert days[0] == 1
        assert np.isnan(days[1]) and not complete[1]
        assert days[2] == (-2 if year == 2000 else -1)
        assert np.isnan(days[3]) and complete[3]


def test_common_years():
    from src.highres_variability.frost_sources import summary
    x = pd.DataFrame({"start_utc": 0, "station": 260, "method": "linear",
                      "knmi": [2, 4, 6, 8], "era": [1, 3, 5, np.nan], "chelsa": [2, 4, 6, 20],
                      "knmi_count": [1, 3, 2, 1], "era_count": [3, 2, 1, 0],
                      "chelsa_count": [1, 3, 2, 2]})
    row = summary(x, minimum=3).iloc[0]
    assert row.era_missed == 1 and row.paired_dates == 3
    assert row.chelsa_bias == 0 and row.era_bias == -1
    assert summary(x, minimum=4).empty
