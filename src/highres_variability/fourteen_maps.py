"""Native CHELSA yearly joint-condition fields, NetCDF export and summary maps."""

import sys

import netCDF4 as nc
import numpy as np
import pandas as pd
import rasterio

from .fourteen import CACHE, CUES, FIELDS, INDEX, INPUTS, OUT, YEARS, calculate, save
from .memory import wait_for_ram
from .ten import grid
from .ten_export import write
from .thirteen_archive import native

UNITS = {"temp": "degC", "rain": "mm", "rain7": "mm", "min14": "degC", "min30": "degC", "min60": "degC"}


def unit(name):
    k = name.split("_", 1)[-1] if not name.startswith("apr_sep") else name[8:]
    if k in UNITS:
        return UNITS[k]
    if k == "date":
        return "days since 1 March"
    if k in ("status", "count", "heavy", "rain20", "spells") or k[0] in "q" or k[:3] == "fit":
        return "1"
    return "days"


def build(c):
    CACHE.mkdir(exist_ok=True, parents=True)
    n = int(grid(c)[0].sum())
    data = np.lib.format.open_memmap(
        CACHE / f"{c}.npy.tmp", mode="w+", dtype="f4", shape=(len(FIELDS), len(YEARS), n)
    )
    for i, x in native(c, n, 256):
        z = calculate(np.stack([x[v] for v in INPUTS], axis=1))
        data[:, :, i : i + len(z)] = z.transpose(2, 1, 0)
        if i % 10240 == 0:
            data.flush()
            print(c, i, n, flush=True)
    data.flush()
    del data
    (CACHE / f"{c}.npy.tmp").replace(CACHE / f"{c}.npy")


def export(c):
    mask, tr = grid(c)
    data = np.load(CACHE / f"{c}.npy", mmap_mode="r")
    tmp = CACHE / f"{c}.nc.tmp"
    with nc.Dataset(tmp, "w") as ds:
        ds.description = "Session 14 yearly joint-condition fields from CHELSA Daily v2.1"
        ds.dates = "Cue dates count from 1 March. status: 0 cue not reached by 30 June, 1 no frost in 30 days, 2 frost"
        for k, size in zip(["year", "lat", "lon"], [len(YEARS), *mask.shape]):
            ds.createDimension(k, size)
        ds.createVariable("year", "i4", ("year",))[:] = YEARS
        ds.createVariable("lat", "f8", ("lat",))[:] = tr.f + tr.e * (np.arange(mask.shape[0]) + 0.5)
        ds.createVariable("lon", "f8", ("lon",))[:] = tr.c + tr.a * (np.arange(mask.shape[1]) + 0.5)
        for j, name in enumerate(FIELDS):
            v = ds.createVariable(
                name, "f4", ("year", "lat", "lon"), zlib=True, complevel=2, shuffle=True,
                fill_value=-9999.0, chunksizes=(1, *mask.shape),
            )
            v.set_var_chunk_cache(4000000, 11, 0.5)
            v.units = unit(name)
            z = np.full((len(YEARS), *mask.shape), -9999, "f4")
            z[:, mask] = np.where(np.isfinite(data[j]), data[j], -9999)
            v[:] = z
    for j, name in enumerate(FIELDS):
        # A fresh handle per field keeps chunk caches from accumulating.
        with nc.Dataset(tmp) as ds:
            ds.set_auto_mask(False)
            ds[name].set_var_chunk_cache(4000000, 11, 0.5)
            z = ds[name][:][:, mask]
        np.testing.assert_array_equal(np.where(z == -9999, np.nan, z), data[j])
    tmp.replace(CACHE / f"{c}.nc")
    print(c, "yearly NetCDF verified", flush=True)


def layers(get):
    """Yield map bands. Statistics need 20 years with a defined value."""

    def stat(x, fn):
        n = np.isfinite(x).sum(0)
        out = np.full(x.shape[1], np.nan)
        ok = n >= 20
        if ok.any():
            out[ok] = fn(x[:, ok])
        return out

    def pct(yes, valid):
        return stat(np.where(valid, 100.0 * yes, np.nan), lambda a: np.nanmean(a, 0))

    def mean(a):
        return np.nanmean(a, 0)

    def sd(a):
        return np.nanstd(a, 0, ddof=1)

    for c in CUES:
        status = get(f"{c}_status")
        reached = status > 0
        low = {d: get(f"{c}_min{d}") for d in (14, 30, 60)}
        yield "frost_after_warming", f"{c}_reached_pct", "%", "Years reaching the cue by 30 June", pct(reached, np.isfinite(status))
        yield "frost_after_warming", f"{c}_date_median", "days since 1 March", "Median cue date", stat(get(f"{c}_date"), lambda a: np.nanmedian(a, 0))
        for d in (14, 30, 60):
            yield "frost_after_warming", f"{c}_frost{d}_pct", "%", f"Reached years with Tmin below 0 degC within {d} days after the cue", pct(low[d] < 0, reached)
        yield "frost_after_warming", f"{c}_frost30_m2_pct", "%", "As frost30 with Tmin below -2 degC", pct(low[30] < -2, reached)
    for d in (7, 14, 21):
        count = get(f"dry{d}_count")
        n = count.sum(0)
        yield "rain_after_drought", f"dry{d}_per_year", "count", f"April-September dry spells of at least {d} days that end in rain", stat(count, mean)
        for k, u, scale in [("rain7", "mm", 1), ("heavy", "%", 100), ("rain20", "%", 100)]:
            total = get(f"dry{d}_{k}").sum(0)
            yield "rain_after_drought", f"dry{d}_{k}_after", u, {
                "rain7": "Mean precipitation in the 7 days after such spells",
                "heavy": "Spells followed within 7 days by a day of at least 20 mm",
                "rain20": "Spells followed by at least 20 mm over 7 days",
            }[k] + ". Needs 20 spells", np.where(n >= 20, scale * total / np.maximum(n, 1), np.nan)
    for h in (25, 30):
        hot = get(f"hot{h}")
        yield "hot_dry", f"hot{h}_days", "days", f"April-September days with Tmax at least {h} degC", stat(hot, mean)
        for d in (7, 14):
            joint = get(f"hot{h}_dry{d}")
            yield "hot_dry", f"hot{h}_dry{d}_days", "days", f"Of these, days inside dry spells of at least {d} days", stat(joint, mean)
            yield "hot_dry", f"hot{h}_dry{d}_share", "%", "Share of hot days inside such spells. Needs 20 hot days", np.where(hot.sum(0) >= 20, 100 * joint.sum(0) / np.maximum(hot.sum(0), 1), np.nan)
    for s in ("mam", "jja", "apr_sep"):
        t, r = get(f"{s}_temp"), get(f"{s}_rain")
        for f, k in [("third", 10), ("fifth", 6)]:
            warm = t.argsort(0, kind="stable").argsort(0) >= 30 - k
            dry = r.argsort(0, kind="stable").argsort(0) < k
            yield "hot_dry", f"{s}_warm_dry_{f}_pct", "%", f"Years in the warmest and driest {f}. Chance is {100 * k * k / 900:.1f}", 100 * (warm & dry).mean(0)
    for s in ("mam", "apr_sep", "moving"):
        a = get(f"{s}_longest")
        ok = np.isfinite(a)
        yield "windows", f"{s}_days_mean", "days", "Favourable days", stat(get(f"{s}_days"), mean)
        yield "windows", f"{s}_days_sd", "days", "Interannual SD of favourable days", stat(get(f"{s}_days"), sd)
        yield "windows", f"{s}_spells_mean", "count", "Uninterrupted favourable spells", stat(get(f"{s}_spells"), mean)
        yield "windows", f"{s}_longest_mean", "days", "Longest uninterrupted run", stat(a, mean)
        yield "windows", f"{s}_longest_sd", "days", "Interannual SD of the longest run", stat(a, sd)
        for d in (7, 14, 21):
            yield "windows", f"{s}_fits{d}_pct", "%", f"Years with a run of at least {d} days", pct(a >= d, ok)
        yield "windows", f"{s}_bridge14_pct", "%", "As fits14, allowing one interrupted day", pct(get(f"{s}_bridge") >= 14, ok)
        for mm in (2, 5):
            yield "windows", f"{s}_fits14_{mm}mm_pct", "%", f"As fits14 with rain below {mm} mm", pct(get(f"{s}_longest_{mm}mm") >= 14, ok)


def maps(c):
    mask, tr = grid(c)
    data = np.load(CACHE / f"{c}.npy", mmap_mode="r")
    pairs = pd.read_csv(f"results/session-10/{c}-pairs.csv")
    groups, rows, matched = {}, [], []
    for topic, name, u, definition, v in layers(lambda k: np.array(data[INDEX[k]])):
        wait_for_ram(1500)
        items, values = groups.setdefault(topic, ([], []))
        items.append(dict(name=name, unit=u, definition=definition))
        values.append(v.astype("f4"))
        good = v[np.isfinite(v)]
        q = np.percentile(good, [5, 50, 95]) if len(good) else [np.nan] * 3
        rows.append(dict(topic=topic, band=len(items), name=name, unit=u, definition=definition,
                         cells=len(good), p05=q[0], median=q[1], p95=q[2]))
        d = abs(v[pairs.i] - v[pairs.j])
        d = d[np.isfinite(d)]
        if len(d) >= 100:
            matched.append(dict(name=name, unit=u, pairs=len(d), median_abs=np.median(d), p90_abs=np.quantile(d, 0.9)))
    for topic, (items, values) in groups.items():
        path = CACHE / f"{c}-{topic}.tif"
        write(path, mask, tr, items, values)
        with rasterio.open(path) as src:
            for j, v in enumerate(values, 1):
                np.testing.assert_array_equal(src.read(j, masked=True).filled(np.nan)[mask], v)
    save(c + "-maps", rows)
    save(c + "-pairs", matched)
    print(c, len(rows), "bands verified", flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with rasterio.Env(GDAL_CACHEMAX=24000000):
        for step in sys.argv[2:] or ["build", "export", "maps"]:
            {"build": build, "export": export, "maps": maps}[step](sys.argv[1])
