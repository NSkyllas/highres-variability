"""Sample the Copernicus GLO-90 surface at land-cell centres."""

import numpy as np
import pandas as pd
import rasterio
import requests

from .coast import coast_distance
from .grid_daily import WORK, centres
from .process import land


def build():
    lat, lon = centres(land())
    elevation = np.full(len(lat), np.nan)
    tiles = WORK / "dem"
    tiles.mkdir(exist_ok=True, parents=True)
    for y, x in sorted(set(zip(np.floor(lat).astype(int), np.floor(lon).astype(int)))):
        key = f"Copernicus_DSM_COG_30_N{y:02}_00_E{x:03}_00_DEM"
        path = tiles / f"{key}.tif"
        if not path.exists():
            r = requests.get(
                f"https://copernicus-dem-90m.s3.amazonaws.com/{key}/{key}.tif", timeout=60
            )
            r.raise_for_status()
            path.write_bytes(r.content)
        with rasterio.open(path) as src:
            b = src.bounds
            ok = (lon >= b.left) & (lon < b.right) & (lat > b.bottom) & (lat <= b.top)
            rows, cols = rasterio.transform.rowcol(src.transform, lon[ok], lat[ok])
            elevation[ok] = src.read(1, masked=True)[rows, cols].filled(np.nan)
        print(key, ok.sum(), flush=True)
    print("missing", np.isnan(elevation).sum())
    distance = coast_distance(pd.DataFrame(dict(lat=lat, lon=lon)))
    np.savez(WORK / "geography.npz", elevation=elevation, coast=distance)


if __name__ == "__main__":
    build()
