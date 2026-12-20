"""Exploratory daily IDW reference from observations, independent of the KNMI grid files."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from .grid_check import geometry
from .scale import xy
from .exposure import DATA, YEARS, VARIABLES, reduce_daily
from .gauges import observed, locations
from .network import gauge_days
from .process import stations
from .validate import paired


def operator(p, sites):
    d, j = cKDTree(sites).query(p, k=min(12, len(sites)))
    weights = np.maximum(d, 0.1) ** -2
    weights[d > 110] = 0
    return csr_matrix(
        (weights.ravel(), j.ravel(), np.arange(0, j.size + 1, j.shape[1])),
        shape=(len(p), len(sites)),
    )


def interpolate(w, obs):
    x = np.empty((len(obs), w.shape[0]), "f4")
    for start in range(0, len(obs), 32):
        a = obs[start : start + 32]
        den = w @ np.isfinite(a).T.astype(float)
        num = w @ np.nan_to_num(a).T
        x[start : start + len(a)] = np.divide(
            num, den, out=np.full_like(num, np.nan), where=den > 0
        ).T
    return x


def build(variables):
    _, p = geometry()
    if "pr" in variables:
        gauges = locations()
        rain = gauge_days(observed())
        gauges = gauges.loc[rain.columns]
    for v in variables:
        prev = None
        for year in YEARS:
            dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
            if v == "pr":
                sites = gauges
                obs = rain.loc[dates].to_numpy()
            else:
                sites = stations(year)
                obs = next(x for var, x, _ in paired(year) if var == v)
            valid = np.isfinite(obs).any(0)
            w = operator(p, xy(sites.lon[valid], sites.lat[valid]))
            x = interpolate(w, obs[:, valid])
            np.savez(DATA / f"idw-{v}-{year}.npz", **reduce_daily(x, v, dates, prev))
            prev = x[-31:].copy()
            if v == "tas" and year == 2015:
                np.save(DATA / "idw-sample.npy", x[181])
            print(v, year, np.isfinite(x).mean(), flush=True)


if __name__ == "__main__":
    import sys

    build(sys.argv[1:] or VARIABLES)
