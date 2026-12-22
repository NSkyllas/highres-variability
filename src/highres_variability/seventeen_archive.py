"""Monthly products at the stations of all four regions, for Session 17."""

from concurrent.futures import ProcessPoolExecutor
import shutil
import tempfile
import zipfile

import h5py
import numpy as np
import pandas as pd
import rasterio

from .download import ROOT
from .memory import wait_for_ram
from .product_ranges import Remote

CACHE = ROOT / "session17"
OLD = ROOT / "ext8"
SITES = pd.read_csv("results/session-16/stations.csv", dtype={"station": str})
FIELDS = {"tmin": ("tmin", "tmin"), "tmax": ("tmax", "tmax"), "prec": ("prec", "ppt")}  # ours: (WorldClim, TerraClimate)
WINDOWS = {"DEC": (9.7, 15.3, 50.0, 53.2), "FRM": (1.5, 7.9, 42.2, 45.2)}
URL = "https://thredds.northwestknowledge.net/thredds/fileServer/TERRACLIMATE_ALL/data/TerraClimate_{}_{}.nc"


def worldclim(v):
    """Monthly values of the 2.5-minute cell containing each station, read from the stored archives."""
    path = CACHE / f"WorldClim-{v}.npy"
    if path.exists():
        return
    out = []
    lonlat = list(zip(SITES.lon, SITES.lat))
    for y in (1990, 2000, 2010):
        name = f"wc2.1_cruts4.09_2.5m_{FIELDS[v][0]}_{y}-{y + 9}"
        with zipfile.ZipFile(OLD / f"{name}.zip") as z:
            members = [f"{name[:-9]}{i}-{m:02}.tif" for i in range(y, y + 10) for m in range(1, 13)]
            assert members == sorted(n for n in z.namelist() if n.endswith(".tif"))
            for n in members:
                with tempfile.NamedTemporaryFile(dir=CACHE) as tmp, z.open(n) as src:
                    shutil.copyfileobj(src, tmp, 1048576)
                    tmp.flush()
                    with rasterio.Env(GDAL_CACHEMAX=16000000), rasterio.open(tmp.name) as f:
                        out.append(np.ma.vstack(list(f.sample(lonlat, masked=True))).ravel().astype("f4").filled(np.nan))
        print("WorldClim", v, y, flush=True)
    np.save(path, np.stack(out))


def fetch(job):
    v, y = job
    path = CACHE / f"terra-{v}-{y}.npz"
    if path.exists():
        return
    wait_for_ram(1200)
    key, out = FIELDS[v][1], {}
    with Remote(URL.format(key, y)) as r, h5py.File(r) as f:
        assert f.attrs["version"] == b"v1.1"
        x, lat, a = f["lon"][:], f["lat"][:], f[key]
        for c, (w, e, s, n) in WINDOWS.items():
            i, j = np.where((x > w) & (x < e))[0], np.where((lat > s) & (lat < n))[0]
            d = a[:, j[0] : j[-1] + 1, i[0] : i[-1] + 1].astype("f4")
            d[d == a.attrs["_FillValue"]] = np.nan
            out |= {f"{c}-x": x[i], f"{c}-y": lat[j], f"{c}-data": d * a.attrs["scale_factor"] + a.attrs["add_offset"]}
        t = pd.to_datetime(f["time"][:], unit="D", origin="1900-01-01")
        assert len(t) == 12 and (t.year == y).all()
    np.savez(path, **out)


def terraclimate():
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(fetch, [(v, y) for y in range(1990, 2020) for v in FIELDS]))
    for v, (_, key) in FIELDS.items():
        out = np.full((360, len(SITES)), np.nan, "f4")
        for k, y in enumerate(range(1990, 2020)):
            with np.load(OLD / f"TerraClimate_{key}_{y}.npz") as a, np.load(CACHE / f"terra-{v}-{y}.npz") as b:
                for c, g in SITES.groupby("country"):
                    x, lat, d = (b[f"{c}-x"], b[f"{c}-y"], b[f"{c}-data"]) if c in WINDOWS else (a["x"], a["y"], a["data"])
                    i, j = abs(x[:, None] - g.lon.values).argmin(0), abs(lat[:, None] - g.lat.values).argmin(0)
                    out[12 * k : 12 * k + 12, g.index] = d[:, j, i]
        np.save(CACHE / f"TerraClimate-{v}.npy", out)
    print("TerraClimate done", flush=True)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    terraclimate()
    for v in FIELDS:
        worldclim(v)
