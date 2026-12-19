import numpy as np
import pandas as pd

from src.highres_variability.sensitivity import temporal, longest


def test_threshold_and_missing():
    x = np.array([[.4, .4], [.5, np.nan], [1., 1.], [1.9, 2.]])
    assert [longest(x, t)[0] for t in [.5, 1, 2]] == [1, 2, 4]
    assert np.isnan(longest(x, 2)[1])


def test_calendar():
    days = pd.date_range("2000-01-01", "2000-12-31")
    t = temporal(np.full((366, 1), 6.), days, "tas")
    assert t["gdd5"][0] == 366
    assert t["jan_feb"][0] == 60*6
    assert t["apr_sep"][0] == 183*6
