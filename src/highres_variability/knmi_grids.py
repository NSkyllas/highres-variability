"""Resumable KNMI Open Data downloads. Never log temporary URLs or credentials."""

import os
import re
import time
import netCDF4 as nc
import numpy as np
import pandas as pd
import requests
from .download import ROOT

ARCHIVE = ROOT / "knmi-grid"
PRODUCTS = {"Tg1": 5, "Tn1": 2, "Tx1": 2, "Rd1": 5}
BASE = "https://api.dataplatform.knmi.nl/open-data/v1/datasets"
DOC = "https://developer.dataplatform.knmi.nl/open-data-api"


def filename(product, date):
    stamp = "080000" if product == "Rd1" else "000000"
    end = date + pd.Timedelta(days=1)
    return f"INTER_OPER_R___{product.upper()}_____L3__{date:%Y%m%d}T{stamp}_{end:%Y%m%d}T{stamp}_{PRODUCTS[product]:04d}.nc"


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
            fn = filename(k, d)
            dest = ARCHIVE / k / fn
            if dest.exists():
                continue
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
