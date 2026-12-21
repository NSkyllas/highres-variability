import numpy as np
from src.highres_variability.ten import calculate, FIELDS, DATES
from src.highres_variability.ten_export import layers
from src.highres_variability.metrics import variability
from src.highres_variability.sequences import anomalies


def climate():
    a = np.full((1, 4, len(DATES)), 10.0, dtype="f4")
    a[:, 1] = 0
    a[:, 2] = 25
    a[:, 3] = 1
    return a


def test_thresholds_leap_dates_and_cross_year_runs():
    a = climate()
    a[0, 3, (DATES >= "1999-12-24") & (DATES <= "2000-01-08")] = 0
    z = calculate(a, False)[0]

    def field(w, k):
        return z[FIELDS.index((w, k))]

    assert field("annual", "rain")[10] == 358
    assert field("annual", "dry")[10] == 8
    assert field("annual", "frost")[0] == field("annual", "summer")[0] == 0
    assert field("annual", "warm_run")[10] == 366
    assert field("annual", "gdd250")[10] == -11
    assert field("djf", "dry")[10] == 16
    assert field("djf", "dry14")[10] == 100
    assert np.isnan(field("djf", "temp")[0])
    assert np.isnan(field("annual", "last")).all()
    assert np.isnan(field("annual", "lag1")).all()


def test_statistics_missingness_and_annual_boundaries():
    a = climate()
    a[0, 0] = np.random.default_rng(42).normal(size=len(DATES))
    a[0, 0, 3] = np.nan
    i = FIELDS.index(("annual", "temp"))
    z = calculate(a, False)[0]
    b = calculate(a)[0]
    assert b[i, 5] == 29 and b[FIELDS.index(("annual", "rain")), 5] == 30
    x = z[i, 1:]
    sd, trend, res = variability(x.astype(float), np.arange(1991, 2020))
    np.testing.assert_allclose(
        b[i, :5], [x.mean(), sd, res, trend, np.ptp(np.percentile(x, [25, 75]))], atol=1e-6
    )
    assert np.isnan(z[i, 0])
    an = anomalies(a[0, 0, :, None, None].astype(float), DATES, 31)
    expected = an[DATES.year == 2000].std(ddof=1)
    np.testing.assert_allclose(z[FIELDS.index(("annual", "anomaly_sd")), 10], expected, atol=1e-6)


def test_catalogue_and_coverage():
    rows = list(layers())
    assert len(set(q["name"] for q in rows)) == len(rows) == 1212
    a = climate()
    a[0, 1, DATES.year < 2001] = np.nan
    z = calculate(a)[0, FIELDS.index(("annual", "frost"))]
    assert z[5] == 19 and np.isnan(z[:5]).all()
