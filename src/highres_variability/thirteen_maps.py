"""Pool spells by onset and cross-check clipped windows against Session 12."""

import ctypes as ct
import h5py
import netCDF4 as nc
import numpy as np
import rasterio
from .thirteen import RULES, CACHE, WINDOW, EVENT, library, save
from .ten import grid, FIELDS
from .twelve import CACHE as PREVIOUS
from .ten_export import write

POOL = "n mean_days sd_days p50_days p90_days p50_gap p90_gap p10_peak p90_peak p90_severity n3 n5 n7 n14 pct14 pct14_given7 pct4_given3 pct10_given5 n_gap p10_days".split()
ANNUAL = (
    "starts_mean starts_sd starts_cv days_mean days_sd occurrence_pct first_p50 last_p50".split()
)
CHECK = {"frost": "frost_run", "dry": "dry", "wet": "wet_run", "warm": "warm_run"}


def pool(e, off):
    assert (
        e.dtype == EVENT
        and e.flags.c_contiguous
        and off.dtype == np.int64
        and off.flags.c_contiguous
    )
    assert off[0] == 0 and off[-1] == len(e) and (np.diff(off) >= 0).all()
    result = np.empty((len(off) - 1, len(POOL)), "f4")
    fn = library().pool
    fn.argtypes = [ct.c_int] + [ct.c_void_p] * 3
    fn.restype = None
    fn(len(result), e.ctypes.data, off.ctypes.data, result.ctypes.data)
    return result


def unit(k, stat):
    if "pct" in stat or "cv" in stat:
        return "%"
    if "peak" in stat:
        return "mm" if RULES[k][0] == "pr" else "degC"
    if "severity" in stat:
        return "mm" if RULES[k][0] == "pr" else "degC day"
    if stat.startswith("n") or stat.startswith("starts"):
        return "count"
    return "days"


def run(c):
    import warnings

    mask, tr = grid(c)
    n = int(mask.sum())
    rows = []
    audit = []
    matched = []
    import pandas as pd

    pairs = pd.read_csv(f"results/session-10/{c}-pairs.csv")
    with h5py.File(CACHE / f"{c}.h5") as f, nc.Dataset(CACHE / f"{c}-summary.nc") as ds:
        ds.set_auto_mask(False)
        for k in RULES:
            g = f[k]
            offset = g["offset"][:]
            assert offset[-1] == len(g["events"]) and offset[0] == 0
            values = np.empty((n, len(POOL) + len(ANNUAL)), "f4")
            expected = []
            if k in CHECK:
                for w in WINDOW[:6]:
                    j = FIELDS.index((w, CHECK[k]))
                    expected.append(
                        np.memmap(PREVIOUS / c / f"{j}.bin", mode="r", dtype="f4", shape=(n, 30))
                    )
            ds[k].set_var_chunk_cache(3000000, 53, 0.5)
            for i in range(0, n, 512):
                end = min(i + 512, n)
                off = offset[i : end + 1]
                e = g["events"][off[0] : off[-1]]
                assert ((e["active"] == e["end"] - e["start"] + 1) & (e["active"] > 0)).all()
                a = ds[k][i:end]
                for j, old in enumerate(expected):
                    np.testing.assert_equal(
                        a[:, j, :, 9], np.where(np.isfinite(old[i:end]), old[i:end], -9999)
                    )
                v = pool(e, off - off[0])
                t = a[:, 0]
                assert np.array_equal(t[:, :, 3].sum(1), v[:, 0])
                starts = t[:, :, 1]
                days = t[:, :, 2]
                m = starts.mean(1)
                sd = starts.std(1, ddof=1)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    dates = [
                        np.nanmedian(np.where(t[:, :, j] < 0, np.nan, t[:, :, j]), axis=1)
                        for j in [7, 8]
                    ]
                values[i:end] = np.column_stack(
                    [
                        v,
                        m,
                        sd,
                        100 * sd / np.where(m > 0, m, np.nan),
                        days.mean(1),
                        days.std(1, ddof=1),
                        100 * (days > 0).mean(1),
                        *dates,
                    ]
                )
            items = []
            for j, stat in enumerate(POOL + ANNUAL):
                val = values[:, j]
                item = dict(
                    event=k,
                    band=j + 1,
                    stat=stat,
                    unit=unit(k, stat),
                    definition="Continuous spells 1990-2019. See Session 13 dictionary.",
                    name=k + "_" + stat,
                )
                items.append(item)
                ok = np.isfinite(val)
                rows.append(
                    dict(**item, cells=ok.sum(), median=np.median(val[ok]) if ok.any() else np.nan)
                )
                if stat in ["p90_days", "starts_mean", "pct14_given7", "days_mean"]:
                    d = abs(val[pairs.i] - val[pairs.j])
                    eligible = np.isfinite(d)
                    if stat == "pct14_given7":
                        eligible &= (values[pairs.i, 12] >= 20) & (values[pairs.j, 12] >= 20)
                    if eligible.any():
                        matched.append(
                            dict(
                                event=k,
                                stat=stat,
                                pairs=eligible.sum(),
                                median_abs=np.median(d[eligible]),
                                p90_abs=np.quantile(d[eligible], 0.9),
                            )
                        )
            path = CACHE / f"{c}-{k}.tif"
            write(path, mask, tr, items, values.T)
            with rasterio.open(path, "r+") as dst:
                dst.update_tags(
                    minimum_years="30 complete input years", window="continuous and calendar years"
                )
                for j, v in enumerate(values.T):
                    np.testing.assert_equal(dst.read(j + 1, masked=True).filled(np.nan)[mask], v)
            audit.append(
                dict(
                    event=k,
                    records=len(g["events"]),
                    complete=int(values[:, 0].sum(dtype=float)),
                    checked_windows=len(expected),
                    bands=len(items),
                )
            )
            print(c, k, audit[-1], flush=True)
    save(c + "-maps", rows)
    save(c + "-audit", audit)
    save(c + "-pairs", matched)


if __name__ == "__main__":
    import sys

    with rasterio.Env(GDAL_CACHEMAX=24000000):
        run(sys.argv[1])
