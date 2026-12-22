"""Read only Copernicus chunks intersecting the preselected stations."""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numcodecs
import numpy as np
import pandas as pd
import requests

from .memory import wait_for_ram
from .product_archive import CACHE, DATES, SITES

ROOT = "https://arco.datastores.ecmwf.int/cadl-arco-geo-"
STORES = {
    "ag": "001/arco/sis_agrometeorological_indicators/all",
    "t2m": "007/arco/reanalysis_era5_land/sfc-2m-temperature",
    "tp": "009/arco/reanalysis_era5_land/sfc-pressure-precipitation",
}
AG = ["Temperature_Air_2m_" + k + "_24h" for k in ("Mean", "Min", "Max")] + ["Precipitation_Flux"]


def collect(source):
    base = ROOT + STORES[source] + "/geoChunked.zarr/"
    folder = CACHE / source
    folder.mkdir(parents=True, exist_ok=True)
    key = next(
        x.split(":", 1)[1].strip()
        for x in (Path.home() / ".cdsapirc").read_text().splitlines()
        if x.startswith("key:")
    )

    def get(name):
        for attempt in range(6):
            try:
                r = requests.get(
                    base + name, headers={"Authorization": "Bearer " + key}, timeout=90
                )
                r.raise_for_status()
                return r
            except requests.RequestException as exc:
                missing = getattr(exc.response, "status_code", 0) == 404
                if attempt == 5 or missing:
                    raise
                time.sleep(2**attempt)

    m = get(".zmetadata").json()["metadata"]

    def axis(k, j=0):
        return np.frombuffer(
            numcodecs.blosc.decompress(get(f"{k}/{j}").content), m[k + "/.zarray"]["dtype"]
        )

    lat, lon = axis("latitude"), axis("longitude")
    r = abs(lat[:, None] - SITES.lat.values).argmin(0)
    c = abs(lon[:, None] - SITES.lon.values).argmin(0)
    assert (
        max(abs(lat[r] - SITES.lat.values)) < 0.051 and max(abs(lon[c] - SITES.lon.values)) < 0.051
    )
    ag = source == "ag"
    per = 1 if ag else 24
    zero = pd.Timestamp("1900" if ag else "1970")
    offset = (DATES[0] - zero).days * per - int(axis("time")[0]) + (source == "tp")
    stop = offset + len(DATES) * per
    step = m["time/.zarray"]["chunks"][0]
    for j in range(offset // step, (stop - 1) // step + 1):
        times = axis("time", j)
        start = max(offset, j * step)
        end = min(stop, (j + 1) * step)
        np.testing.assert_array_equal(
            times[start - j * step : end - j * step],
            np.arange(start, end) - offset + (DATES[0] - zero).days * per + (source == "tp"),
        )
    for field in AG if ag else [source]:
        spec = m[field + "/.zarray"]
        nt, h, w = spec["chunks"]
        assert spec["dtype"] == "<f4" and m[field + "/.zattrs"]["_ARRAY_DIMENSIONS"] == [
            "time",
            "latitude",
            "longitude",
        ]

        def job(args, field=field, nt=nt, h=h, w=w):
            j, b, d = args
            path = folder / f"{field}-{j}-{b}-{d}.npy"
            if path.exists():
                return
            wait_for_ram(2048)
            try:
                raw = get(f"{field}/{j}.{b}.{d}").content
                z = np.frombuffer(numcodecs.blosc.decompress(raw), "<f4").reshape(nt, h, w)
            except requests.HTTPError as exc:
                # Zarr leaves out chunks without any land.
                if exc.response.status_code != 404:
                    raise
                print("no land in chunk", field, j, b, d, flush=True)
                z = np.full((nt, h, w), np.nan, "f4")
            mask = (r // h == b) & (c // w == d)
            tmp = path.with_suffix(".part")
            with tmp.open("wb") as f:
                np.save(f, z[:, r[mask] % h, c[mask] % w])
            tmp.replace(path)

        blocks = sorted(set(zip(r // h, c // w)))
        a = np.full((len(DATES) * per, len(r)), np.nan, "f4")
        with ThreadPoolExecutor(5) as pool:
            for j in range(offset // nt, (stop - 1) // nt + 1):
                list(pool.map(job, [(j, b, d) for b, d in blocks]))
                l, u = max(offset, j * nt), min(stop, (j + 1) * nt)
                for b, d in blocks:
                    z = np.load(folder / f"{field}-{j}-{b}-{d}.npy")
                    a[l - offset : u - offset, (r // h == b) & (c // w == d)] = z[
                        l - j * nt : u - j * nt
                    ]
                print(field, j, len(blocks), flush=True)
        a[a < -1000] = np.nan
        if not ag:
            a = a.reshape(len(DATES), 24, -1)
        if field == "tp":
            out = {"pr": a.sum(1) * 1000}
        elif field == "t2m":
            out = {
                "tas": a.mean(1) - 273.15,
                "tasmin": a.min(1) - 273.15,
                "tasmax": a.max(1) - 273.15,
            }
        else:
            out = {
                ["tas", "tasmin", "tasmax", "pr"][AG.index(field)]: a
                if field == AG[-1]
                else a - 273.15
            }
        for v, x in out.items():
            print(v, np.nanmin(x), np.nanmax(x), np.isfinite(x).all(0).sum(), flush=True)
            np.save(CACHE / f"{'AgERA5' if ag else 'Land'}-{v}.npy", x)


if __name__ == "__main__":
    for k in STORES:
        collect(k)
