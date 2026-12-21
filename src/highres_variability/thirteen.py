"""Continuous weather events, daily QA and separate window summaries."""

from pathlib import Path
from functools import lru_cache
import ctypes as ct
import subprocess
import numpy as np
import pandas as pd
from .download import ROOT
from .ten import WINDOWS, DATES
from .twelve_export import bounds

CACHE = ROOT / "s13"
OUT = Path("results/session-13")
# input, threshold, strictly below (otherwise >=), minimum heatwave length
RULES = {
    "frost": ("tasmin", 0, 1, 0),
    "ice": ("tasmax", 0, 1, 0),
    "warm": ("tasmax", 25, 0, 0),
    "heatwave": ("tasmax", 25, 0, 5),
    "dry": ("pr", 1, 1, 0),
    "wet": ("pr", 1, 0, 0),
    "heavy": ("pr", 20, 0, 0),
}
ALTS = {
    "frost": [-2, -5],
    "warm": [20, 30],
    "heatwave": [4, 6],
    "dry": [0.1, 2],
    "wet": [5, 10],
    "heavy": [10, 30, 50],
}
EVENT = np.dtype(
    [(k, "i2") for k in "start end gap interruptions flags active".split()]
    + [(k, "f4") for k in "peak mean severity".split()]
)
WINDOW = WINDOWS[:6] + ["jan_jun"]
BOUNDS = np.array(
    [
        [
            bounds(w, y) if w != "jan_jun" else (bounds("annual", y)[0], bounds("m06", y)[1])
            for y in range(30)
        ]
        for w in WINDOW
    ],
    dtype="i4",
)
STATS = "valid_days starts exposed_days complete_events mean_duration longest severity first_day last_day clipped_run".split()


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.7g")


@lru_cache
def library():
    CACHE.mkdir(exist_ok=True, parents=True)
    src = Path(__file__).with_suffix(".cpp")
    path = CACHE / "events.so"
    if not path.exists() or path.stat().st_mtime < src.stat().st_mtime:
        import os

        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        subprocess.run(
            ["g++", "-O3", "-fPIC", "-shared", "-std=c++17", str(src), "-o", str(tmp)], check=True
        )
        tmp.replace(path)
    lib = ct.CDLL(str(path))
    lib.scan.argtypes = (
        [ct.c_int] * 2 + [ct.c_void_p] * 2 + [ct.c_float] + [ct.c_int] * 3 + [ct.c_void_p] * 2
    )
    lib.aggregate.argtypes = [ct.c_int] * 3 + [ct.c_void_p] * 5
    lib.aggregate.restype = None
    return lib


def scan(x, key, qa=None, alt=None, bridge=False):
    x = np.ascontiguousarray(np.atleast_2d(x), dtype="f4")
    n, d = x.shape
    if not 0 < d < 32768 or n * d > 2**31 - 1 or np.isinf(x).any():
        raise ValueError("invalid series")
    qa = np.zeros_like(x, "u1") if qa is None else np.ascontiguousarray(qa, dtype="u1")
    if qa.shape != x.shape:
        raise ValueError("QA shape")
    _, threshold, below, heat = RULES[key]
    if alt is not None:
        if heat:
            heat = alt
        else:
            threshold = alt
    out = np.empty(n * ((d + 1) // 2), EVENT)
    off = np.empty(n + 1, "i8")
    size = library().scan(
        n,
        d,
        x.ctypes.data,
        qa.ctypes.data,
        threshold,
        below,
        heat,
        bridge,
        out.ctypes.data,
        off.ctypes.data,
    )
    return out[:size], off


def aggregate(x, ev, off):
    x = np.ascontiguousarray(x, dtype="f4")
    n, d = x.shape
    assert d == len(DATES) and len(off) == n + 1 and off[-1] == len(ev)
    assert (
        ev.dtype == EVENT
        and ev.flags.c_contiguous
        and off.dtype == np.int64
        and off.flags.c_contiguous
    )
    a = np.empty((n, len(WINDOW), 30, len(STATS)), "f4")
    library().aggregate(
        n,
        d,
        len(WINDOW) * 30,
        x.ctypes.data,
        ev.ctypes.data,
        off.ctypes.data,
        BOUNDS.ctypes.data,
        a.ctypes.data,
    )
    return a
