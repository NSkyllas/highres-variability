"""Read the Dutch subset from Copernicus geo-chunked ERA5 surface data."""
from datetime import date
from pathlib import Path
import os

import numcodecs
import numpy as np
import requests

from .download import ROOT
from .era5 import LAT, LON

BASE = "https://arco.datastores.ecmwf.int/cadl-arco-geo-002/arco/reanalysis_era5_single_levels/sfc/geoChunked.zarr/"
CACHE = ROOT/"cds/arco"
SIZE = 67584


def hour(year):
    return (date(year, 1, 1)-date(1940, 1, 1)).days*24


def download():
    key = os.getenv("CDSAPI_KEY")
    if not key:
        key = next(line.split(":", 1)[1].strip() for line in
                   (Path.home()/".cdsapirc").read_text().splitlines() if line.startswith("key:"))
    CACHE.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        session.headers.update({"Authorization": "Bearer "+key})

        def get(name):
            r = session.get(BASE+name, timeout=90)
            r.raise_for_status()
            return r.content

        for name, sl, expected in [("latitude", slice(562, 576), LAT[::-1]),
                                   ("longitude", slice(732, 751), LON)]:
            coord = np.frombuffer(numcodecs.blosc.decompress(get(name+"/0")), "<f8")
            np.testing.assert_array_equal(coord[sl], expected)
        for j in range(10, 18):
            axis = np.frombuffer(numcodecs.blosc.decompress(get(f"time/{j}")), "<i8")
            np.testing.assert_array_equal(axis, (np.arange(len(axis))+41138*j)*3600-946771200)
        for field in ("tp", "t2m"):
            for j in range(hour(1990)//SIZE, hour(2020)//SIZE+1):
                for a in range(140, 144):
                    for b in range(183, 188):
                        path = CACHE/f"{field}-{j}.{a}.{b}"
                        if not path.exists():
                            raw = get(f"{field}/{j}.{a}.{b}")
                            if len(numcodecs.blosc.decompress(raw)) != SIZE*16*4:
                                raise ValueError(path)
                            tmp = path.with_suffix(path.suffix+".tmp")
                            tmp.write_bytes(raw)
                            tmp.replace(path)


def series(field, extra_hours=1):
    """Include the following midnight for the last precipitation interval."""
    start, stop = hour(1990), hour(2020)+extra_hours
    out = np.empty((stop-start, 14, 19), dtype="f4")
    for j in range(start//SIZE, (stop-1)//SIZE+1):
        block = np.empty((SIZE, 16, 20), dtype="f4")
        for a in range(4):
            for b in range(5):
                raw = (CACHE/f"{field}-{j}.{a+140}.{b+183}").read_bytes()
                x = np.frombuffer(numcodecs.blosc.decompress(raw), "<f4").reshape(SIZE, 4, 4)
                block[:, a*4:a*4+4, b*4:b*4+4] = x
        left, right = max(j*SIZE, start), min((j+1)*SIZE, stop)
        out[left-start:right-start] = block[left-j*SIZE:right-j*SIZE, 15:1:-1, :19]
    if not np.isfinite(out).all():
        raise ValueError(f"Incomplete {field}")
    return out


if __name__ == "__main__":
    download()
