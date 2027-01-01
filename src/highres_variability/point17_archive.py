"""Inputs for v3 points 17 and 15a: CHELSAcerra and CERRA daily mean temperature at the stations, Swiss terrain.

Run with HIGHRES_DATA pointing at a local working folder; copy the results to the Storage Box afterwards
(project skill, "Data").

    python -m src.highres_variability.point17_archive chelsacerra
    python -m src.highres_variability.point17_archive cerra      # needs CDSAPI_URL and CDSAPI_KEY
    python -m src.highres_variability.point17_archive dem
"""

import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

from .download import ROOT

CACHE = ROOT / "point17"
STATIONS = pd.read_csv("results/session-16/stations.csv", dtype={"station": str})
YEARS = range(1990, 2016)  # CHELSAcerra ends in 2015
BUCKET = "https://zhc-c.s3.cloud.switch.ch/chelsa02/"
PREFIX = "chelsa/europe/daily/tas/{year}/CERRA/"
NAME = re.compile(r"CHELSA_tas_(\d\d)_(\d\d)_(\d{4})_V\.1\.0\.tif")


def published(year):
    """Days of one year that CHELSAcerra has on S3 (only days 1-17 of each month were there on 1 January 2027)."""
    text = requests.get(BUCKET, params={"list-type": 2, "prefix": PREFIX.format(year=year), "max-keys": 1000}, timeout=60).text
    if "<IsTruncated>false</IsTruncated>" not in text:
        raise ValueError("Listing truncated")
    return sorted(pd.Timestamp(int(y), int(m), int(d)) for d, m, y in NAME.findall(text))


def one_day(day):
    """CHELSAcerra at every station for one day, in degrees C; the pixel containing the station, as for CHELSA."""
    import rasterio
    from rasterio.transform import rowcol

    source = f"/vsicurl/{BUCKET}{PREFIX.format(year=day.year)}CHELSA_tas_{day.day:02}_{day.month:02}_{day.year}_V.1.0.tif"
    for attempt in range(6):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), rasterio.open(source) as f:
                if (f.crs.to_epsg() != 4326 or f.dtypes[0] != "uint16" or f.scales[0] != 0.1 or (f.offsets[0] or 0) != 0
                        or not np.allclose(f.res, (1 / 120, 1 / 120), rtol=1e-8)):
                    raise ValueError("Unexpected grid or encoding")
                r, c = (np.asarray(i) for i in rowcol(f.transform, STATIONS.lon.to_numpy(), STATIONS.lat.to_numpy()))
                out = np.empty(len(r), "f4")
                for band in np.unique(r // 512):
                    k = r // 512 == band
                    top, left = r[k].min(), c[k].min()
                    a = f.read(1, window=((top, r[k].max() + 1), (left, c[k].max() + 1)))
                    out[k] = a[r[k] - top, c[k] - left]
                bad = out == f.nodata if f.nodata is not None else np.zeros(len(out), bool)
            return np.where(bad, np.nan, out * 0.1 - 273.15).astype("f4")
        except Exception as exc:
            if attempt == 5:
                raise RuntimeError(str(day.date())) from exc
            time.sleep(2**attempt)


def chelsacerra():
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(12) as pool:
        for y in YEARS:
            path = CACHE / f"chelsacerra-{y}.npz"
            if path.exists():
                continue
            days = published(y)
            t = time.monotonic()
            a = np.stack(list(pool.map(one_day, days)))
            np.savez(path, tas=a, dates=np.array([d.strftime("%Y-%m-%d") for d in days]))
            print("chelsacerra", y, len(days), round(time.monotonic() - t), flush=True)


def cerra_year(year):
    """CERRA 2 m temperature, 3-hourly analyses averaged to daily means at the stations' nearest grid points.

    One CDS request per year (the queue wait dominates; CDS allows one queued request per dataset),
    saved as one file per month. Only months not yet saved are requested.
    """
    import cdsapi
    import eccodes as ec

    months = [m for m in range(1, 13) if not (CACHE / f"cerra-{year}-{m:02}.npy").exists()]
    if not months:
        return
    grib = CACHE / f"cerra-{year}.grib"
    if not grib.exists():
        tmp = grib.with_suffix(".partial")
        cdsapi.Client(quiet=True).retrieve("reanalysis-cerra-single-levels", dict(
            variable=["2m_temperature"], level_type="surface_or_atmosphere", data_type="reanalysis",
            product_type="analysis", year=[str(year)], month=[f"{m:02}" for m in months],
            day=[f"{i:02}" for i in range(1, 32)], time=[f"{i:02}:00" for i in range(0, 24, 3)],
            data_format="grib"), str(tmp))
        tmp.replace(grib)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
    dates = dates[dates.month.isin(months)]
    row = {int(d.strftime("%Y%m%d")): i for i, d in enumerate(dates)}
    values = np.full((len(dates), 8, len(STATIONS)), np.nan, "f4")
    idx = None
    with grib.open("rb") as f:
        while (g := ec.codes_grib_new_from_file(f)) is not None:
            try:
                date, hour = ec.codes_get(g, "dataDate"), ec.codes_get(g, "dataTime")
                if (date not in row or hour % 300 or ec.codes_get(g, "shortName") != "2t"
                        or ec.codes_get(g, "units") != "K" or not np.isnan(values[row[date], hour // 300, 0])):
                    raise ValueError(f"Unexpected or repeated message {date} {hour} in {grib.name}")
                if idx is None:
                    lon = ec.codes_get_array(g, "longitudes")
                    lat = ec.codes_get_array(g, "latitudes")
                    lon[lon > 180] -= 360
                    idx = np.array([np.argmin(((lon - x) * np.cos(np.deg2rad(y))) ** 2 + (lat - y) ** 2)
                                    for x, y in zip(STATIONS.lon, STATIONS.lat)])
                    if max(np.hypot(lon[idx] - STATIONS.lon, lat[idx] - STATIONS.lat)) > 0.08:
                        raise ValueError("Station far from the nearest CERRA point")
                    if not (CACHE / "cerra-points.csv").exists():
                        pd.DataFrame({"lon": lon[idx], "lat": lat[idx]}).to_csv(CACHE / "cerra-points.csv", index=False)
                values[row[date], hour // 300] = ec.codes_get_values(g)[idx] - 273.15
            finally:
                ec.codes_release(g)
    if np.isnan(values).any():
        raise ValueError(f"Missing messages in {grib.name}")
    for m in months:
        np.save(CACHE / f"cerra-{year}-{m:02}.npy", values[dates.month == m].mean(1))
    grib.unlink()  # the fields are not kept: only the station values are needed (v3 point 17)


def cerra():
    CACHE.mkdir(parents=True, exist_ok=True)
    for y in YEARS:  # one at a time: CDS rejects parallel queued requests for this dataset
        cerra_year(y)
        print("cerra", y, flush=True)


def dem():
    """Copernicus DEM GLO-90 tiles covering Switzerland (public COGs on AWS)."""
    folder = ROOT / "dem-glo90-che"
    folder.mkdir(parents=True, exist_ok=True)
    for lat in range(45, 48):
        for lon in range(5, 11):
            name = f"Copernicus_DSM_COG_30_N{lat:02}_00_E{lon:03}_00_DEM"
            path = folder / f"{name}.tif"
            if path.exists():
                continue
            r = requests.get(f"https://copernicus-dem-90m.s3.amazonaws.com/{name}/{name}.tif", timeout=120)
            if r.status_code == 404:
                print("no tile", name, flush=True)  # sea or outside the product
                continue
            r.raise_for_status()
            path.with_suffix(".partial").write_bytes(r.content)
            path.with_suffix(".partial").replace(path)
            print("dem", name, len(r.content), flush=True)


if __name__ == "__main__":
    {"chelsacerra": chelsacerra, "cerra": cerra, "dem": dem}[sys.argv[1]]()
