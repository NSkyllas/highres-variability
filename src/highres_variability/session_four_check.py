"""Checks of the official KNMI comparison: raw files, the year 2016, and two references for the stations."""

import netCDF4 as nc
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from .exposure import OUT, YEARS
from .grid_check import geometry
from .knmi_grids import ARCHIVE, filename
from .scale import stack, xy
from .seventeen import panel
from .sixteen import stations

RAW = [("Rd1", "pr", "annual_rain", lambda a: a.sum(0)), ("Tx1", "tasmax", "annual_summer", lambda a: (a >= 25).sum(0)), ("Tn1", "tasmin", "annual_frost", lambda a: (a < 0).sum(0))]
KEYS = [("tas", "temp"), ("tas", "gdd5"), ("tasmin", "frost"), ("tasmin", "cold"), ("tasmin", "last"), ("tasmin", "ffp"), ("tasmax", "hot"), ("tasmax", "summer"), ("pr", "rain"), ("pr", "rx1"), ("pr", "rx5"), ("pr", "dry")]


def from_raw(q, cell, year=2003):
    """One year from the original files at the nearest KNMI cell, without the project's sampling code."""
    rows = []
    for product, v, key, reduce in RAW:
        days = []
        for d in pd.date_range(f"{year}-01-01", f"{year}-12-31"):
            with nc.Dataset(ARCHIVE / product / filename(product, d)) as ds:
                x, y = [np.asarray(ds[k][:], float) / 1000 for k in ("x", "y")]
                a = np.ma.filled(ds["prediction"][0].astype(float), np.nan)
                days.append([a[abs(y - t[1]).argmin(), abs(x - t[0]).argmin()] for t in q])
        a = np.array(days)
        m = np.where(np.isfinite(a).all(0), reduce(a), np.nan)
        k = stack("knmi", v, key)[year - YEARS[0]][cell]
        rows.append(dict(quantity=key, year=year, stations=np.isfinite(m + k).sum(), raw=np.nanmean(m), project=np.nanmean(k), median_gap=np.nanmedian(abs(m - k)), largest_gap=np.nanmax(abs(m - k))))
    return rows


def without_2016():
    rows, years = [], np.array(list(YEARS))
    for v, name in KEYS:
        o, c, e = [stack(s, v, f"annual_{name}") for s in ("knmi", "chelsa", "era")]
        for label, keep in (("all years", years > 0), ("without 2016", years != 2016)):
            ok = np.isfinite(o + c + e)[keep]
            a, b = [np.where(ok, abs(z[keep] - o[keep]), np.nan) for z in (c, e)]
            good = ok.sum(0) >= 20
            a, b = np.nanmean(a[:, good], 0), np.nanmean(b[:, good], 0)
            rows.append(dict(quantity=name, years=label, cells=good.sum(), chelsa_error=a.mean(), era5_error=b.mean(), percent_chelsa_closer=100 * (a < b).mean()))
    return rows


def references(s, distance, cell):
    """Yearly averages at the same stations and years from both references and both products."""
    z, rows = panel("NLD", s), []
    for v, key, name in (("pr", "annual_rain", "rain"), ("tasmax", "annual_summer", "warm_days"), ("tasmin", "annual_frost", "frost_days")):
        m, x = stack("knmi", v, key)[:, cell].T, z[name]
        ok = np.isfinite(x[:, 0]) & np.isfinite(m) & (distance <= 3)[:, None]
        use = np.flatnonzero(ok.sum(1) >= 20)
        mean = lambda a: np.array([a[i, ok[i]].mean() for i in use])
        o, g, c, e = mean(x[:, 0]), mean(m), mean(x[:, 1]), mean(x[:, 2])
        rows.append(dict(quantity=name, stations=len(use), station=o.mean(), knmi_map=g.mean(), chelsa=c.mean(), era5=e.mean(), map_higher_at=(g > o).sum(),
                         chelsa_error_station=abs(c - o).mean(), chelsa_error_map=abs(c - g).mean(), era5_error_station=abs(e - o).mean(), era5_error_map=abs(e - g).mean()))
    return rows


def main():
    s = stations()
    g = s[s.country == "NLD"]
    q = np.asarray(xy(g.lon, g.lat))
    distance, cell = cKDTree(geometry()[1]).query(q)
    for name, rows in (("check-raw", from_raw(q, cell)), ("check-2016", without_2016()), ("references", references(s, distance, cell))):
        t = pd.DataFrame(rows)
        t.to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")
        print(t.round(2).to_string())


if __name__ == "__main__":
    main()
