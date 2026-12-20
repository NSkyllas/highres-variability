"""Resumable KNMI Open Data downloads. Never log temporary URLs or credentials."""

import json
from functools import lru_cache
import os
import re
import time
import netCDF4 as nc
import numpy as np
import pandas as pd
import requests
from .download import ROOT
from .memory import wait_for_ram

ARCHIVE = ROOT / "knmi-grid"
PRODUCTS = {"Tg1": 5, "Tn1": 2, "Tx1": 2, "Rd1": 5}
BASE = "https://api.dataplatform.knmi.nl/open-data/v1/datasets"
DOC = "https://developer.dataplatform.knmi.nl/open-data-api"


def preferred(product, date):
    stamp = "080000" if product == "Rd1" else "000000"
    end = date + pd.Timedelta(days=1)
    return f"INTER_OPER_R___{product.upper()}_____L3__{date:%Y%m%d}T{stamp}_{end:%Y%m%d}T{stamp}_{PRODUCTS[product]:04d}.nc"


def revisions(names):
    result = {}
    for name in names:
        if re.fullmatch(
            r"INTER_OPER_R___[A-Z0-9]+_____L3__\d{8}T\d{6}_\d{8}T\d{6}_\d{4}\.nc", name
        ):
            result.setdefault(name[:-7], set()).add(name)
    return result


@lru_cache(maxsize=4)
def listing(product):
    path = ARCHIVE / f"{product}-listing.json"
    return revisions(json.loads(path.read_text())) if path.exists() else {}


def filename(product, date):
    standard = preferred(product, date)
    choices = listing(product).get(standard[:-7], set())
    if not choices or standard in choices or (ARCHIVE / product / standard).exists():
        return standard
    return max(choices)


def refresh(session, key, product, delay):
    url = f"{BASE}/{product}/versions/{PRODUCTS[product]}/files"
    cursor = preferred(product, pd.Timestamp("1990-01-01")).rsplit("T", 2)[0]
    end = preferred(product, pd.Timestamp("2020-01-01"))
    names = []
    while cursor < end:
        response = session.get(
            url,
            headers={"Authorization": key},
            params={"maxKeys": 1000, "startAfterFilename": cursor},
            timeout=60,
        )
        response.raise_for_status()
        page = response.json()
        batch = [item["filename"] for item in page["files"]]
        names.extend(batch)
        time.sleep(delay)
        if not page["isTruncated"]:
            break
        if not batch or batch[-1] <= cursor:
            raise ValueError("KNMI pagination stalled")
        cursor = batch[-1]
    path = ARCHIVE / f"{product}-listing.json"
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(names))
    tmp.replace(path)
    listing.cache_clear()


def schedule():
    dates = pd.date_range("1990-01-01", "2019-12-31")
    sample = pd.DatetimeIndex([f"{y}-{m:02}-15" for y in range(1990, 2020) for m in (1, 4, 7, 10)])
    for date in sample.append(dates.difference(sample)):
        for product in PRODUCTS:
            yield product, date


def check(path, date):
    with nc.Dataset(path) as ds:
        t = ds["time"]
        if nc.num2date(t[0], t.units).strftime("%Y%m%d") != date.strftime("%Y%m%d"):
            raise ValueError("Check date of " + str(path))
        field = ds["prediction"][0]
        if field.shape != (350, 300) or not np.isfinite(field.filled(np.nan)).any():
            raise ValueError("Invalid prediction")
        for axis in ("x", "y"):
            np.testing.assert_allclose(np.diff(ds[axis][:]), 1000)


def fetch():
    key = os.getenv("KNMI_API_KEY")
    delay = 3.64 if key else 1.6
    if not key:
        doc = requests.get(DOC, timeout=30)
        doc.raise_for_status()
        key = re.search(r"eyJ[\w.-]+", doc.text)[0]
    with requests.Session() as s:
        retry = 0
        for k, d in schedule():
            if not (ARCHIVE / f"{k}-listing.json").exists():
                ARCHIVE.mkdir(exist_ok=True, parents=True)
                refresh(s, key, k, delay)
            fn = filename(k, d)
            dest = ARCHIVE / k / fn
            if dest.exists():
                continue
            wait_for_ram(1024)
            dest.parent.mkdir(exist_ok=True, parents=True)
            url = f"{BASE}/{k}/versions/{PRODUCTS[k]}/files/{fn}/url"
            while True:
                try:
                    started = time.monotonic()
                    r = s.get(url, headers={"Authorization": key}, timeout=30)
                    if r.status_code == 429:
                        retry += 1
                        print(k, d.date(), "quota", retry, flush=True)
                        if retry >= 8:
                            raise RuntimeError("Quota unavailable after repeated retries")
                        time.sleep(
                            max(int(r.headers.get("Retry-After", "0")), min(300, 15 * 2**retry))
                        )
                        continue
                    if r.status_code == 404:
                        refresh(s, key, k, delay)
                        new = filename(k, d)
                        if new != fn:
                            fn = new
                            dest = ARCHIVE / k / fn
                            url = f"{BASE}/{k}/versions/{PRODUCTS[k]}/files/{fn}/url"
                            continue
                    if r.status_code in (401, 403, 404):
                        raise RuntimeError(f"{fn} HTTP {r.status_code}")
                    r.raise_for_status()
                    data = s.get(r.json()["temporaryDownloadUrl"], timeout=90)
                    data.raise_for_status()
                    tmp = dest.with_suffix(".part")
                    tmp.write_bytes(data.content)
                    check(tmp, d)
                    tmp.replace(dest)
                    print(k, d.date(), "verified", flush=True)
                    retry = 0
                    time.sleep(max(0, delay - (time.monotonic() - started)))
                    break
                except requests.RequestException:
                    retry += 1
                    if retry >= 8:
                        raise RuntimeError("KNMI transfer failed repeatedly") from None
                    time.sleep(20)


if __name__ == "__main__":
    fetch()
