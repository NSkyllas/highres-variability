"""Audit observational support before expanding beyond the Netherlands."""

import json
import time
import numpy as np
import pandas as pd
import requests
from scipy.spatial.distance import cdist
from .download import ROOT
from .sequences import OUT
from .process import stations, land
from .validate import paired

CACHE = ROOT / "session5"
AT = "https://dataset.api.hub.geosphere.at/v1/station/historical/klima-v2-1d"
CH = "https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/ogd-smn_meta_"


def get(name, url, params=None):
    dest = CACHE / name
    if not dest.exists():
        r = requests.get(url, params=params, timeout=100)
        r.raise_for_status()
        tmp = dest.with_suffix(".part")
        tmp.write_bytes(r.content)
        tmp.replace(dest)
        time.sleep(1)
    return dest


def austria():
    sites = pd.DataFrame(json.loads(get("ats", AT + "/metadata").read_text())["stations"])
    sites = (
        sites.query("type=='COMBINED' and valid_from<'2000-01-02' and valid_to>'2009-12-30'")
        .set_index("id")
        .sort_index()
    )
    result = []
    for i in range(0, len(sites), 8):
        batch = sites.iloc[i : i + 8]
        ids = ",".join(map(str, batch.index))
        print(ids, flush=True)
        path = get(
            f"at-{ids}.csv",
            AT,
            dict(
                parameters="tl_mittel,tlmin,tlmax,rr",
                station_ids=ids,
                start="1990-01-01",
                end="2019-12-31",
                output_format="csv",
            ),
        )
        d = pd.read_csv(path)
        if d.duplicated(["station", "time"]).any():
            raise ValueError(path)
        d["year"] = d.time.str[:4].astype(int)
        counts = d.groupby(["station", "year"])[["tl_mittel", "tlmin", "tlmax", "rr"]].count()
        valid = counts.min(axis=1) == np.where(counts.index.get_level_values(1) % 4 == 0, 366, 365)
        batch = batch.copy()
        batch["years"] = valid.groupby(level=0).sum()
        batch["segments"] = d.groupby("station").substation.nunique()
        result.append(batch)
    return pd.concat(result).rename_axis("station").reset_index()


def swiss():
    s = pd.read_csv(get("chs", CH + "stations.csv"), sep=";", encoding="latin1")
    d = pd.read_csv(get("chinv", CH + "datainventory.csv"), sep=";", encoding="latin1")
    start = pd.to_datetime(d.data_since, format="%d.%m.%Y %H:%M")
    stop = pd.to_datetime(d.data_till, format="%d.%m.%Y %H:%M")
    use = (
        (start <= "1990-01-01")
        & (stop.isna() | (stop >= "2019-12-31"))
        & d.parameter_shortname.isin(["tre200d0", "tre200dn", "tre200dx", "rre150d0"])
    )
    count = d[use].groupby("station_abbr").parameter_shortname.nunique()
    return s[s.station_abbr.isin(count[count == 4].index)].rename(
        columns={
            "station_coordinates_wgs84_lat": "lat",
            "station_coordinates_wgs84_lon": "lon",
            "station_height_masl": "altitude",
        }
    )


def distances(sites):
    lat, lon = np.deg2rad(sites[["lat", "lon"]].to_numpy()).T
    xyz = np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    d = 2 * 6371 * np.arcsin(cdist(xyz, xyz) / 2)
    np.fill_diagonal(d, np.inf)
    return dict(
        sites=len(sites),
        median_neighbour=np.median(d.min(1)),
        p90_neighbour=np.percentile(d.min(1), 90),
        pairs10=(d <= 10).sum() // 2,
        pairs25=(d <= 25).sum() // 2,
    )


def run():
    CACHE.mkdir(exist_ok=True, parents=True)
    s = austria()
    s[["station", "name", "lat", "lon", "altitude", "years", "segments"]].to_csv(
        OUT / "austria.csv", index=False
    )
    at = s[s.years >= 20]
    ch = swiss()
    nl = stations(2019)
    valid = np.array(
        [
            np.logical_and.reduce([np.isfinite(x).all(0) for _, x, _ in paired(y)])
            for y in range(1990, 2020)
        ]
    )
    nl = nl[land()[nl.r, nl.c] & (valid.sum(0) >= 20)]
    g = pd.read_csv("results/session-3/gauges.csv").query("land and complete>=20")
    rows = [
        dict(network=k, **distances(z))
        for k, z in [
            ("NL_auto", nl),
            ("NL_gauges", g),
            ("AT_combined", at),
            ("AT_single_segment", at[at.segments == 1]),
            ("CH_inventory_only", ch),
        ]
    ]
    pd.DataFrame(rows).to_csv(OUT / "networks.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    run()
