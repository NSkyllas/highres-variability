"""Small Dutch OPeNDAP windows from NCAR GDEX d633000, the CHELSA NCAR path."""
import argparse
import calendar
from datetime import date, timedelta
import time

import numpy as np
import requests

from .download import ROOT

BASE = "https://thredds.rda.ucar.edu/thredds/dodsC/files/d633000/"
FIELDS = {"MN2T": ("fc.sfc.minmax", "128_202_mn2t"),
          "MX2T": ("fc.sfc.minmax", "128_201_mx2t"),
          "VAR_2T": ("an.sfc", "128_167_2t"),
          "MTPR": ("fc.sfc.meanflux", "235_055_mtpr")}
LAT = 90 - np.arange(145, 159)/4
LON = np.arange(12, 31)/4


def request_info(year, month, day, field):
    group, code = FIELDS[field]
    start = date(year, month, day)
    last = calendar.monthrange(year, month)[1]
    if field == "VAR_2T":
        span = f"{start:%Y%m}0100_{start:%Y%m}{last:02d}23"
        days = last
        selection = f"[0:1:{24*days-1}]"
    else:
        days = 15 if day == 1 else last-15
        end = start + timedelta(days=days)
        span = f"{start:%Y%m%d}06_{end:%Y%m%d}06"
        selection = f"[0:1:{2*days-1}][0:1:11]"
    url = (f"{BASE}e5.oper.{group}/{start:%Y%m}/e5.oper.{group}.{code}.ll025sc."
           f"{span}.nc.dods?{field}{selection}[145:1:158][12:1:30],utc_date")
    return start, days, url


def decode(content, field, start, days, LAT=LAT, LON=LON):
    """Read DAP2 XDR arrays, checking dimensions, UTC dates and spatial axes."""
    header, data = content.split(b"Data:\n", 1)
    if f"Float32 {field}[".encode() not in header:
        raise ValueError(header[:180])
    pos = 0

    def read(n, dtype=">i4"):
        nonlocal pos
        lengths = np.frombuffer(data, ">i4", 2, pos)
        if tuple(lengths) != (n, n):
            raise ValueError(f"Unexpected DAP shape {lengths}, expected {n}")
        x = np.frombuffer(data, dtype, n, pos+8)
        pos += 8 + x.nbytes
        return x

    a = read(days*24*len(LAT)*len(LON), ">f4").reshape(days, 24, len(LAT), len(LON))
    forecast = field != "VAR_2T"
    hours = (6, 18) if forecast else range(24)
    dates = [int(f"{start+timedelta(days=i):%Y%m%d}{h:02d}") for i in range(days) for h in hours]
    read(len(dates))
    if forecast:
        np.testing.assert_array_equal(read(12), np.arange(1, 13))
    np.testing.assert_allclose(read(len(LAT), ">f8"), LAT)
    np.testing.assert_allclose(read(len(LON), ">f8"), LON)
    np.testing.assert_array_equal(read(len(dates)), dates)
    if pos != len(data) or not np.isfinite(a).all() or np.max(np.abs(a)) > 1e5:
        raise ValueError("Invalid payload")
    if field != "MTPR" and (a.min() < 200 or a.max() > 350):
        raise ValueError("Temperature outside expected Kelvin range")
    return a.astype("float32")


def fetch(job):
    y, m, d, field = job
    start, days, url = request_info(*job)
    dest = ROOT / f"era5/{y}/{start}_{field}.npz"
    if dest.exists():
        return 0
    dest.parent.mkdir(exist_ok=True, parents=True)
    for attempt in range(5):
        try:
            r = requests.get(url, timeout=(15, 150))
            r.raise_for_status()
            a = decode(r.content, field, start, days)
            tmp = dest.with_suffix(".tmp")
            with tmp.open("wb") as stream:
                np.savez_compressed(stream, hourly=a, source=url)
            tmp.replace(dest)
            return len(r.content)
        except Exception as exc:
            if attempt == 4:
                print(job, str(exc)[:240], flush=True)
                return -1
            delay = 15*(attempt+1)
            if isinstance(exc, requests.HTTPError) and exc.response.status_code == 429:
                retry = exc.response.headers.get("Retry-After", "")
                delay = max(60*(attempt+1), int(retry) if retry.isdigit() else 0)
                print(job, "rate limited, waiting", delay, "seconds", flush=True)
            time.sleep(delay)


def jobs(years):
    return [(y, m, d, field) for y in years for m in range(1, 13)
            for field in FIELDS for d in ([1] if field == "VAR_2T" else [1, 16])]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--years", type=int, nargs="+", default=[2017, 2018, 2019, *range(1990, 2017)])
    p.add_argument("--minimum-only", action="store_true", help="Retrieve MN2T forecast files only")
    args = p.parse_args()
    start = time.monotonic()
    errors = size = 0
    pending = jobs(args.years)
    pending.sort(key=lambda j: 0 if j[0] >= 2017 else (1 if j[3] == "MN2T" else 2))
    # The preceding 18 UTC initialization supplies the first six midnight hours.
    edges = [(year-1, 12, 16, field) for year in args.years
             if year-1 not in args.years or year == 2017
             for field in ("MN2T", "MX2T", "MTPR")]
    pending = list(dict.fromkeys(edges + pending))
    if args.minimum_only:
        pending = [job for job in pending if job[3] == "MN2T"]
    for i, job in enumerate(pending, 1):
        n = fetch(job)
        if n != 0:
            time.sleep(1)
        errors += int(n < 0)
        size += max(n, 0)
        if i % 7 == 0:
            print(i, "errors", errors, "bytes", size, "seconds",
                  round(time.monotonic()-start), flush=True)
        if errors >= 8:
            break
    raise SystemExit(int(errors > 0))
