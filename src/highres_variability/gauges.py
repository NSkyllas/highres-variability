"""Acquire daily manual precipitation and extract CHELSA at KNMI gauge locations."""

import time

import numpy as np
import pandas as pd
import requests
from rasterio.transform import rowcol

from .download import ROOT
from .process import TRANSFORM, land

FOLDER = ROOT / "gauges"
URL = "https://www.daggegevens.knmi.nl/klimatologie/monv/reeksen"
COORDS = (
    "https://raw.githubusercontent.com/ArtesiaWater/hydropandas/"
    "909af432a60983ac0504d56f2c5249b76f4c5468/hydropandas/data/knmi_neerslagstation.json"
)
DATES = pd.date_range("1990-01-01", "2019-12-31")


def quarters():
    for q in pd.period_range("1990Q1", "2020Q1", freq="Q"):
        yield q, FOLDER / f"{q.start_time:%Y-%m}.txt"


def acquire():
    FOLDER.mkdir(exist_ok=True, parents=True)
    with requests.Session() as session:
        if not (FOLDER / "coords.json").exists():
            r = session.get(COORDS, timeout=60)
            r.raise_for_status()
            (FOLDER / "coords.json").write_bytes(r.content)
        for q, path in quarters():
            if path.exists() and b"STN,YYYYMMDD" in path.read_bytes():
                continue
            r = session.post(
                URL,
                data=dict(
                    stns="ALL",
                    vars="RD",
                    start=f"{q.start_time:%Y%m%d}",
                    end=f"{q.end_time:%Y%m%d}",
                ),
                timeout=90,
            )
            r.raise_for_status()
            if b"STN,YYYYMMDD" not in r.content:
                raise ValueError(f"Unexpected KNMI response for {q}")
            path.write_bytes(r.content)
            time.sleep(0.5)


def locations():
    sites = pd.read_json(FOLDER / "coords.json")[["name", "lon", "lat", "tmin", "tmax"]]
    sites["r"], sites["c"] = rowcol(TRANSFORM, sites.lon, sites.lat)
    sites["land"] = land()[sites.r, sites.c]
    return sites.rename_axis("station").sort_index()


def observed():
    frames = []
    for q, path in quarters():
        g = pd.read_csv(path, comment="#", names=["station", "date", "RD"], skipinitialspace=True)
        g["date"] = pd.to_datetime(g.date.astype(str), format="%Y%m%d")
        if not g.date.dt.to_period("Q").eq(q).all() or g.RD.lt(0).any():
            raise ValueError(path)
        frames.append(g.drop_duplicates().pivot(index="date", columns="station", values="RD"))
    return pd.concat(frames).sort_index() / 10


def chelsa():
    sites = locations()
    p = FOLDER / "chelsa.npz"
    if not p.exists():
        values = np.empty((len(DATES), len(sites)), dtype=np.float32)
        for i, d in enumerate(DATES):
            with np.load(ROOT / f"daily/pr/{d.year}/{d.date()}.npz") as f:
                values[i] = f["raw"][sites.r, sites.c]
        values[values == 65535] = np.nan
        np.savez_compressed(p, station=sites.index, data=values / 10)
    with np.load(p) as f:
        np.testing.assert_array_equal(f["station"], sites.index)
        return pd.DataFrame(f["data"], index=DATES, columns=sites.index)


if __name__ == "__main__":
    acquire()
    chelsa()
