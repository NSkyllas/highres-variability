"""E-OBS station series and a separate matching WorldClim normal period."""

from shutil import copyfileobj
from zipfile import ZipFile

import netCDF4 as nc
import numpy as np
import pandas as pd
import rasterio
import requests

from .memory import wait_for_ram
from .product_archive import CACHE, DATES, FIELDS, OUT, SITES, get


def eobs(key, period):
    src = CACHE / f"{key}_ens_mean_0.1deg_reg_{period}_v33.0e.nc"
    dst = CACHE / f"{key}-{period}.npy"
    if dst.exists():
        return np.load(dst)
    wait_for_ram(2048)
    with nc.Dataset(src) as f:
        t = f["time"]
        dates = pd.date_range(period[:4] + "-01-01", period[-4:] + "-12-31")
        assert np.array_equal(
            nc.num2date(t[:], t.units, only_use_cftime_datetimes=False), dates.to_pydatetime()
        )
        x = f[key]
        x.set_var_chunk_cache(4000000, 31, 0.75)
        r = abs(f["latitude"][:][:, None] - SITES.lat.values).argmin(0)
        c = abs(f["longitude"][:][:, None] - SITES.lon.values).argmin(0)
        a = np.full((len(t), len(r)), np.nan, "f4")
        for i in range(0, len(t), 16):
            z = x[i : i + 16, r.min() : r.max() + 1, c.min() : c.max() + 1]
            a[i : i + 16] = z.astype("f4").filled(np.nan)[:, r - r.min(), c - c.min()]
        np.save(dst, a)
        print(key, period, np.nanmin(a), np.nanmax(a), flush=True)
        return a


def normal(k):
    path = CACHE / f"wc2.1_2.5m_{k}.zip"
    if not path.exists():
        with requests.get(
            "https://geodata.ucdavis.edu/climate/worldclim/2_1/base/" + path.name,
            stream=True,
            timeout=120,
        ) as r:
            r.raise_for_status()
            tmp = path.with_suffix(".partial")
            with tmp.open("wb") as f:
                copyfileobj(r.raw, f)
            tmp.replace(path)
    out = []
    with ZipFile(path) as archive, rasterio.Env(GDAL_CACHEMAX=24000000):
        for m in range(1, 13):
            name = path.stem + f"_{m:02}.tif"
            with archive.open(name) as src, (CACHE / name).open("wb") as dst:
                copyfileobj(src, dst)
            with rasterio.open(CACHE / name) as f:
                out.append(
                    np.ma.vstack(list(f.sample(zip(SITES.lon, SITES.lat), masked=True)))
                    .astype(float)
                    .filled(np.nan)
                    .ravel()
                )
            (CACHE / name).unlink()
    return np.stack(out)


def build():
    for path in sorted(CACHE.glob("*.nc")):
        eobs(path.name[:2], path.stem.split("_")[-2])
    for key, v in FIELDS.items():
        periods = ["1980-1994", "1995-2010", "2011-2025"]
        if key in ["tg", "rr"]:
            periods.insert(0, "1965-1979")
        for p in periods:
            get((key, p))
        d = pd.date_range(periods[0][:4] + "-01-01", "2025-12-31")
        x = np.concatenate([eobs(key, p) for p in periods])
        np.save(CACHE / f"EOBS-{v}.npy", x[d.isin(DATES)])
        if key not in ["tg", "rr"]:
            continue
        ix = (d.year >= 1970) & (d.year <= 2000)
        m = pd.DataFrame(x[ix], index=d[ix]).resample("MS")
        a = m.mean() if key == "tg" else m.sum()
        a = a.where(m.count().eq(a.index.days_in_month, axis=0))
        b = a.groupby(a.index.month).mean().where(a.groupby(a.index.month).count() == 31).values
        wc = normal("tavg" if key == "tg" else "prec")
        q = SITES[["station", "band"]].copy()
        fn = np.mean if key == "tg" else np.sum
        q["EOBS"] = fn(b, 0)
        q["WorldClim"] = fn(wc, 0)
        q["difference"] = q.WorldClim - q.EOBS
        q.to_csv(OUT / f"normals-{v}.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    build()
