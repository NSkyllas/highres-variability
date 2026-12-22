"""Station-centred terrain and spatial groups without using product scores."""

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.warp import transform

from .scale import blocks
from .swiss_archive import GRID, ROOT, sites

OUT = Path("results/session-7")


def sample(lon, lat):
    out = np.full(lon.shape, np.nan)
    for y, x in set(zip(np.floor(lat.ravel()).astype(int), np.floor(lon.ravel()).astype(int))):
        key = f"Copernicus_DSM_COG_30_N{y:02}_00_E{x:03}_00_DEM"
        path = ROOT / f"grid-comparison/dem/{key}.tif"
        ix = (np.floor(lat) == y) & (np.floor(lon) == x)
        if not path.exists():
            r = requests.get(
                f"https://copernicus-dem-90m.s3.amazonaws.com/{key}/{key}.tif", timeout=90
            )
            if r.status_code == 404:  # The dataset has no tiles for open sea.
                out[ix] = 0
                continue
            r.raise_for_status()
            path.write_bytes(r.content)
        with rasterio.open(path) as src:
            rr, cc = rasterio.transform.rowcol(src.transform, lon[ix], lat[ix])
            rr = np.clip(rr, 0, src.height - 1)
            cc = np.clip(cc, 0, src.width - 1)
            win = ((rr.min(), rr.max() + 1), (cc.min(), cc.max() + 1))
            out[ix] = src.read(1, window=win, masked=True).filled(np.nan)[
                rr - rr.min(), cc - cc.min()
            ]
    return out


def terrain(s):
    k = 111.2 * np.cos(np.deg2rad(s.lat))
    x, y = np.meshgrid(*[np.arange(-125, 126) * 0.2] * 2)
    d = np.hypot(x, y)
    z = sample(s.lon + x / k, s.lat + y / 111.2)
    a, b = (~GRID) @ (s.lon, s.lat)
    lon, lat = GRID @ (int(a) + 0.5, int(b) + 0.5)
    east, west, north, south = sample(
        s.lon + np.array([0.1, -0.1, 0, 0]) / k, s.lat + np.array([0, 0, 0.1, -0.1]) / 111.2
    )
    dx, dy = (east - west) / 200, (north - south) / 200
    row = {
        "slope": np.rad2deg(np.arctan(np.hypot(dx, dy))),
        "aspect": np.rad2deg(np.arctan2(-dx, -dy)) % 360 if dx or dy else np.nan,
    }
    for r in (1, 5, 10, 25):
        v = z[d <= r]
        row.update({f"sd{r}": v.std(), f"range{r}": np.ptp(v), f"tpi{r}": z[125, 125] - v.mean()})
    for name, l, t, width in [
        ("pixel", lon, lat, 1 / 120),
        ("coarse", round(s.lon * 4) / 4, round(s.lat * 4) / 4, 0.25),
    ]:
        m = (abs(s.lon + x / k - l) < width / 2) & (abs(s.lat + y / 111.2 - t) < width / 2)
        row[name + "_minus_station"] = z[m].mean() - s.height
    return row


def build():
    s = sites()
    s["band"] = np.select([s.height < 500, s.height < 1000], ["low", "middle"], "high")
    n = (
        pd.read_csv("results/session-6/sites.csv", dtype={"station": str})
        .query("country=='NLD' and network=='auto' and years>=20")
        .assign(band="NL")
    )
    q = pd.concat([s, n], ignore_index=True)
    q["block"] = blocks(np.array(transform(4326, 3035, q.lon.values, q.lat.values)).T / 1000, 50)
    q["fold"] = q.block % 5
    with rasterio.Env(GDAL_CACHEMAX=16000000):
        data = pd.DataFrame([terrain(r) for r in s.itertuples()])
    q.drop(columns=[str(y) for y in range(1990, 2020)]).join(data).to_csv(
        OUT / "sites.csv", index=False, float_format="%.5f"
    )


if __name__ == "__main__":
    build()
