"""Winter and summer daily diagnostics for three years a decade apart."""

import pandas as pd
from .download import ROOT

CACHE = ROOT / "s9"
DATES = [(y, m) for y in (1990, 2000, 2010) for m in (1, 7)]

import numpy as np
from .extension_archive import wait_for_ram
from .product_archive import SITES
from .product_ranges import Remote
import h5py


def emo(job):
    v, year, month = job
    start = pd.Timestamp(year, month, 1).day_of_year - 1
    dst = CACHE / f"emo-{year}-{month}-{v}.npy"
    if dst.exists():
        return
    url = f"https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-EFAS/meteorological_forcings/EMO-1arcmin/{v}/EMO-1arcmin-{v}_{year}.nc"
    with Remote(url) as r, h5py.File(r) as f:
        x = abs(f["lon"][:][:, None] - SITES.lon.values).argmin(0)
        y = abs(f["lat"][:][:, None] - SITES.lat.values).argmin(0)
        a = f[v]
        print(v, a.attrs["units"], f["time"].attrs["units"], flush=True)
        assert np.array_equal(f["time"][start : start + 31], np.arange(start, start + 31))
        for i in range(31):
            wait_for_ram(2048)
            path = CACHE / f"emo-{year}-{month}-{v}-{i}.npy"
            if path.exists():
                continue
            z = a[start + i, y.min() : y.max() + 1, x.min() : x.max() + 1].astype(float)[
                y - y.min(), x - x.min()
            ]
            z[z == a.attrs["_FillValue"]] = np.nan
            np.save(path, z * a.attrs["scale_factor"] + a.attrs.get("add_offset", 0))
            print(v, i, r.total, flush=True)
        np.save(
            dst, np.stack([np.load(CACHE / f"emo-{year}-{month}-{v}-{i}.npy") for i in range(31)])
        )


def retrieve():
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(emo, [(v, y, m) for y, m in DATES[1:] for v in ("tn", "tx", "pr")]))


def cerra(year, month):
    import cdsapi
    import eccodes as ec

    path = CACHE / f"cerra-{year}-{month}.grib"
    if not path.exists():
        tmp = path.with_suffix(".partial")
        cdsapi.Client(quiet=True).retrieve(
            "reanalysis-cerra-single-levels",
            dict(
                variable=["2m_temperature"],
                level_type="surface_or_atmosphere",
                data_type="reanalysis",
                product_type="analysis",
                year=[str(year)],
                month=[f"{month:02}"],
                day=[f"{i:02}" for i in range(1, 32)],
                time=[f"{i:02}:00" for i in range(0, 24, 3)],
                data_format="grib",
            ),
            str(tmp),
        )
        tmp.replace(path)
    samples = []
    with path.open("rb") as f:
        for i in range(248):
            g = ec.codes_grib_new_from_file(f)
            try:
                assert ec.codes_get(g, "dataDate") == year * 10000 + month * 100 + 1 + i // 8
                assert ec.codes_get(g, "dataTime") == 300 * (i % 8)
                assert ec.codes_get(g, "shortName") == "2t" and ec.codes_get(g, "units") == "K"
                if i == 0:
                    lon = ec.codes_get_array(g, "longitudes")
                    lat = ec.codes_get_array(g, "latitudes")
                    lon[lon > 180] -= 360
                    idx = [
                        np.argmin(((lon - x) * np.cos(np.deg2rad(y))) ** 2 + (lat - y) ** 2)
                        for x, y in zip(SITES.lon, SITES.lat)
                    ]
                    assert max(np.hypot(lon[idx] - SITES.lon, lat[idx] - SITES.lat)) < 0.08
                samples.append(ec.codes_get_values(g)[idx] - 273.15)
            finally:
                ec.codes_release(g)
    np.save(CACHE / f"cerra-{year}-{month}.npy", np.array(samples).reshape(31, 8, -1).mean(1))


if __name__ == "__main__":
    import sys

    CACHE.mkdir(exist_ok=True)
    if "emo" in sys.argv:
        retrieve()
    else:
        for y, m in DATES[1:]:
            if not (CACHE / f"cerra-{y}-{m}.npy").exists():
                cerra(y, m)
                print(y, m, flush=True)
