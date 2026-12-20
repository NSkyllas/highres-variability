"""Count complete calendar years from daily values and retain overlapping years."""

import re
from pathlib import Path
import numpy as np
import pandas as pd
from .swiss import CACHE, NETWORKS, VARIABLES
from .download import ROOT
from .validate import paired
from .process import stations, land
from .memory import wait_for_ram

OUT = Path("results/session-6")
DATES = pd.date_range("1990-01-01", "2019-12-31")
YEARS = list(range(1990, 2020))


def complete(frame):
    if frame.index.has_duplicates:
        raise ValueError("Duplicate station day")
    a = frame.reindex(DATES)
    valid = np.isfinite(a.to_numpy(dtype=float))
    return np.logical_and.reduceat(valid, np.flatnonzero(DATES.day_of_year == 1), axis=0)


def entry(country, network, station, lon, lat, height, valid, segments=1):
    return dict(
        country=country,
        network=network,
        station=str(station),
        lon=lon,
        lat=lat,
        height=height,
        years=int(valid.sum()),
        segments=segments,
        **dict(zip(map(str, YEARS), valid.astype(int), strict=True)),
    )


def swiss():
    for k in NETWORKS:
        meta = pd.read_csv(CACHE / f"{k}-stations.csv", sep=";", encoding="latin1").set_index(
            "station_abbr"
        )
        for path in sorted(CACHE.glob(f"{k}_*.csv.gz")):
            wait_for_ram(2048)
            code = path.name.split("_")[1].split(".")[0]
            m = meta.loc[code]
            if m.station_canton == "FL":
                continue
            d = pd.read_csv(path, parse_dates=["date"], index_col="date")[VARIABLES]
            if (d.rre150d0 < 0).any() or (d.iloc[:, :3].abs() > 65).any().any():
                raise ValueError(code)
            v = complete(d)
            args = [
                code,
                m.station_coordinates_wgs84_lon,
                m.station_coordinates_wgs84_lat,
                m.station_height_masl,
            ]
            if k == "smn":
                yield entry("CHE", "auto", *args, v.all(1))
            yield entry("CHE", k, *args, v[:, 3])


def austria():
    sites = pd.read_csv("results/session-5/austria.csv").set_index("station")
    for path in sorted((ROOT / "session5").glob("at-*.csv")):
        wait_for_ram(2048)
        d = pd.read_csv(path)
        d.index = pd.to_datetime(d.time.str[:10])
        for number, s in d.groupby("station"):
            m = sites.loc[number]
            v = complete(s[["tl_mittel", "tlmin", "tlmax", "rr"]])
            args = [number, m.lon, m.lat, m.altitude]
            yield entry("AUT", "auto", *args, v.all(1), m.segments)
            yield entry("AUT", "combined_rain", *args, v[:, 3], m.segments)


def dutch():
    sites = stations(2019)
    height = {}
    for line in (ROOT / "knmi/2019.txt").read_text().splitlines():
        if re.match(r"^#\s+\d{3}\s+", line):
            height[int(line.split()[1])] = float(line.split()[4])
    v = np.array([np.stack([np.isfinite(x).all(0) for _, x, _ in paired(y)]) for y in YEARS])
    for i, m in sites[land()[sites.r, sites.c]].iterrows():
        args = [m.station, m.lon, m.lat, height[m.station]]
        yield entry("NLD", "auto", *args, v[:, :, i].all(1))
        yield entry("NLD", "automatic_rain", *args, v[:, -1, i])
    gauges = pd.read_csv("results/session-3/gauges.csv").set_index("station").query("land")
    counts = pd.DataFrame(0, index=YEARS, columns=gauges.index)
    for path in sorted((ROOT / "gauges").glob("????-??.txt")):
        wait_for_ram(2048)
        d = pd.read_csv(
            path, comment="#", names=["station", "date", "value"], skipinitialspace=True
        ).drop_duplicates()
        if d.duplicated(["station", "date"]).any():
            raise ValueError(path)
        d["year"] = (
            pd.to_datetime(d.date.astype(str), format="%Y%m%d") - pd.Timedelta(days=1)
        ).dt.year
        counts += (
            d.groupby(["year", "station"])
            .value.count()
            .unstack()
            .reindex_like(counts)
            .fillna(0)
            .astype(int)
        )
    for number, m in gauges.iterrows():
        valid = counts[number].to_numpy() == np.where(np.array(YEARS) % 4 == 0, 366, 365)
        if valid.sum() != m.complete:
            raise ValueError(number)
        yield entry("NLD", "manual", number, m.lon, m.lat, np.nan, valid)


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    data = pd.DataFrame([*dutch(), *austria(), *swiss()])
    if data.duplicated(["country", "network", "station"]).any():
        raise ValueError("Duplicate station")
    data.to_csv(OUT / "sites.csv", index=False, float_format="%.6f")
    print(data.query("years>=20").groupby(["country", "network"]).size())


if __name__ == "__main__":
    build()
