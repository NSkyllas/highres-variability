"""Which of our reference stations E-OBS v33.0e is built from.

Downloads the official E-OBS station lists (one per variable) into the data cache and matches
our stations (results/session-16/stations.csv) to the nearest E-OBS station with at least one
year of data in 1990-2019. 'same site': within 1.5 km and 30 m of height; 'nearby': within 5 km.
E-OBS gives coordinates to 0.01 degrees, so a same site can be up to about 0.7 km away.

Run from the repository root: python -m src.highres_variability.eobs_stations
"""
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from .download import ROOT

VERSION = "v33.0e"
URL = "https://knmi-ecad-assets-prd.s3.amazonaws.com/ensembles/data/stations_info_{}_{}.txt"
LISTS = ROOT / "eobs-stations"
OUT = Path("results/iteration-2")
COUNTRIES = ["NETHERLANDS", "SWITZERLAND", "GERMANY", "FRANCE"]


def read(variable):
    path = LISTS / f"stations_info_{variable}_{VERSION}.txt"
    if not path.exists():
        LISTS.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL.format(variable, VERSION), path)
    t = pd.read_csv(path, sep="|", skipinitialspace=True)
    t.columns = [c.strip().lstrip("#").strip() for c in t.columns]
    t["NAME"], t["COUNTRY"] = t.NAME.str.strip(), t.COUNTRY.str.strip()
    start, stop = pd.to_datetime(t.START.str.strip()), pd.to_datetime(t.STOP.str.strip())
    t["years"] = (((stop.clip(upper="2019-12-31") - start.clip(lower="1990-01-01")).dt.days + 1).clip(lower=0) / 365.25).round(1)
    return t[t.COUNTRY.isin(COUNTRIES) & (t.years >= 1)].reset_index(drop=True)


def match():
    ours = pd.read_csv("results/session-16/stations.csv", dtype={"station": str})
    lat1, lon1 = np.deg2rad(ours.lat.values)[:, None], np.deg2rad(ours.lon.values)[:, None]
    rows = []
    for v in ("tg", "tn", "tx", "rr"):
        e = read(v)
        lat2, lon2 = np.deg2rad(e.LAT.values)[None], np.deg2rad(e.LON.values)[None]
        km = 12742 * np.arcsin(np.sqrt(np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2))
        k = km.argmin(1)
        near = km[np.arange(len(ours)), k]
        rows.append(pd.DataFrame({
            "region": ours.country, "station": ours.station, "variable": v, "km": near.round(2),
            "height_difference": (e.ELEV.values[k] - ours.height.values).round(0),
            "eobs_id": e.STATION.values[k], "eobs_name": e.NAME.values[k], "eobs_years": e.years.values[k],
        }))
    m = pd.concat(rows, ignore_index=True)
    m["match"] = np.select([(m.km <= 1.5) & (m.height_difference.abs() <= 30), m.km <= 5], ["same site", "nearby"], "none within 5 km")
    OUT.mkdir(parents=True, exist_ok=True)
    m.to_csv(OUT / "eobs-stations.csv", index=False)
    summary = pd.crosstab([m.region, m.variable], m.match).reset_index()
    summary.to_csv(OUT / "eobs-stations-summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    match()
