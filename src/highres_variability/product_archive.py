"""Cache annual extractions of the E-OBS ensemble mean for both station networks."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
import numpy as np
import pandas as pd
import requests
import netCDF4 as nc
from .download import ROOT
from .memory import wait_for_ram

CACHE = ROOT / "session8"
OUT = Path("results/session-8")
SITES = pd.read_csv("results/session-7/sites.csv", dtype={"station": str})
DATES = pd.date_range("1990-01-01", "2019-12-31")
FIELDS = {"tg": "tas", "tn": "tasmin", "tx": "tasmax", "rr": "pr"}
BASE = "https://knmi-ecad-assets-prd.s3.amazonaws.com/ensembles/data/Grid_0.1deg_reg_ensemble/"


def get(job):
    key, years = job
    name = f"{key}_ens_mean_0.1deg_reg_{years}_v33.0e.nc"
    path = CACHE / name
    if path.exists():
        return
    tmp = path.with_suffix(".partial")
    for attempt in range(6):
        wait_for_ram(2048)
        try:
            n = tmp.stat().st_size if tmp.exists() else 0
            with requests.get(
                BASE + name, headers={"Range": f"bytes={n}-"}, stream=True, timeout=90
            ) as r:
                r.raise_for_status()
                if not r.headers.get("Content-Range", "").startswith(f"bytes {n}-"):
                    raise ValueError("Range mismatch")
                with tmp.open("ab") as f:
                    for part in r.iter_content(524288):
                        f.write(part)
                if tmp.stat().st_size != int(r.headers["Content-Range"].split("/")[-1]):
                    raise ValueError(name)
            tmp.replace(path)
            print(name, flush=True)
            return
        except requests.RequestException:
            if attempt == 5:
                raise
            time.sleep(2**attempt)


def build():
    CACHE.mkdir(exist_ok=True)
    jobs = [(k, y) for y in ("1995-2010", "1980-1994", "2011-2025") for k in FIELDS]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(get, jobs))


if __name__ == "__main__":
    build()
