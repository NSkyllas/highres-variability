"""Read selected NetCDF4 chunks with bounded HTTPS range requests."""

import io
import time

import h5py
import numpy as np
import requests

from .product_archive import CACHE, DATES, SITES

CHIRPS = "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_daily/netcdf/p05/chirps-v2.0.{}.days_p05.nc"
W5 = "https://files.isimip.org/ISIMIP3a/InputData/climate/atmosphere/obsclim/global/daily/historical/CHELSA-W5E5/chelsa-w5e5_obsclim_{}_30arcsec_global_daily_{}.nc"


class Remote(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        self.client = requests.Session()
        self.pos = 0
        self.requests = 0
        self.total = 0
        self.buffers = []
        self.fetch(0, 65536)

    def fetch(self, start, n):
        end = start + n - 1
        for attempt in range(5):
            try:
                with self.client.get(
                    self.url, headers={"Range": f"bytes={start}-{end}"}, stream=True, timeout=45
                ) as r:
                    r.raise_for_status()
                    if r.status_code != 206 or not r.headers["Content-Range"].startswith(
                        f"bytes {start}-"
                    ):
                        raise ValueError("missing byte range")
                    self.length = int(r.headers["Content-Range"].split("/")[-1])
                    buf = r.content
                    if len(buf) != min(n, self.length - start):
                        raise ValueError("truncated range")
                    self.requests += 1
                    self.total += len(buf)
                    self.buffers.append((start, buf))
                    self.buffers = self.buffers[-12:]
                    return buf
            except requests.RequestException:
                if attempt == 4:
                    raise
                time.sleep(2**attempt)

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.length][whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, b):
        i = self.pos
        n = len(b)
        for start, buf in reversed(self.buffers):
            if start <= i and i + n <= start + len(buf):
                data = buf[i - start : i - start + n]
                break
        else:
            data = self.fetch(i, max(n, 16384))[:n]
        b[: len(data)] = data
        self.pos += len(data)
        return len(data)

    def close(self):
        self.client.close()
        super().close()


def extract(job):
    import pandas as pd

    from .memory import wait_for_ram

    k, period = job
    rain = k == "precip"
    path = CACHE / f"{k}-{period}.npy"
    if path.exists():
        return
    wait_for_ram(2048)
    u = CHIRPS.format(period) if rain else W5.format(k, period)
    with Remote(u) as f, h5py.File(f, rdcc_nbytes=1024) as a:
        x = a[k]
        days = pd.to_datetime(
            a["time"].attrs["units"].decode().split("since ")[1]
        ) + pd.to_timedelta(a["time"][:], unit="D")
        expected = DATES[DATES.strftime("%Y" if rain else "%Y%m") == str(period)]
        assert days.equals(expected)
        lat = a["latitude" if rain else "lat"][:]
        lon = a["longitude" if rain else "lon"][:]
        s = SITES.query("country=='CHE'") if rain else SITES
        r = abs(lat[:, None] - s.lat.values).argmin(0)
        c = abs(lon[:, None] - s.lon.values).argmin(0)
        assert (
            np.max(abs(lat[r] - s.lat.values)) < 0.026
            and np.max(abs(lon[c] - s.lon.values)) < 0.026
        )
        nt, h, w = x.chunks
        z = np.full((len(days), len(s)), np.nan, "f4")
        for b, d in set(zip(r // h, c // w)):
            ix = (r // h == b) & (c // w == d)
            y0, y1 = r[ix].min(), r[ix].max() + 1
            x0, x1 = c[ix].min(), c[ix].max() + 1
            for j in range(0, len(days), nt):
                block = x[j : j + nt, y0:y1, x0:x1]
                z[j : j + nt, ix] = block[:, r[ix] - y0, c[ix] - x0]
        z[z == x.attrs["_FillValue"][0]] = np.nan
        z = (
            z * np.asarray(x.attrs.get("scale_factor", 1)).item()
            + np.asarray(x.attrs.get("add_offset", 0)).item()
        )
        if not rain:
            z = z * 86400 if k == "pr" else z - 273.15
        print(k, period, f.requests, f.total, np.nanmin(z), np.nanmax(z), flush=True)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as stream:
            np.save(stream, z)
        tmp.replace(path)


def build(rain):
    from concurrent.futures import ProcessPoolExecutor

    jobs = (
        [("precip", y) for y in range(1990, 2020)]
        if rain
        else [
            (k, f"{y}{m:02}")
            for y in range(1990, 2017)
            for m in range(1, 13)
            for k in ("tas", "tasmin", "tasmax", "pr")
        ]
    )
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(extract, jobs))


if __name__ == "__main__":
    import sys

    build(sys.argv[1] == "rain")
