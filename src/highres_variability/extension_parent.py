"""Retrieve CRU TS 4.09 monthly parent fields for a paired WorldClim comparison."""

import gzip
import shutil
import tempfile
import netCDF4 as nc
import numpy as np
import requests
from .extension_archive import CACHE, wait_for_ram
from .product_archive import SITES

BASE = "https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.09/cruts.2503051245.v4.09/"


def build():
    for v in ["tmn", "tmx", "pre"]:
        for y in range(1981, 2020, 10):
            dst = CACHE / f"cru-{v}-{y}.npy"
            if dst.exists():
                continue
            wait_for_ram(2048)
            url = BASE + f"{v}/cru_ts4.09.{y}.{y + 9}.{v}.dat.nc.gz"
            with tempfile.NamedTemporaryFile(dir=CACHE) as tmp:
                with requests.get(url, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    with gzip.GzipFile(fileobj=r.raw) as gz:
                        shutil.copyfileobj(gz, tmp, 1048576)
                tmp.flush()
                with nc.Dataset(tmp.name) as f:
                    t = f["time"]
                    dates = nc.num2date(t[:], t.units)
                    assert [(d.year, d.month) for d in dates] == [
                        (y + i // 12, 1 + i % 12) for i in range(120)
                    ]
                    x = abs(f["lon"][:][:, None] - SITES.lon.values).argmin(0)
                    j = abs(f["lat"][:][:, None] - SITES.lat.values).argmin(0)
                    a = (
                        f[v][:, j.min() : j.max() + 1, x.min() : x.max() + 1]
                        .astype(float)
                        .filled(np.nan)
                    )
                    np.save(dst, a[:, j - j.min(), x - x.min()])
                    print(dst.name, f[v].units, flush=True)


if __name__ == "__main__":
    build()
