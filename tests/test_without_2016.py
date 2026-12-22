import numpy as np

from src.highres_variability.product_archive import DATES
from src.highres_variability.without_2016 import mask
from src.highres_variability.without_2016_maps import drop


def test_only_2016_is_removed_and_input_is_kept():
    x = np.ones((len(DATES), 2), "f4")
    y = mask(x)
    assert np.isnan(y[DATES.year == 2016]).all() and (y[DATES.year != 2016] == 1).all()
    assert np.isfinite(x).all()
    assert np.isnan(mask(x.T, 1)).sum() == 2 * 366


def test_winter_also_loses_the_year_holding_december_2016():
    x = np.ones((3, 30))
    assert np.isnan(drop(x, "son")).sum(1).tolist() == [1, 1, 1]
    assert np.flatnonzero(np.isnan(drop(x, "djf")[0])).tolist() == [26, 27]
