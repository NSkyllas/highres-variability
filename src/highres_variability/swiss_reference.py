"""MeteoSwiss grid and homogeneous temperature archives."""

import json
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from .swiss_archive import CACHE, sites

STAC = "https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-surface-derived-grid/items/archive-ch"
BASE = "https://data.geo.admin.ch/ch.meteoschweiz.ogd-nbcn/"
FIELDS = {"tabsd": "tas", "tmind": "tasmin", "tmaxd": "tasmax", "rhiresd": "pr"}


def get(job):
    url, path = job
    if path.exists():
        return
    for attempt in range(5):
        try:
            with requests.get(url, stream=True, timeout=100) as r:
                if r.status_code == 404 and path.suffix == ".csv":
                    return
                r.raise_for_status()
                tmp = path.with_suffix(".partial")
                with tmp.open("wb") as f:
                    for part in r.iter_content(262144):
                        f.write(part)
                tmp.replace(path)
                print(path.name, flush=True)
                return
        except requests.RequestException:
            if attempt == 4:
                print("failed", path.name, flush=True)
                return
            time.sleep(2**attempt)


def build():
    meta = CACHE / "stac.json"
    get((STAC, meta))
    inventory = CACHE / "nbcn.csv"
    get((BASE + "ogd-nbcn_meta_stations.csv", inventory))
    eligible = {
        row.split(";")[0].lower() for row in inventory.read_text(encoding="latin1").splitlines()[1:]
    }
    jobs = [
        (BASE + f"{s}/ogd-nbcn_{s}_d_historical.csv", CACHE / f"hom-{s}.csv")
        for s in sites().station.str.lower()
        if s in eligible
    ]
    assets = json.loads(meta.read_text())["assets"]
    for y in range(1990, 2020):
        for field, v in FIELDS.items():
            (url,) = [
                a["href"]
                for k, a in assets.items()
                if "." + field + "_ch" in k and f"_{y}0101" in k
            ]
            jobs.append((url, CACHE / f"{v}-{y}.nc"))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(get, jobs))
    missing = [path.name for _, path in jobs if not path.exists()]
    if missing:
        raise RuntimeError(f"Missing reference files: {missing}")


if __name__ == "__main__":
    build()
