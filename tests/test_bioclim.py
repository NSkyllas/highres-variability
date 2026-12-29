import numpy as np

from src.highres_variability.bioclim import NAMES, bioclim


def test_bioclim_on_hand_computed_months():
    t = np.arange(1.0, 13.0)
    pr = np.full(12, 10.0)
    pr[5] = 100.0  # June
    v, pick = bioclim(t, t, pr)
    b = dict(zip(NAMES, v))
    assert b["bio1"] == 6.5 and b["bio2"] == 0
    assert np.isclose(b["bio4"], t.std())  # population SD, no factor 100
    assert b["bio5"] == 12 and b["bio6"] == 1 and b["bio7"] == 11
    assert b["bio10"] == 11 and b["bio11"] == 2  # quarters centred and wrapping
    assert b["bio12"] == 210 and b["bio13"] == 100 and b["bio14"] == 10
    assert b["bio16"] == 120 and b["bio17"] == 30
    assert pick["wettest"] == 4 and b["bio8"] == 5  # tie goes to the first quarter (centred on May)
    assert np.isclose(b["bio15"], 100 * pr.std() / pr.mean())
    assert b["bio18"] == 30 and b["bio19"] == 30  # warmest quarter centred on November, coldest on February
