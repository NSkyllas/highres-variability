import numpy as np
import pandas as pd

from src.highres_variability import spatial
from src.highres_variability.contrast_scores import pair_scores, weights, year_weights
from src.highres_variability.network import cell, gauge_days, OUT


def test_boundaries_and_date_labels():
    np.testing.assert_array_equal(cell(np.array([5.125, 5.126, 53.125])), [5, 5.25, 53])
    days = pd.Series([7, 9], index=pd.to_datetime(["1990-01-02", "2020-01-01"]))
    assert gauge_days(days).iloc[[0, -1]].tolist() == [7, 9]


def test_gauge_cutoff(monkeypatch):
    monkeypatch.setattr(spatial, "DATES", range(2))
    hourly = np.zeros((57, 14, 19))
    hourly[[8, 9, 32, 33, 56]] = 0.001
    np.testing.assert_allclose(spatial.precip_days(hourly, 8)[:, 0, 0], [2, 2])
    np.testing.assert_allclose(spatial.precip_days(hourly, 0)[:, 0, 0], [2, 2])
    hourly[8] += 0.003
    np.testing.assert_allclose(spatial.precip_days(hourly, 0)[:, 0, 0], [5, 2])
    np.testing.assert_allclose(spatial.precip_days(hourly, 8)[:, 0, 0], [2, 2])


def test_pair_scores_and_block_weights():
    x = np.array([[1.0, -1.0, 0.0, np.nan]])
    y = np.array([[1.0, 0.0, 0.0, np.nan]])
    scores = pair_scores(x, y)
    assert scores["sign"][0] == 0.5
    assert np.isclose(scores["rmse"][0], np.sqrt(1 / 3))
    assert np.isnan(pair_scores(x, y * 0)["r"][0])
    ids = pd.MultiIndex.from_arrays([["a", "a", "b"]], names=["cell"])
    np.testing.assert_allclose(weights(ids, True), [0.25, 0.25, 0.5])
    np.testing.assert_array_equal(year_weights(n=10).sum(axis=1), [30] * 10)


def test_same_cell_support_and_common_years():
    data = pd.read_csv(OUT / "contrasts.csv")
    gauges = data[data.network == "gauge"]
    assert gauges.nearest.eq(0).all() and gauges.nearest_utc.eq(0).all()
    assert gauges.cell.nunique() == 81
    assert not data.duplicated(["network", "metric", "a", "b", "year"]).any()
    assert data.groupby(["network", "metric", "a", "b"]).size().min() >= 20
    assert not data[["linear", "knmi", "chelsa"]].isna().any().any()
    scores = pd.read_csv(OUT / "scores.csv").query("case=='main'")
    assert scores.groupby(["network", "metric"]).pair_years.nunique().eq(1).all()
