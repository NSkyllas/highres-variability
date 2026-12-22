"""Check published CHELSA files directly for the 2016 fault, inside and outside the Alps."""

import os

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds

from .download import url
from .synthesis_a import save

PLACES = {"Alps": (7.5, 46.0), "Rocky Mountains": (-106.5, 39.5), "Andes": (-70.0, -33.5), "Himalaya": (86.5, 27.8),
          "Caucasus": (43.5, 43.0), "Netherlands": (5.5, 52.2)}


def main():
    rows = []
    for month, day in [(3, 15), (8, 15), (9, 2), (9, 4), (10, 15), (11, 15), (12, 15), (12, 28)]:
        for year in (2015, 2016, 2017):
            d = pd.Timestamp(year, month, day)
            with rasterio.open("/vsicurl/" + url("tas", d)) as r:
                for place, (lon, lat) in PLACES.items():
                    a = r.read(1, window=from_bounds(lon - 0.25, lat - 0.25, lon + 0.25, lat + 0.25, r.transform)).astype(float) / 10
                    # Local relief dominates temperature differences inside half a degree.
                    rows.append(dict(date=d.date(), year=year, day=f"{month:02d}-{day:02d}", place=place, spread=np.percentile(a, 95) - np.percentile(a, 5)))
    t = pd.DataFrame(rows)
    save("published-files", t)
    p = t.pivot(index=["place", "day"], columns="year", values="spread")
    p["ratio"] = p[2016] / p[[2015, 2017]].mean(axis=1)
    print(p.ratio.unstack().round(2).to_string())


def read(day):
    with rasterio.open("/vsicurl/" + url("tas", day)) as r:
        return {p: r.read(1, window=from_bounds(lon - 0.25, lat - 0.25, lon + 0.25, lat + 0.25, r.transform)).astype(float).ravel() / 10
                for p, (lon, lat) in PLACES.items() if p != "Netherlands"}


def daily(name="published-daily", start="2016-08-25", end="2016-12-31", years=(2015, 2017), months=(9, 10, 11, 12)):
    """Size of the local temperature pattern on each day, relative to normal days in the same places."""
    from concurrent.futures import ThreadPoolExecutor

    normal = [pd.Timestamp(y, m, 15) for y in years for m in months]
    days = list(pd.date_range(start, end))
    with ThreadPoolExecutor(6) as pool:
        found = dict(zip(normal + days, pool.map(read, normal + days)))
    rows = []
    for place in found[normal[0]]:
        base = np.mean([found[d][place] - found[d][place].mean() for d in normal], 0)
        for d in normal + days:
            rows.append(dict(date=d.date(), place=place, reference=d in normal, size=base @ (found[d][place] - found[d][place].mean()) / (base @ base)))
    t = pd.DataFrame(rows)
    save(name, t)
    q = t[~t.reference].pivot(index="date", columns="place", values="size")
    print(t[t.reference].groupby("place")["size"].agg(["min", "max"]).round(2))
    print("days above 1.5", (q > 1.5).sum().to_dict(), "all places", ((q > 1.5).all(axis=1)).sum())


if __name__ == "__main__":
    main()
    daily()
    daily("published-daily-2002", "2002-11-15", "2002-12-15", (2001, 2003), (11, 12))
