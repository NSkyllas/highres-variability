"""Small daily panels, station observations and alternative spatial supports."""

import netCDF4 as nc
import numpy as np
import pandas as pd
from rasterio.warp import transform
from scipy.interpolate import RegularGridInterpolator

from .memory import wait_for_ram
from .swiss_archive import CACHE, DATES, GRID, ROOT, VARIABLES, sites


def stencil(s):
    offsets = np.array(
        [(0, 0)]
        + [(x * w / 2, y * w / 2) for w in (5, 10, 25) for x in (-1, 0, 1) for y in (-1, 0, 1)]
    )
    lon = s.lon.values[:, None] + offsets[:, 0] / (
        111.2 * np.cos(np.deg2rad(s.lat.values[:, None]))
    )
    lat = s.lat.values[:, None] + offsets[:, 1] / 111.2
    c, r = (~GRID) @ (lon, lat)
    return r.astype(int), c.astype(int)


def reduce(x):
    return np.concatenate([x[..., :1], x[..., 1:].reshape(*x.shape[:-1], 3, 9).mean(-1)], -1)


def era(x, r, c):
    lon, lat = GRID @ (c + 0.5, r + 0.5)
    interp = RegularGridInterpolator(
        (45.25 + np.arange(12) / 4, 5.5 + np.arange(23) / 4), x.transpose(1, 2, 0)
    )
    return reduce(interp((lat, lon)).transpose(2, 0, 1)).astype("f4")


def obs(s):
    raw = []
    hom = []
    for name in s.station:
        a = pd.read_csv(ROOT / f"session6/smn_{name}.csv.gz", index_col="date", parse_dates=True)
        raw.append(a.reindex(DATES)[["tre200d0", "tre200dn", "tre200dx", "rre150d0"]].values)
        path = CACHE / f"hom-{name.lower()}.csv"
        b = np.full((len(DATES), 3), np.nan)
        if path.exists():
            f = pd.read_csv(path, sep=";")
            f.index = pd.to_datetime(f.reference_timestamp, format="%d.%m.%Y %H:%M")
            b = f.reindex(DATES)[["ths200d0", "ths200dn", "ths200dx"]].values
        hom.append(b)
    np.savez(
        CACHE / "obs.npz", raw=np.stack(raw, 1).astype("f4"), hom=np.stack(hom, 1).astype("f4")
    )


def climate(s):
    r, c = stencil(s)
    for year in range(1990, 2020):
        wait_for_ram(2048)
        days = DATES[DATES.year == year]
        with np.load(CACHE / f"era{year}.npz") as raw:
            for v in (*VARIABLES, "pr06"):
                path = CACHE / f"panel-{year}-{v}.npz"
                if path.exists():
                    continue
                x = raw[v]
                native = x[
                    :,
                    np.rint((s.lat.values - 45.25) * 4).astype(int),
                    np.rint((s.lon.values - 5.5) * 4).astype(int),
                ]
                e = era(x, r, c)
                if v == "pr06":
                    np.savez(path, era=e[:, :, 0])
                    continue
                paths = [CACHE / v / str(year) / f"{d.date()}.npy" for d in days]
                if not all(p.exists() for p in paths):
                    continue
                a = np.stack([np.load(p, mmap_mode="r")[r, c] for p in paths])
                z = np.where(a == 65535, np.nan, a.astype("f4") / 10) - (0 if v == "pr" else 273.15)
                assert (
                    np.isfinite(z).all()
                    and z.min() >= (-70 if v != "pr" else 0)
                    and z.max() <= (70 if v != "pr" else 1500)
                )
                np.savez(path, chelsa=reduce(z), era=e, native=native)
        print(year, flush=True)


def grid(s):
    east, north = transform(4326, 2056, s.lon.values, s.lat.values)
    for year in range(1990, 2020):
        for v in VARIABLES:
            path = CACHE / f"{v}-{year}.nc"
            dest = path.with_suffix(".npy")
            if not path.exists() or dest.exists():
                continue
            with nc.Dataset(path) as f:
                t = f["time"]
                assert np.array_equal(
                    nc.num2date(t[:], t.units, only_use_cftime_datetimes=False),
                    DATES[DATES.year == year].to_pydatetime(),
                )
                c = abs(f["E"][:][:, None] - east).argmin(0)
                r = abs(f["N"][:][:, None] - north).argmin(0)
                (z,) = [a for a in f.variables.values() if a.dimensions == ("time", "N", "E")]
                z.set_var_chunk_cache(4000000, 31, 0.75)
                out = np.concatenate(
                    [z[i : i + 16].filled(np.nan)[:, r, c] for i in range(0, len(t), 16)]
                )
                np.save(dest, out.astype("f4"))
            print(year, v, flush=True)


if __name__ == "__main__":
    s = sites()
    obs(s)
    climate(s)
    grid(s)
