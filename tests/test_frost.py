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
