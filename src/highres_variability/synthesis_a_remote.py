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


if __name__ == "__main__":
    main()
