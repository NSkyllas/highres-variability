"""Product values at the Session 16 stations, read remotely and kept only at those points."""

from concurrent.futures import ThreadPoolExecutor
import io
import sys
import time
import xml.etree.ElementTree as ET

import netCDF4 as nc
import numcodecs
import numpy as np
import pandas as pd
import rasterio
import requests
import tifffile

from . import earthhub, product_arco
from .arco import BASE, SIZE, hour
from .coverage_sites import DATES
from .download import ROOT, read_range, url
from .memory import wait_for_ram
from .sixteen_sites import CACHE, OUT, VARS

SITES = pd.read_csv(OUT / "sites.csv", dtype={"station": str}).query("network=='minmax'").sort_values(["country", "station"]).reset_index(drop=True)
HEAD = 8192  # holds the tags and the first 1,100 tile offsets


def tiff(source):
    """Header of one CHELSA file, padded so that only the first tile offsets are read."""
    head, etag = read_range(source, 0, HEAD - 1)
    with tifffile.TiffFile(io.BytesIO(head + bytes(65536 - HEAD))) as tif:
        p = tif.pages[0]
        g = p.geotiff_tags
        tags = {i.attrib["name"]: i.text for i in ET.fromstring(p.tags[42112].value)}
        if not (p.shape == (20880, 43200) and p.tilewidth == p.tilelength == 512 and p.nodata == 65535 and p.dtype == np.uint16
                and np.allclose(g["ModelTiepoint"][3:5], [-180.000138889, 83.999860415], rtol=0, atol=1e-7)
                and np.allclose(g["ModelPixelScale"][:2], 1 / 120, rtol=1e-8)
                and float(tags["SCALE"]) == 0.1 and float(tags["OFFSET"]) == 0):
            raise ValueError("Unexpected grid or encoding")
        offsets = p.dataoffsets
        if max(p.tags[324].valueoffset + 4 * (9 * 85 + 45), 0) >= HEAD:
            raise ValueError("Tile offsets outside header")
    return p, offsets, etag


def pixels(lon, lat):
    """Row and column of the CHELSA pixel containing each point."""
    return ((83.999860415 - lat) * 120).astype(int), ((lon + 180.000138889) * 120).astype(int)


def centre(r, c):
    return -180.000138889 + (c + 0.5) / 120, 83.999860415 - (r + 0.5) / 120


def slow(source, r, c):
    """GDAL reader for the few files that store their tile offsets elsewhere."""
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_CACHEMAX=16000000), rasterio.open("/vsicurl/" + source) as f:
        if f.shape != (20880, 43200) or f.nodata != 65535 or f.scales[0] != 0.1 or f.offsets[0] != 0:
            raise ValueError("Unexpected grid or encoding")
        out = np.empty(len(r), "u2")
        for row in np.unique(r // 512):
            k = r // 512 == row
            top, left = r[k].min(), c[k].min()
            a = f.read(1, window=((top, r[k].max() + 1), (left, c[k].max() + 1)))
            out[k] = a[r[k] - top, c[k] - left]
    return out


def points(source, r, c):
    p, offsets, etag = tiff(source)
    if not offsets[(r[0] // 512) * 85 + c[0] // 512]:
        print("other layout", source.rsplit("/", 1)[1], flush=True)
        return slow(source, r, c)
    out = np.full(len(r), 65535, "u2")
    tile = (r // 512) * 85 + c // 512
    for row in np.unique(r // 512):
        need = np.unique(tile[r // 512 == row])
        first, last = need[0], need[-1]
        start, end = offsets[first], offsets[last + 1]
        if not 0 < end - start < 4_000_000:
            raise ValueError("Unexpected tile order")
        block, _ = read_range(source, start, end - 1, etag)
        for t in need:
            a = p.decode(block[offsets[t] - start : offsets[t + 1] - start], int(t))[0].squeeze()
            k = tile == t
            out[k] = a[r[k] % 512, c[k] % 512]
    return out


def chelsa():
    folder = CACHE / "chelsa"
    folder.mkdir(exist_ok=True)
    r, c = pixels(SITES.lon.to_numpy(), SITES.lat.to_numpy())
    german = (SITES.country == "DEC").to_numpy()

    def get(job):
        v, day = job
        k = german if v == "tas" else np.ones(len(SITES), bool)
        for attempt in range(6):
            try:
                a = np.full(len(SITES), 65535, "u2")
                a[k] = points(url(v, day), r[k], c[k])
                return a
            except Exception as exc:
                if attempt == 5:
                    raise RuntimeError(f"{v} {day.date()}") from exc
                time.sleep(2**attempt)

    begin = time.monotonic()
    with ThreadPoolExecutor(12) as pool:
        for y in range(1990, 2020):
            for v in VARS:
                path = folder / f"{v}-{y}.npy"
                if path.exists():
                    continue
                a = np.stack(list(pool.map(get, [(v, d) for d in DATES[DATES.year == y]])))
                np.save(path, a)
            print("chelsa", y, round(time.monotonic() - begin), flush=True)
    for v in VARS:
        a = np.concatenate([np.load(folder / f"{v}-{y}.npy") for y in range(1990, 2020)])
        x = np.where(a == 65535, np.nan, a.astype("f4") / 10) - (0 if v == "pr" else 273.15)
        np.save(CACHE / f"CHELSA-{v}.npy", x.astype("f4"))


def corners(step=0.25):
    """Four surrounding quarter-degree points and bilinear weights at each CHELSA pixel centre."""
    lon, lat = centre(*pixels(SITES.lon.to_numpy(), SITES.lat.to_numpy()))
    i, j = np.floor(lat / step).astype(int), np.floor(lon / step).astype(int)
    u, v = lat / step - i, lon / step - j
    return [(i + a, j + b, (u if a else 1 - u) * (v if b else 1 - v)) for a in (0, 1) for b in (0, 1)]


def era5():
    folder = CACHE / "era5"
    folder.mkdir(exist_ok=True)
    key = next(x.split(":", 1)[1].strip() for x in (product_arco.Path.home() / ".cdsapirc").read_text().splitlines() if x.startswith("key:"))
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + key

    def get(name):
        for attempt in range(6):
            try:
                q = s.get(BASE + name, timeout=90)
                q.raise_for_status()
                return numcodecs.blosc.decompress(q.content)
            except (requests.RequestException, RuntimeError):
                if attempt == 5:
                    raise
                time.sleep(2**attempt)

    lat, lon = np.frombuffer(get("latitude/0"), "<f8"), np.frombuffer(get("longitude/0"), "<f8")
    n0, n1 = hour(1990), hour(2020) + 1
    w = corners()
    for field in ("t2m", "tp"):
        dest = folder / f"{field}.npy"
        if dest.exists():
            continue
        out = np.zeros((n1 - n0, len(SITES)), "f4")
        for i, j, weight in w:
            row, col = i + 360, j + 720
            np.testing.assert_allclose(lat[row], i / 4)
            np.testing.assert_allclose(lon[col], j / 4)
            for a, b in sorted(set(zip(row // 4, col // 4))):
                k = np.flatnonzero((row // 4 == a) & (col // 4 == b))
                for t in range(n0 // SIZE, (n1 - 1) // SIZE + 1):
                    path = folder / f"{field}-{t}.{a}.{b}.npy"
                    if path.exists():
                        z = np.load(path, mmap_mode="r")
                    else:
                        wait_for_ram(1200)
                        z = np.frombuffer(get(f"{field}/{t}.{a}.{b}"), "<f4").reshape(SIZE, 4, 4)
                        np.save(path, z)
                    l, u = max(n0, t * SIZE), min(n1, (t + 1) * SIZE)
                    out[l - n0 : u - n0, k] += z[l - t * SIZE : u - t * SIZE, row[k] % 4, col[k] % 4] * weight[k].astype("f4")
        assert np.isfinite(out).all()
        np.save(dest, out)
        print(field, flush=True)
    x = np.load(folder / "t2m.npy", mmap_mode="r")
    np.save(CACHE / "ERA5-tas.npy", x[:-1].reshape(len(DATES), 24, -1).mean(1) - 273.15)
    x = np.load(folder / "tp.npy", mmap_mode="r")
    np.save(CACHE / "ERA5-pr.npy", x[1:].reshape(len(DATES), 24, -1).sum(1) * 1000)


def extremes():
    """Daily minimum and maximum from ERA5 forecast intervals ending 01-24 UTC, as in earlier sessions."""
    folder = CACHE / "edh"
    folder.mkdir(exist_ok=True)
    with requests.Session() as s:
        earthhub.validate_store(s)
    w = corners()
    n0, n1, H = hour(1990) + 1, hour(2020) + 1, earthhub.HOURS
    blocks = sorted({(a, b) for i, j, _ in w for a, b in zip((360 - i) // 60, j // 60)})

    def job(args):
        field, t = args
        path = folder / f"{field}-{t}.npy"
        if path.exists():
            return
        out = np.zeros((H, len(SITES)), "f4")
        for a, b in blocks:
            wait_for_ram(1200)
            for attempt in range(6):
                try:
                    with requests.Session() as s:
                        z = np.frombuffer(numcodecs.blosc.decompress(earthhub.fetch(s, f"{field}/c/{t}/{a}/{b}")), "<f4").reshape(H, 60, 60)
                    break
                except (requests.RequestException, RuntimeError):
                    if attempt == 5:
                        raise
                    time.sleep(2**attempt)
            for i, j, weight in w:
                k = np.flatnonzero(((360 - i) // 60 == a) & (j // 60 == b))
                out[:, k] += z[:, (360 - i[k]) % 60, j[k] % 60] * weight[k].astype("f4")
        np.save(path, out)

    for field, v, fn in [("mn2t", "tasmin", np.min), ("mx2t", "tasmax", np.max)]:
        ts = range(n0 // H, (n1 - 1) // H + 1)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(job, [(field, t) for t in ts]))
        x = np.concatenate([np.load(folder / f"{field}-{t}.npy")[max(0, n0 - t * H) : n1 - t * H] for t in ts])
        x = fn(x.reshape(len(DATES), 24, -1), 1) - 273.15
        assert np.isfinite(x).all() and x.min() > -60 and x.max() < 55
        np.save(CACHE / f"ERA5-{v}.npy", x.astype("f4"))
        print(field, flush=True)


def related():
    """ERA5-Land and AgERA5 with the Session 8 reader."""
    product_arco.CACHE, product_arco.SITES = CACHE, SITES
    for k in product_arco.STORES:
        product_arco.collect(k)


def eobs():
    for key, v in {"tg": "tas", "tn": "tasmin", "tx": "tasmax", "rr": "pr"}.items():
        parts = []
        for period in ("1980-1994", "1995-2010", "2011-2025"):
            wait_for_ram(1200)
            with nc.Dataset(ROOT / f"session8/{key}_ens_mean_0.1deg_reg_{period}_v33.0e.nc") as f:
                t, x = f["time"], f[key]
                d = pd.DatetimeIndex(nc.num2date(t[:], t.units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
                x.set_var_chunk_cache(4000000, 31, 0.75)
                r = abs(f["latitude"][:][:, None] - SITES.lat.values).argmin(0)
                c = abs(f["longitude"][:][:, None] - SITES.lon.values).argmin(0)
                use = np.flatnonzero((d >= DATES[0]) & (d <= DATES[-1]))
                a = np.full((len(use), len(SITES)), np.nan, "f4")
                for region in SITES.country.unique():
                    k = np.flatnonzero(SITES.country == region)
                    rr, cc = r[k], c[k]
                    for i in range(0, len(use), 16):
                        z = x[use[i] : use[min(i + 16, len(use)) - 1] + 1, rr.min() : rr.max() + 1, cc.min() : cc.max() + 1]
                        a[i : i + 16, k] = z.astype("f4").filled(np.nan)[:, rr - rr.min(), cc - cc.min()]
                parts.append(a)
        a = np.concatenate(parts)
        assert len(a) == len(DATES)
        np.save(CACHE / f"EOBS-{v}.npy", a)
        print(key, np.isfinite(a).all(0).sum(), flush=True)


if __name__ == "__main__":
    for step in sys.argv[1:] or ["chelsa", "era5", "extremes", "related", "eobs"]:
        globals()[step]()
