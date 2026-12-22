"""Station records, land coverage and quality for the regions screened in Session 16."""

import io
import json
from pathlib import Path
import re
import zipfile

import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom
import shapely
from shapely.geometry import shape as geometry
from shapely.ops import unary_union

from .coverage_score import km, score, sphere
from .coverage_sites import DATES, YEARS, complete, entry
from .download import ROOT
from .memory import wait_for_ram
from .swiss_terrain import sample
from .terrain_support import supported

CACHE = ROOT / "session16"
OUT = Path("results/session-16")
VARS = ["tas", "tasmin", "tasmax", "pr"]
FRENCH = ["06", "11", "13", "30", "34", "66", "83", "84"]
REGIONS = {
    "FRM": [f"FR-{d}" for d in FRENCH],
    "DEC": ["DE-SN", "DE-ST", "DE-TH"],
}
BANDS = [("all", -1000, 9000), ("below 500 m", -1000, 500), ("500-1000 m", 500, 1000), ("from 1000 m", 1000, 9000)]


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")


def screen(d):
    """Remove impossible values. `d` has the columns in VARS on any daily index."""
    d = d.astype(float)
    t = d[VARS[:3]]
    d[VARS[:3]] = t.where((t > -50) & (t < 50))
    d["pr"] = d.pr.where((d.pr >= 0) & (d.pr < 800))
    # One tenth of a degree allows for rounding of separately reported values.
    bad = d.tasmin > d.tasmax + 0.1
    d.loc[bad, ["tasmin", "tasmax"]] = np.nan
    return d, int(bad.sum())


def france():
    cols = ["NUM_POSTE", "NOM_USUEL", "LAT", "LON", "ALTI", "AAAAMMJJ"]
    names = dict(zip(["TM", "TN", "TX", "RR"], VARS))
    for dep in FRENCH:
        wait_for_ram(1500)
        parts = []
        codes = ["Q" + k for k in names]
        for d in pd.read_csv(CACHE / f"fr/Q_{dep}.csv.gz", sep=";", usecols=cols + list(names) + codes, chunksize=200000,
                             dtype={"NUM_POSTE": str}):
            d = d[d.AAAAMMJJ.between(19900101, 20191231)]
            for k in names:
                d[k] = d[k].where(d["Q" + k] != 2)
            parts.append(d.drop(columns=codes))
        d = pd.concat(parts)
        d.index = pd.to_datetime(d.AAAAMMJJ.astype(str))
        for number, s in d.groupby("NUM_POSTE"):
            if s.index.has_duplicates:
                raise ValueError(number)
            m = s.iloc[-1]
            x, bad = screen(s[list(names)].rename(columns=names))
            moves = len(s[["LAT", "LON", "ALTI"]].drop_duplicates()) - 1
            yield dict(station=number, name=m.NOM_USUEL, lon=m.LON, lat=m.LAT, height=float(m.ALTI), moves=moves, max_move_km=np.nan,
                       inverted=bad, source="Q"), x


def read_zip(path, product):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.startswith("produkt"))
        d = pd.read_csv(io.BytesIO(z.read(name)), sep=";", skipinitialspace=True, na_values=[-999])
        d.columns = d.columns.str.strip()
        d.index = pd.to_datetime(d.MESS_DATUM.astype(str))
        d = d["1990":"2019"].rename(columns=product)
        g = next(n for n in z.namelist() if n.startswith("Metadaten_Geographie"))
        geo = pd.read_csv(io.BytesIO(z.read(g)), sep=";", encoding="latin1", skipinitialspace=True)
        geo.columns = geo.columns.str.strip()
    return d.reindex(columns=[v for v in VARS if v in product.values()]), geo


def germany():
    products = {"kl": dict(TMK="tas", TNK="tasmin", TXK="tasmax", RSK="pr"), "more_precip": dict(RS="pr")}
    for net, product in products.items():
        for path in sorted((CACHE / "de" / net).glob("*.zip")):
            d, geo = read_zip(path, product)
            if d.index.has_duplicates:
                raise ValueError(path)
            x, bad = screen(d.reindex(columns=VARS))
            end = pd.to_numeric(geo.bis_datum, errors="coerce").fillna(99999999)
            used = geo[(end >= 19900101) & (geo.von_datum <= 20191231)]
            last = used.iloc[-1]
            a, b = sphere(used["Geogr.Laenge"], used["Geogr.Breite"]), sphere(last["Geogr.Laenge"], last["Geogr.Breite"])
            yield dict(station=re.search(r"_(\d{5})_", path.name)[1], name=str(last.Stationsname).strip(), lon=last["Geogr.Laenge"],
                       lat=last["Geogr.Breite"], height=float(last.Stationshoehe), moves=len(used) - 1,
                       max_move_km=km(np.linalg.norm(a - b, axis=1)).max(), inverted=bad, source=net), x


def records():
    """Write daily arrays and one row per station and network."""
    rows, meta = [], []
    for region, source in [("FRM", france), ("DEC", germany)]:
        kept, ids, rain = [], [], {}
        for m, x in source():
            v = complete(x[VARS])
            sets = {"auto": v.all(1), "minmax": v[:, 1:].all(1), "gauge": v[:, 3]}
            if max(s.sum() for s in sets.values()) < 20:
                continue
            meta.append(dict(region=region, **m, **{k: int(s.sum()) for k, s in sets.items()}))
            args = [m["station"], m["lon"], m["lat"], m["height"]]
            for net in ("auto", "minmax"):
                if sets[net].sum() >= 20:
                    rows.append(entry(region, net, *args, sets[net]))
            e = entry(region, "rain", *args, sets["gauge"])
            if e["years"] >= 20 and e["years"] > rain.get(m["station"], e | {"years": 0})["years"]:
                rain[m["station"]] = e
            if sets["minmax"].sum() >= 20:
                kept.append(x[VARS].reindex(DATES).to_numpy("f4").T)
                ids.append(m["station"])
        rows += rain.values()
        np.savez_compressed(CACHE / f"{region}-daily.npz", station=np.array(ids), daily=np.stack(kept))
        print(region, len(ids), len(rain), flush=True)
    save("sites", rows)
    save("station-metadata", meta)


def land(region):
    """Land samples every 2 km in EPSG:3035 inside the region, without mapped lakes."""
    shapes = [f["geometry"] for f in json.loads((CACHE / "regions.json").read_text()) if f["properties"]["iso_3166_2"] in REGIONS[region]]
    assert len(shapes) == len(REGIONS[region])
    area = transform_geom(4326, 3035, shapely.geometry.mapping(unary_union([geometry(s) for s in shapes])))
    west, south, east, north = geometry(area).bounds
    step = 2000
    left, top = np.floor(west / step) * step, np.ceil(north / step) * step
    tr = from_origin(left, top, step, step)
    mask = geometry_mask([area], (int((top - south) / step) + 1, int((east - left) / step) + 1), tr, invert=True)
    r, c = np.where(mask)
    x, y = tr * (c + 0.5, r + 0.5)
    lon, lat = map(np.array, transform(3035, 4326, x, y))
    points, water = shapely.points(lon, lat), np.zeros(len(x), bool)
    box = shapely.box(lon.min(), lat.min(), lon.max(), lat.max())
    for f in json.loads((ROOT / "lakes.json").read_text())["features"]:
        lake = geometry(f["geometry"])
        if lake.intersects(box):
            water |= shapely.contains(lake, points)
    p = np.column_stack([x, y, lon, lat])[~water]
    with rasterio.Env(GDAL_CACHEMAX=32000000):
        return p, sample(p[:, 2], p[:, 3])


def verdict(row, base):
    dense = row["sites_per_10000"] >= 0.9 * base["sites_per_10000"]
    near = row["p90"] <= 1.1 * base["p90"]
    return dense and near and row["sites"] >= 20


def coverage():
    d = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    base = pd.read_csv("results/session-6/summary.csv").query("country=='NLD'").set_index("network")
    old = pd.read_csv("results/session-6/sites.csv", dtype={"station": str}).query("network=='auto' and years>=20")
    summary, bands, support = [], [], []
    for region in REGIONS:
        points, elev = land(region)
        np.savez(CACHE / f"{region}-land.npz", points=points, elevation=elev)
        for net, ref in [("auto", "auto"), ("minmax", "auto"), ("rain", "rain")]:
            s = d[(d.country == region) & (d.network == net)].reset_index(drop=True)
            for part, k, sites in [("whole", np.ones(len(elev), bool), s), ("below 500 m", elev < 500, s[s.height < 500].reset_index(drop=True))]:
                row, _, strata = score(region, f"{net}-{part[:5]}", sites, points[k], elev[k])
                summary.append(dict(part=part, meets=verdict(row, base.loc[ref]), dutch_density=base.sites_per_10000[ref], dutch_p90=base.p90[ref], **row))
                if part == "whole":
                    bands += strata
    for code in ("NLD", "CHE", *REGIONS):
        new = code in REGIONS
        with np.load((CACHE / f"{code}-land.npz") if new else ROOT / f"session6/{code}.npz") as f:
            points, elev = f["points"], f["elevation"]
        for net in ("auto", "minmax") if new else ("auto",):
            s = (d if new else old).query("country==@code and network==@net").reset_index(drop=True)
            z = supported(points, elev, s, 25) <= 250
            for band, low, high in BANDS:
                m = (elev >= low) & (elev < high)
                if m.any():
                    support.append(dict(region=code, network=net, band=band, land_km2=4 * m.sum(), stations=s.height.between(low, high, inclusive="left").sum(),
                                        supported_pct=100 * z[:, m].mean()))
    save("coverage", summary)
    save("elevation", bands)
    save("terrain-support", support)
    print(pd.DataFrame(summary)[["country", "network", "part", "sites", "sites_per_10000", "dutch_density", "p90", "dutch_p90", "meets"]].to_string())
    print(pd.DataFrame(support).round(1).to_string())


def shift(d):
    """Largest standard normal homogeneity statistic of a yearly difference series, and its break."""
    ok = np.flatnonzero(np.isfinite(d))
    z = d[ok]
    n = len(z)
    if n < 20 or z.std() == 0:
        return np.nan, -1, np.nan
    z = (z - z.mean()) / z.std(ddof=1)
    k = np.arange(3, n - 2)
    a, b = np.cumsum(z)[k - 1] / k, (z.sum() - np.cumsum(z)[k - 1]) / (n - k)
    t = k * a**2 + (n - k) * b**2
    i = t.argmax()
    return t[i], ok[k[i]], d[ok[k[i]:]].mean() - d[ok[: k[i]]].mean()


def critical(n, draws=20000, seed=16):
    """95% level of the statistic for independent normal years."""
    z = np.random.default_rng(seed).normal(size=(draws, n))
    z = (z - z.mean(1, keepdims=True)) / z.std(1, ddof=1, keepdims=True)
    c, k = np.cumsum(z, 1), np.arange(3, n - 2)
    a = c[:, k - 1]
    return np.quantile((a**2 / k + (c[:, -1:] - a) ** 2 / (n - k)).max(1), 0.95)


def yearly_means(x):
    y = DATES.year.to_numpy() - 1990
    return np.stack([x[..., y == i].mean(-1) for i in range(30)], -1)


def panels():
    """Region -> station table and observed daily values, station x input x day."""
    old = pd.read_csv("results/session-7/sites.csv", dtype={"station": str})
    x = np.stack([np.load(ROOT / f"s13/{v}.npy", mmap_mode="r").reshape(len(old), 6, -1)[:, 0] for v in VARS], 1)
    for c in ("NLD", "CHE"):
        k = (old.country == c).to_numpy()
        yield c, old[k].reset_index(drop=True), x[k]
    s = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    for c in REGIONS:
        with np.load(CACHE / f"{c}-daily.npz") as f:
            names, daily = f["station"], f["daily"]
        q = s.query("country==@c and network=='minmax'").set_index("station").loc[names].reset_index()
        yield c, q, daily


def quality():
    crit = {n: critical(n) for n in range(20, 31)}
    rows = []
    for c, s, x in panels():
        xyz = sphere(s.lon, s.lat)
        for j, v in enumerate(VARS[:3]):
            a = yearly_means(x[:, j])
            use = np.isfinite(a).sum(1) >= 20
            for i in np.flatnonzero(use):
                dist = km(np.linalg.norm(xyz - xyz[i], axis=1))
                order, common = [], np.isfinite(a[i])
                for k in np.argsort(dist):
                    # Nearest stations that keep at least 20 years shared by the whole group.
                    if k != i and use[k] and len(order) < 3 and (common & np.isfinite(a[k])).sum() >= 20:
                        order.append(k)
                        common = common & np.isfinite(a[k])
                if len(order) < 3:
                    continue
                t, at, size = shift(a[i] - a[order].mean(0))
                n = np.isfinite(a[i] - a[order].mean(0)).sum()
                rows.append(dict(region=c, station=s.station[i], variable=v, neighbours_km=dist[order].mean(), years=n, statistic=t,
                                 flagged=t > crit[n] if n >= 20 else np.nan, year=1990 + at, shift=size))
    t = pd.DataFrame(rows)
    save("breaks", t)
    t = t.dropna(subset=["flagged"])
    t["large"] = t.flagged.astype(bool) & (t["shift"].abs() >= 0.5)
    q = t.groupby(["region", "variable"]).agg(stations=("station", "size"), flagged=("flagged", "mean"), large=("large", "mean"),
                                              median_shift=("shift", lambda z: z.abs().median()), neighbours_km=("neighbours_km", "median")).reset_index()
    save("break-summary", q)
    print(q.round(2).to_string())


if __name__ == "__main__":
    records()
    coverage()
    quality()
