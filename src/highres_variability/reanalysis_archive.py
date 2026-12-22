"""Two other global reanalyses and ERA5's own ensemble at our stations, for Session 17 Part B.

MERRA-2 comes from NASA POWER's public archive, JRA-3Q from NCAR's THREDDS server and the
ERA5 ensemble from the Copernicus Climate Data Store. No global file is kept.
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numcodecs
import numpy as np
import pandas as pd
import requests

from .download import ROOT
from .seventeen_archive import CACHE
from .ten import DATES

OUT = CACHE / "reanalysis"
SITES = pd.read_csv("results/session-16/stations.csv")
POWER = "https://nasa-power.s3.us-west-2.amazonaws.com/merra2/temporal/power_merra2_daily_temporal_utc.zarr/"
NCAR = "https://tds.gdex.ucar.edu/thredds/dodsC/files/g/d640000/"
JRA = {
    "tasmin": ("minmax_surf", "0_0_0", "tmpmin2m-hgt-fc-gauss"),
    "tasmax": ("minmax_surf", "0_0_0", "tmpmax2m-hgt-fc-gauss"),
    "pr": ("fcst_phy2m", "0_1_52", "tprate1have-sfc-fc-gauss"),
}
ROWS, COLS = (95, 127), (4, 40)  # 53.9-42.1 N, 1.5-15 E
MEMBER_YEARS = [1990, 1993, 1996, 1999, 2003, 2006, 2009, 2012, 2015]


def get(url, tries=8):
    for k in range(tries):
        try:
            r = requests.get(url, timeout=400)
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if k == tries - 1:
                raise
            time.sleep(min(300, 5 * 2**k))


def bilinear(a, lat, lon, sites=SITES):
    """Interpolate day x lat x lon (ascending axes) to stations."""
    i = np.clip(np.searchsorted(lat, sites.lat) - 1, 0, len(lat) - 2)
    j = np.clip(np.searchsorted(lon, sites.lon) - 1, 0, len(lon) - 2)
    u = ((sites.lat - lat[i]) / (lat[i + 1] - lat[i])).to_numpy()
    v = ((sites.lon - lon[j]) / (lon[j + 1] - lon[j])).to_numpy()
    assert ((u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)).all()
    return (a[..., i, j] * (1 - u) * (1 - v) + a[..., i + 1, j] * u * (1 - v)
            + a[..., i, j + 1] * (1 - u) * v + a[..., i + 1, j + 1] * u * v)


def merra():
    m = json.loads(get(POWER + ".zmetadata"))["metadata"]

    def axis(k):
        return np.frombuffer(numcodecs.blosc.decompress(get(f"{POWER}{k}/0")), m[k + "/.zarray"]["dtype"])

    lat, lon, day = axis("lat"), axis("lon"), axis("time")
    first = (DATES[0] - pd.Timestamp("1980-12-31")).days
    t0 = int(np.flatnonzero(day == first)[0])
    np.testing.assert_array_equal(day[t0 : t0 + len(DATES)], np.arange(first, first + len(DATES)))
    r0, r1 = np.searchsorted(lat, 42) - 1, np.searchsorted(lat, 54) + 1
    c0, c1 = np.searchsorted(lon, 1.5) - 1, np.searchsorted(lon, 15.1) + 1
    size = 0
    for v, k in {"tasmin": "T2M_MIN", "tasmax": "T2M_MAX", "pr": "PRECTOTCORR"}.items():
        spec = m[k + "/.zarray"]
        nt, h, w = spec["chunks"]
        assert spec["dtype"] == "<f4"
        filters = [numcodecs.get_codec(dict(f)) for f in spec.get("filters") or []]
        sep = spec.get("dimension_separator", ".")
        a = np.full((len(DATES), r1 - r0, c1 - c0), np.nan, "f4")
        for t in range(t0 // nt, (t0 + len(DATES) - 1) // nt + 1):
            for y in range(r0 // h, (r1 - 1) // h + 1):
                for x in range(c0 // w, (c1 - 1) // w + 1):
                    raw = get(f"{POWER}{k}/{sep.join(map(str, (t, y, x)))}")
                    size += len(raw)
                    z = np.frombuffer(numcodecs.blosc.decompress(raw), "<f4")
                    for f in reversed(filters):
                        z = f.decode(z)
                    z = z.reshape(nt, h, w)
                    s = [(max(l, i * n), min(u, (i + 1) * n)) for l, u, i, n in ((t0, t0 + len(DATES), t, nt), (r0, r1, y, h), (c0, c1, x, w))]
                    a[tuple(slice(p - o, q - o) for (p, q), o in zip(s, (t0, r0, c0)))] = z[tuple(slice(p - i * n, q - i * n) for (p, q), i, n in zip(s, (t, y, x), (nt, h, w)))]
        out = bilinear(a, lat[r0:r1], lon[c0:c1])
        print("MERRA2", v, np.nanmin(out), np.nanmax(out), np.isfinite(out).all(0).sum(), f"{size / 1e6:.0f} MB", flush=True)
        np.save(OUT / f"MERRA2-{v}.npy", out.astype("f4"))
    np.savez(OUT / "MERRA2-grid.npz", lat=lat[r0:r1], lon=lon[c0:c1])


def dods(raw, shape):
    """The single float array of a DAP2 answer: two big-endian lengths, then values."""
    head, body = raw.split(b"\nData:\n", 1)
    n = int(np.prod(shape))
    assert np.frombuffer(body[:8], ">u4").tolist() == [n, n], head[:300]
    return np.frombuffer(body[8 : 8 + 4 * n], ">f4").reshape(shape)


def jra_month(job):
    v, month = job
    path = OUT / f"jra/{v}-{month:%Y%m}.npy"
    if path.exists():
        return
    folder, code, name = JRA[v]
    days = month.days_in_month
    url = f"{NCAR}{folder}/{month:%Y%m}/jra3q.{folder}.{code}.{name}.{month:%Y%m}0100_{month:%Y%m}{days}23.nc.dods"
    shape = (24 * days, ROWS[1] - ROWS[0] + 1, COLS[1] - COLS[0] + 1)
    raw = get(f"{url}?{name}.{name}[0:1:{shape[0] - 1}][{ROWS[0]}:1:{ROWS[1]}][{COLS[0]}:1:{COLS[1]}]")
    a = dods(raw, shape)
    assert np.isfinite(a).all() and abs(a).max() < 1e4
    a = a.reshape(days, 24, *shape[1:])
    d = a.min(1) - 273.15 if v == "tasmin" else a.max(1) - 273.15 if v == "tasmax" else a.sum(1) * 3600
    tmp = path.with_suffix(".part")
    with tmp.open("wb") as f:
        np.save(f, d.astype("f4"))
    tmp.replace(path)
    print("JRA3Q", v, month.strftime("%Y-%m"), flush=True)


def jra():
    (OUT / "jra").mkdir(exist_ok=True)
    months = [m for m in pd.date_range(DATES[0], DATES[-1], freq="MS") if m.year != 2016]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(jra_month, [(v, m) for m in months for v in JRA]))
    base = NCAR + "minmax_surf/199501/jra3q.minmax_surf.0_0_0.tmpmax2m-hgt-fc-gauss.1995010100_1995013123.nc.dods?"
    lat = np.frombuffer(get(f"{base}lat[{ROWS[0]}:1:{ROWS[1]}]").split(b"\nData:\n", 1)[1][8:], ">f8")
    lon = np.frombuffer(get(f"{base}lon[{COLS[0]}:1:{COLS[1]}]").split(b"\nData:\n", 1)[1][8:], ">f8")
    np.savez(OUT / "JRA3Q-grid.npz", lat=lat[::-1], lon=lon)
    for v in JRA:
        out = np.full((len(DATES), len(SITES)), np.nan, "f4")
        for m in months:
            k = (DATES.year == m.year) & (DATES.month == m.month)
            out[k] = bilinear(np.load(OUT / f"jra/{v}-{m:%Y%m}.npy")[:, ::-1], lat[::-1], lon)
        np.save(OUT / f"JRA3Q-{v}.npy", out)


def heights():
    """Each model's own surface height at the stations, interpolated like its weather."""
    g = np.load(OUT / "MERRA2-grid.npz")
    need = np.zeros((len(g["lat"]), len(g["lon"])), bool)
    i, j = np.searchsorted(g["lat"], SITES.lat) - 1, np.searchsorted(g["lon"], SITES.lon) - 1
    for a in (0, 1):
        for b in (0, 1):
            need[i + a, j + b] = True
    z = np.zeros(need.shape)

    def one(k):
        q = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M&community=AG&format=JSON&time-standard=UTC"
             f"&start=19900101&end=19900101&longitude={g['lon'][k[1]]}&latitude={g['lat'][k[0]]}")
        z[k] = json.loads(get(q))["geometry"]["coordinates"][2]

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, zip(*np.nonzero(need))))
    np.save(OUT / "MERRA2-height.npy", bilinear(z, g["lat"], g["lon"]))
    name = "gp-sfc-cn-gauss"
    raw = get(f"{NCAR}tl479_surf/194709/jra3q.tl479_surf.0_3_4.{name}.1947090100_1947090100.nc.dods?{name}.{name}[0:1:0][{ROWS[0]}:1:{ROWS[1]}][{COLS[0]}:1:{COLS[1]}]")
    h = dods(raw, (1, ROWS[1] - ROWS[0] + 1, COLS[1] - COLS[0] + 1))[0] / 9.80665
    base = NCAR + "minmax_surf/199501/jra3q.minmax_surf.0_0_0.tmpmax2m-hgt-fc-gauss.1995010100_1995013123.nc.dods?"
    lat = np.frombuffer(get(f"{base}lat[{ROWS[0]}:1:{ROWS[1]}]").split(b"\nData:\n", 1)[1][8:], ">f8")
    lon = np.frombuffer(get(f"{base}lon[{COLS[0]}:1:{COLS[1]}]").split(b"\nData:\n", 1)[1][8:], ">f8")
    np.save(OUT / "JRA3Q-height.npy", bilinear(h[::-1], lat[::-1], lon))


def members():
    import cdsapi

    (OUT / "eda").mkdir(exist_ok=True)

    def job(args):
        year, half = args
        path = OUT / f"eda/{year}-{half}.grib"
        if path.exists():
            return
        tmp = path.with_suffix(".part")
        cdsapi.Client(quiet=True, progress=False).retrieve("reanalysis-era5-single-levels", {
            "product_type": ["ensemble_members"],
            "variable": ["maximum_2m_temperature_since_previous_post_processing", "minimum_2m_temperature_since_previous_post_processing", "total_precipitation"],
            "year": [str(year)], "month": [f"{k:02d}" for k in range(6 * half + 1, 6 * half + 7)],
            "day": [f"{k:02d}" for k in range(1, 32)], "time": [f"{k:02d}:00" for k in range(0, 24, 3)],
            "area": [53.5, 1.5, 42, 15], "data_format": "grib", "download_format": "unarchived"}, str(tmp))
        tmp.replace(path)
        print("EDA", year, half, f"{path.stat().st_size / 1e6:.0f} MB", flush=True)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(job, [(y, h) for y in MEMBER_YEARS for h in (0, 1)]))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    for name in sys.argv[1:] or ["merra", "jra", "members"]:
        globals()[name]()
        print(name, "done", flush=True)
