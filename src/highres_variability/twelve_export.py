"""Year-indexed native grids and station panels. Never interpolate between products."""

import netCDF4 as nc
import numpy as np
from .twelve import CACHE, OLD, YEARS, FIELDS, DATES, VARIABLES, BOUNDS, grid, THRESHOLDS, save
from .ten import WINDOWS
from .ten_export import DEFS
from .product_scores import load, SITES, NAMES


def bounds(w, y):
    i = 12 * y
    if w == "djf" and not y:
        return (0, 0)
    if w.startswith("m") and w != "mam":
        m = int(w[1:])
        lo, hi = m - 1, m
    else:
        lo, hi = {
            "annual": (0, 12),
            "djf": (-1, 2),
            "mam": (2, 5),
            "jja": (5, 8),
            "son": (8, 11),
            "apr_sep": (3, 9),
        }[w]
    return int(BOUNDS[i + lo]), int(BOUNDS[i + hi])


def metadata(f):
    f.processing_version = "Session 12 v1"
    f.calendar = "Gregorian, winter year is January, DJF 1990 unavailable"
    f.missing_rule = "Complete windows only. Undefined events, dates and conditional metrics are missing. See valid day counts."
    for k, data in [("year", list(YEARS)), ("window", WINDOWS), ("input", VARIABLES)]:
        f.createDimension(k, len(data))
        f.createVariable(k, "i4" if k == "year" else str, (k,))[:] = np.asarray(
            data, dtype="i4" if k == "year" else object
        )
    f.createVariable("expected_days", "i2", ("window", "year"))[:] = [
        [b - a for a, b in [bounds(w, y) for y in range(30)]] for w in WINDOWS
    ]


def variable(f, w, k, dims, chunks):
    z = f.createVariable(
        w + "_" + k, "f4", dims, fill_value=-9999.0, zlib=True, complevel=2, chunksizes=chunks
    )
    z.set_var_chunk_cache(300000, 31, 0.5)
    z.units, z.long_name = DEFS[k]
    if k in ["dry14", "any_frost"]:
        z.long_name = "Annual indicator (100 yes, 0 no) for " + (
            "dry run >=14 days" if k == "dry14" else "any frost"
        )
    z.window = w
    if k in THRESHOLDS:
        z.exceedance_at_least = THRESHOLDS[k]
    return z


def native(c):
    folder = CACHE / c
    path = folder / "exposure.nc"
    mask, tr = grid(c)
    h, b = mask.shape
    nc.set_chunk_cache(300000, 31, 0.5)
    with nc.Dataset(path.with_suffix(".tmp"), "w") as f:
        metadata(f)
        f.source = "CHELSA Daily v2.1, native 30 arc-second grid"
        f.coverage = "All four daily inputs complete on land. valid_days gives calendar counts shared by all land cells."
        f.createVariable("valid_days", "i2", ("window", "year"))[:] = f["expected_days"][:]
        for name, vals in [
            ("lat", tr.f + tr.e * (np.arange(h) + 0.5)),
            ("lon", tr.c + tr.a * (np.arange(b) + 0.5)),
        ]:
            f.createDimension(name, len(vals))
            z = f.createVariable(name, "f8", (name,))
            z.units = "degrees_north" if name == "lat" else "degrees_east"
            z[:] = vals
        f.createVariable("land", "u1", ("lat", "lon"))[:] = mask
        f.createDimension("month", 12)
        f.createVariable("month", "i2", ("month",))[:] = np.arange(1, 13)
        flags = np.memmap(
            folder / "flags.bin", mode="r", dtype="u1", shape=(int(mask.sum()), 360, 2)
        )
        for j, key in enumerate(["inversion_days", "mean_outside_days"]):
            z = f.createVariable(
                key,
                "u1",
                ("year", "month", "lat", "lon"),
                fill_value=255,
                zlib=True,
                complevel=1,
                chunksizes=(1, 1, h, b),
            )
            for y in range(30):
                v = np.full((12, h, b), 255, dtype="u1")
                v[:, mask] = flags[:, 12 * y : 12 * y + 12, j].T
                z[y] = v
        for i, (w, k) in enumerate(FIELDS):
            z = variable(f, w, k, ("year", "lat", "lon"), (1, 128, 128))
            x = np.fromfile(folder / f"{i}.bin", dtype="f4").reshape(-1, 30)
            v = np.full((30, h, b), -9999, dtype="f4")
            v[:, mask] = np.where(np.isfinite(x), x, -9999).T
            z[:] = v
            if i % 20 == 0:
                print(c, i, flush=True)
    path.with_suffix(".tmp").replace(path)


def stations():
    x = np.load(OLD / "station-years.npy", mmap_mode="r")
    path = CACHE / "stations.nc"
    with nc.Dataset(path.with_suffix(".tmp"), "w") as f:
        metadata(f)
        f.source = (
            "Session 8 matched locations with forecast extrema, Session 10 exposure definitions"
        )
        for name, vals in [("station", SITES.station), ("product", NAMES)]:
            f.createDimension(name, len(vals))
            f.createVariable(name, str, (name,))[:] = np.asarray(vals, dtype=object)
        for key in ["country", "band", "lat", "lon", "height", "block", "fold"]:
            ty = str if key in ["country", "band"] else "f8"
            f.createVariable(key, ty, ("station",))[:] = SITES[key].to_numpy(
                dtype=object if ty == str else float
            )
        count = f.createVariable(
            "valid_days", "i2", ("input", "window", "year", "station", "product"), zlib=True
        )
        for j, key in enumerate(VARIABLES):
            a = load(key, True)
            for i, w in enumerate(WINDOWS):
                count[j, i] = np.stack(
                    [np.isfinite(a[l:r]).sum(0) for l, r in [bounds(w, y) for y in range(30)]]
                )
            if key == "tas":
                t = a
            if key == "tasmin":
                lo = a
            if key == "tasmax":
                for name, flag in [
                    ("inversion_days", lo > a),
                    ("mean_outside_days", (t < lo) | (t > a)),
                ]:
                    f.createVariable(name, "i2", ("year", "station", "product"))[:] = np.stack(
                        [flag[DATES.year == y].sum(0) for y in YEARS]
                    )
                del t, lo
        for i, (w, k) in enumerate(FIELDS):
            z = variable(f, w, k, ("station", "product", "year"), (32, 6, 30))
            z[:] = np.ma.masked_invalid(x[:, :, i])
    path.with_suffix(".tmp").replace(path)
    with nc.Dataset(path) as f:
        for i, (w, k) in enumerate(FIELDS):
            np.testing.assert_equal(f[w + "_" + k][:].filled(np.nan), x[:, :, i])
    save(
        "indicators",
        [
            dict(
                index=i,
                name=w + "_" + k,
                window=w,
                metric=k,
                units=DEFS[k][0],
                definition=DEFS[k][1],
                at_least=THRESHOLDS.get(k),
            )
            for i, (w, k) in enumerate(FIELDS)
        ],
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "stations":
        stations()
    else:
        native(sys.argv[1])
