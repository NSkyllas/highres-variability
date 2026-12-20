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
