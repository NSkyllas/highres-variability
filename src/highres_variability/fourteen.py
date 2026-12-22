"""Joint conditions, event order and uninterrupted windows from one daily kernel."""

import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

from .download import ROOT
from .ten import DATES

CACHE = ROOT / "s14"
OUT = Path("results/session-14")
INPUTS = ["tas", "tasmin", "tasmax", "pr"]
YEARS = np.arange(1990, 2020)
FIRST = np.flatnonzero((DATES.month == 1) & (DATES.day == 1)).astype("i4")
LEAP = np.array([pd.Timestamp(y, 1, 1).is_leap_year for y in YEARS], dtype="i4")

CUES = ["gdd100", "gdd250", "gdd500", "warm10"]
AFTER = ["date", "min14", "min30", "min60", "wait", "frost_days30", "status"]
SEASONS = ["mam", "apr_sep", "moving"]
WINDOW = "days spells longest q7 q14 q21 fit7 fit14 fit21 starts14 bridge longest_2mm longest_5mm".split()
FIELDS = (
    [f"{c}_{k}" for c in CUES for k in AFTER]
    + [f"dry{d}_{k}" for d in (7, 14, 21) for k in ["count", "rain7", "heavy", "rain20"]]
    + "hot25 hot30 in_dry7 in_dry14 hot25_dry7 hot25_dry14 hot30_dry7 hot30_dry14".split()
    + [f"{s}_{k}" for s in ["mam", "jja", "apr_sep"] for k in ["temp", "rain"]]
    + [f"{s}_{k}" for s in SEASONS for k in WINDOW]
)
INDEX = {k: i for i, k in enumerate(FIELDS)}
assert len(INDEX) == len(FIELDS) == 93


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.7g")


@lru_cache
def library():
    CACHE.mkdir(exist_ok=True, parents=True)
    src = Path(__file__).with_suffix(".cpp")
    path = CACHE / "opportunities.so"
    if not path.exists() or path.stat().st_mtime < src.stat().st_mtime:
        tmp = path.with_suffix(".tmp")
        subprocess.run(
            ["g++", "-O3", "-fPIC", "-shared", "-std=c++17", str(src), "-o", str(tmp)], check=True
        )
        tmp.replace(path)
    fn = ct.CDLL(str(path)).opportunities
    fn.argtypes = [ct.c_int] * 3 + [ct.c_void_p] * 4
    return fn


def calculate(x):
    """Return location x year x field from location x input x day, in physical units."""
    x = np.ascontiguousarray(x, dtype="f4")
    if x.ndim != 3 or x.shape[1:] != (4, len(DATES)):
        raise ValueError("Expected four daily series on the 1990-2019 calendar")
    out = np.empty((len(x), len(YEARS), len(FIELDS)), "f4")
    width = library()(
        len(x), len(DATES), len(YEARS), *[a.ctypes.data for a in (x, FIRST, LEAP, out)]
    )
    assert width == len(FIELDS)
    return out


@lru_cache
def shifted_days(shift):
    """Map each day to the same calendar day `shift` years later, wrapping 2019 to 1990."""
    target = (DATES.year.to_numpy() - 1990 + shift) % 30
    day = DATES.day_of_year.to_numpy() - 1
    after = (DATES.month > 2).astype(int)
    leap = LEAP[DATES.year.to_numpy() - 1990]
    base = day - after * leap
    # 29 February borrows 28 February when the other year has no leap day.
    feb29 = (DATES.month == 2) & (DATES.day == 29)
    base = np.where(feb29 & (LEAP[target] == 0), 58, base)
    return FIRST[target] + base + after * LEAP[target]
