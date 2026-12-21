"""Write indexed ragged events and seasonal summaries in bounded batches."""

import h5py
import netCDF4 as nc
import numpy as np
from .thirteen import RULES, EVENT, CACHE, WINDOW, BOUNDS, STATS, DATES, scan, aggregate, save
from .ten import CACHE as OLD, grid, YEARS, BOUNDS as MONTHS, wait_for_ram
from .product_scores import load, SITES, NAMES


def native(c, n, batch):
    files = {
        v: [np.load(OLD / c / f"{v}-{y}.npy", mmap_mode="r") for y in YEARS]
        for v in ["tasmin", "tasmax", "pr", "tas"]
    }
    for i in range(0, n, batch):
        wait_for_ram(2048)
        x = {}
        for v, seq in files.items():
            a = np.empty((min(n - i, batch), len(DATES)), "f4")
            for j, f in enumerate(seq):
                t = f[i : i + batch]
                if (t == 65535).any():
                    raise ValueError("incomplete grid")
                a[:, MONTHS[j * 12] : MONTHS[j * 12 + 12]] = t
            a /= 10
            if v != "pr":
                a -= 273.15
            x[v] = a
        yield i, x


def stations(n, batch):
    for v in ["tasmin", "tasmax", "pr", "tas"]:
        a = load(v, True)
        np.save(CACHE / f"{v}.npy", np.ascontiguousarray(a.transpose(1, 2, 0).reshape(n, -1)))
        del a
    for i in range(0, n, batch):
        yield (
            i,
            {
                v: np.load(CACHE / f"{v}.npy", mmap_mode="r")[i : i + batch]
                for v in ["tasmin", "tasmax", "pr", "tas"]
            },
        )


def build(c):
    CACHE.mkdir(exist_ok=True, parents=True)
    station = c == "stations"
    if station:
        n = len(SITES) * len(NAMES)
        lat, lon = [np.repeat(SITES[k].values, len(NAMES)) for k in ["lat", "lon"]]
    else:
        mask, tr = grid(c)
        r, col = np.where(mask)
        n = len(r)
        lat, lon = tr.f + tr.e * (r + 0.5), tr.c + tr.a * (col + 0.5)
    batch = 256
    counts = {k: 0 for k in RULES}
    with h5py.File(CACHE / f"{c}.tmp", "w") as f, nc.Dataset(CACHE / f"{c}-summary.tmp", "w") as ds:
        f.attrs["dates"] = (
            "Inclusive days from 1990-01-01. Event ID is country, event family and absolute row index."
        )
        f.attrs["flags"] = "1 left open, 2 right open, 4 inverted extrema, 8 mean outside extrema"
        ds.description = "Session 13. Offsets from window start, zero based. Missing where incomplete or undefined."
        for k, m in [("series", n), ("window", len(WINDOW)), ("year", 30), ("stat", len(STATS))]:
            ds.createDimension(k, m)
        for k, a in [("window", WINDOW), ("stat", STATS), ("year", list(YEARS))]:
            ds.createVariable(k, "i4" if k == "year" else str, (k,))[:] = np.array(
                a, dtype="i4" if k == "year" else object
            )
        for j, k in enumerate(["first", "stop"]):
            z = ds.createVariable(k, "i4", ("window", "year"))
            z.units = "days since 1990-01-01"
            z[:] = BOUNDS[:, :, j]
        coords = {"lat": lat, "lon": lon}
        if station:
            coords.update(
                station=np.repeat(SITES.station.astype(str).values, 6),
                product=np.tile(NAMES, len(SITES)),
                country=np.repeat(SITES.country.values, 6),
            )
        for k, a in coords.items():
            string = k not in ("lat", "lon")
            ds.createVariable(k, str if string else "f8", ("series",))[:] = np.array(
                a, dtype=object if string else float
            )
            f[k] = np.asarray(a, dtype="S" if string else float)
        for k, rule in RULES.items():
            g = f.create_group(k)
            g.attrs["rule"] = str(rule)
            g.create_dataset("offset", (n + 1,), dtype="i8")
            g.create_dataset(
                "events",
                (0,),
                maxshape=(None,),
                dtype=EVENT,
                chunks=(32768,),
                compression="lzf",
                shuffle=True,
            )
            z = ds.createVariable(
                k,
                "f4",
                ("series", "window", "year", "stat"),
                chunksizes=(64, 1, 30, len(STATS)),
                fill_value=-9999.0,
                zlib=True,
                complevel=1,
            )
            z.set_var_chunk_cache(1500000, 41, 0.75)
        for i, x in stations(n, batch) if station else native(c, n, batch):
            qa = (
                (x["tasmin"] > x["tasmax"]) * 4
                + ((x["tas"] < x["tasmin"]) | (x["tas"] > x["tasmax"])) * 8
            ).astype("u1")
            for k, (v, *_) in RULES.items():
                a = x[v]
                ev, off = scan(a, k, qa)
                z = aggregate(a, ev, off)
                g = f[k]
                g["offset"][i : i + len(off)] = counts[k] + off
                t = g["events"]
                t.resize((counts[k] + len(ev),))
                t[counts[k] :] = ev
                counts[k] += len(ev)
                ds[k][i : i + len(a)] = np.where(np.isfinite(z), z, -9999)
            if i % 2560 == 0:
                print(c, i, n, sum(counts.values()), flush=True)
    for ext, target in [("tmp", "h5"), ("summary.tmp", "summary.nc")]:
        sep = "-" if ext.startswith("summary") else "."
        (CACHE / f"{c}{sep}{ext}").replace(CACHE / f"{c}{sep}{target}")
    save(c + "-inventory", [dict(event=k, series=n, records=v) for k, v in counts.items()])


if __name__ == "__main__":
    import sys

    build(sys.argv[1])
