"""Calculate the native grid atlas and matched station indices with one kernel."""

import ctypes as ct
from functools import lru_cache
import subprocess
from pathlib import Path
import numpy as np
from .ten_cache import CACHE as CACHE, OUT as OUT, YEARS, grid as grid, wait_for_ram as wait_for_ram
from .download import VARIABLES as VARIABLES
from .product_archive import DATES

WINDOWS = ["annual", "djf", "mam", "jja", "son", "apr_sep"] + [f"m{i:02}" for i in range(1, 13)]
KEYS = "temp tmin tmax rain dtr gdd5 daily_change anomaly_sd lag1 cold frost frost_run hot summer warm_run wet_pct intensity rx1 rx5 dry wet_run dry14 any_frost".split()
EVENTS = "gdd100 gdd250 gdd500 onset end length last first_frost ffp".split()
FIELDS = (
    [(w, k) for w in WINDOWS[:6] for k in KEYS]
    + [("annual", k) for k in EVENTS]
    + [(w, k) for w in WINDOWS[6:] for k in KEYS[:5]]
)
STATS = ["mean", "sd", "residual_sd", "trend", "iqr", "years"]
BOUNDS = np.r_[np.where(DATES.day == 1)[0], len(DATES)].astype("i4")
DOY = (
    DATES.day_of_year.to_numpy() - 1 - (DATES.is_leap_year & (DATES.month > 2)).astype(int)
).astype("i4")
DOY[(DATES.month == 2) & (DATES.day == 29)] = -1


@lru_cache
def kernel():
    CACHE.mkdir(parents=True, exist_ok=True)
    lib = CACHE / "metrics.so"
    src = Path(__file__).with_name("ten_metrics.cpp")
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(
            ["g++", "-O3", "-std=c++17", "-fPIC", "-shared", "-fopenmp", str(src), "-o", str(lib)],
            check=True,
        )
    fn = ct.CDLL(str(lib)).metrics
    fn.argtypes = [ct.c_int] + [ct.c_void_p] * 4 + [ct.c_bool]
    return fn


def calculate(a, aggregate=True):
    a = np.ascontiguousarray(a, dtype="f4")
    if a.shape[1:] != (4, 10957) or len(FIELDS) != 207:
        raise ValueError("Expected 4 complete daily series on the 1990–2019 calendar")
    out = np.full((len(a), len(FIELDS), 6 if aggregate else 30), np.nan, "f4")
    width = kernel()(
        len(a), a.ctypes.data, BOUNDS.ctypes.data, DOY.ctypes.data, out.ctypes.data, aggregate
    )
    assert width == len(FIELDS)
    return out


def build(c):
    folder = CACHE / c
    n = grid(c)[0].sum()
    files = [[np.load(folder / f"{v}-{y}.npy", mmap_mode="r") for y in YEARS] for v in VARIABLES]
    for i in range(0, n, 512):
        path = folder / f"chunk-{i:06}.npz"
        if path.exists():
            continue
        wait_for_ram(2048)
        a = np.empty((min(n - i, 512), 4, len(DATES)), dtype="f4")
        for k, seq in enumerate(files):
            for j, f in enumerate(seq):
                x = f[i : i + 512]
                target = a[:, k, BOUNDS[12 * j] : BOUNDS[12 * j + 12]]
                target[:] = x
                target[x == 65535] = np.nan
            a[:, k] /= 10
            if k != 3:
                a[:, k] -= 273.15
        flags = np.column_stack(
            [
                np.isnan(a).any(1).sum(1),
                (a[:, 1] > a[:, 2]).sum(1),
                ((a[:, 0] < a[:, 1]) | (a[:, 0] > a[:, 2])).sum(1),
            ]
        )
        out = calculate(a)
        with path.with_suffix(".tmp").open("wb") as f:
            np.savez(f, data=out, flags=flags)
        path.with_suffix(".tmp").replace(path)
        if i % 5120 == 0:
            print(c, i, n, flush=True)


if __name__ == "__main__":
    import sys

    build(sys.argv[1])
