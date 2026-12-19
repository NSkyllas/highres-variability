"""Estimate the effect of shifting a day boundary using hourly point samples."""
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from .download import ROOT
from .process import stations

SITES = [235, 260, 280, 310, 380]


def acquire():
    folder = ROOT/"hourly24"
    folder.mkdir(exist_ok=True, parents=True)
    for year in range(1990, 2020):
        dest = folder/f"{year}.txt"
        if dest.exists():
            continue
        response = requests.post("https://www.daggegevens.knmi.nl/klimatologie/uurgegevens",
                                 data=dict(stns=":".join(map(str, SITES)), vars="T",
                                           start=f"{year}010101", end=f"{year+1}010124"),
                                 timeout=90)
        response.raise_for_status()
        if b"STN,YYYYMMDD,HH" not in response.content or b",   24," not in response.content:
            raise ValueError(f"Check hourly data for {year}")
        tmp = dest.with_suffix(".tmp")
        tmp.write_bytes(response.content)
        tmp.replace(dest)
        time.sleep(1)


def windows(year):
    data = pd.read_csv(ROOT/f"hourly24/{year}.txt", comment="#", skipinitialspace=True,
                       names=["station", "date", "hour", "t"])
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
    idx = pd.date_range(dates[0], periods=24*len(dates)+6, freq="h")
    data["time"] = (pd.to_datetime(data.date.astype(str), format="%Y%m%d")
                    + pd.to_timedelta(data.hour-1, unit="h"))
    hourly = data.pivot(index="time", columns="station", values="t").reindex(
        index=idx, columns=SITES).to_numpy()/10
    return [hourly[h:h+len(dates)*24].reshape(len(dates), 24, -1).min(axis=1)
            for h in (0, 6)]


def compare(years, folder):
    records = []
    for year in years:
        base, shifted = windows(year)
        sites = stations(year).set_index("station")
        with np.load(ROOT/f"annual/{year}.npz") as f:
            model = f["tasmin"][:, pd.Index(f["station"]).get_indexer(SITES)]
        for i, stn in enumerate(SITES):
            a, b, m = base[:, i], shifted[:, i], model[:, i]
            ok = np.isfinite(a+b+m)
            if ok.sum() < 350:
                continue
            a, b, m = a[ok], b[ok], m[ok]
            records.append(dict(station=stn, name=sites.loc[stn, "name"], year=year, days=len(a),
                                frost_00=(a<0).sum(), frost_06=(b<0).sum(), chelsa=(m<0).sum(),
                                mae_00=np.abs(m-a).mean(), mae_06=np.abs(m-b).mean()))
    table = pd.DataFrame(records)
    folder.mkdir(exist_ok=True, parents=True)
    table.to_csv(folder/"windows.csv", index=False, float_format="%.5f")
    print(table.groupby("station").mean(numeric_only=True).round(2))


if __name__ == "__main__":
    acquire()
    compare(range(1990, 2020), Path("results/1990-2019"))
