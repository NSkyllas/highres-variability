"""Resumable Swiss daily CHELSA windows with the Session 1 encoding checks."""

import concurrent.futures
import time

import numpy as np
import pandas as pd
import requests
from affine import Affine

from . import download
from .download import ROOT, VARIABLES, url
from .memory import wait_for_ram
from .process import TRANSFORM

CACHE = ROOT / "session7"
DATES = pd.date_range("1990-01-01", "2019-12-31")
ROW, COL, H, W = 4300, 22272, 308, 768
GRID = TRANSFORM @ Affine.translation(COL - download.COL, ROW - download.ROW)


def sites():
    return (
        pd.read_csv("results/session-6/sites.csv", dtype={"station": str})
        .query("country=='CHE' and network=='auto' and years>=20")
        .reset_index(drop=True)
    )


def get(job):
    v, d = job
    path = CACHE / v / str(d.year) / f"{d.date()}.npy"
    if path.exists():
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(5):
        try:
            a, _, _ = download.extract(url(v, d), ROW, COL, H, W)
            if a.shape != (H, W):
                raise ValueError("window")
            tmp = path.with_suffix(".part")
            with tmp.open("wb") as stream:
                np.save(stream, a)
            tmp.replace(path)
            return True
        except (requests.RequestException, OSError, ValueError, RuntimeError) as exc:
            if attempt == 4:
                print(v, d.date(), type(exc).__name__, flush=True)
                return False
            time.sleep(2**attempt)


def build():
    s = sites()
    c, r = (~GRID) @ (s.lon.values, s.lat.values)
    assert min(c) >= 0 and min(r) >= 0 and max(c) < W and max(r) < H
    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        for period in DATES.to_period("M").unique():
            wait_for_ram(2048)
            days = pd.date_range(period.start_time, period.end_time)
            ok = list(pool.map(get, [(v, d) for d in days for v in VARIABLES]))
            print(period, sum(ok), len(ok), flush=True)
            if sum(ok) < len(ok) * 0.8:
                raise RuntimeError("Archive unavailable")


if __name__ == "__main__":
    build()
