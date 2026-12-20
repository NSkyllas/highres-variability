"""Stream Swiss daily records, retaining small, restartable station subsets."""

import time
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .download import ROOT
from .memory import wait_for_ram

CACHE = ROOT / "session6"
VARIABLES = ["tre200d0", "tre200dn", "tre200dx", "rre150d0"]
NETWORKS = ["smn", "nime", "smn-precip"]


def download():
    CACHE.mkdir(exist_ok=True, parents=True)
    with requests.Session() as s:
        s.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=4, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504]
                )
            ),
        )
        for k in NETWORKS:
            base = f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-{k}"
            for meta in ["stations", "datainventory"]:
                path = CACHE / f"{k}-{meta}.csv"
                if not path.exists():
                    res = s.get(f"{base}/ogd-{k}_meta_{meta}.csv", timeout=60)
                    res.raise_for_status()
                    path.write_bytes(res.content)
            inv = pd.read_csv(path, sep=";", encoding="latin1")
            start = pd.to_datetime(inv.data_since, format="%d.%m.%Y %H:%M")
            stop = pd.to_datetime(inv.data_till, format="%d.%m.%Y %H:%M")
            ok = (
                (start <= "2000-01-01")
                & (stop.isna() | (stop >= "2009-12-31"))
                & (inv.parameter_shortname == "rre150d0")
            )
            codes = sorted(inv.station_abbr[ok].unique())
            print(k, len(codes), flush=True)
            for i, code in enumerate(codes):
                dest = CACHE / f"{k}_{code}.csv.gz"
                if dest.exists():
                    continue
                wait_for_ram(2048)
                tag = code.lower()
                url = f"{base}/{tag}/ogd-{k}_{tag}_d_historical.csv"
                with s.get(url, timeout=60, stream=True) as r:
                    r.raise_for_status()
                    r.raw.decode_content = True
                    d = pd.read_csv(
                        r.raw,
                        sep=";",
                        encoding="latin1",
                        usecols=lambda col: (
                            col in VARIABLES + ["station_abbr", "reference_timestamp"]
                        ),
                        dtype={"station_abbr": str},
                        low_memory=False,
                    )
                if not d.station_abbr.eq(code).all():
                    raise ValueError(code)
                d.index = pd.to_datetime(
                    d.reference_timestamp, format="%d.%m.%Y %H:%M"
                ).dt.normalize()
                d = d.reindex(columns=VARIABLES).dropna(how="all")
                if d.index.has_duplicates:
                    grouped = d.groupby(level=0)
                    d = grouped.first().mask(grouped.nunique() > 1)
                    print("duplicate-day review", code, flush=True)
                a = d.sort_index().loc["1990":"2019"].reindex(columns=VARIABLES)
                temp = dest.with_suffix(".part")
                a.to_csv(temp, compression="gzip", index_label="date")
                temp.replace(dest)
                print(k, i + 1, code, len(a), flush=True)
                time.sleep(0.25)


if __name__ == "__main__":
    download()
