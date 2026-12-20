"""KNMI surface checks. Never promote a partial daily sample to an annual statistic."""

from .memory import wait_for_ram
import numpy as np
import pandas as pd
import rasterio
from scipy.ndimage import map_coordinates, uniform_filter
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
from .knmi_grids import ARCHIVE, PRODUCTS, filename, check, nc
from .exposure import DATA, OUT, WORK, ROOT, YEARS, VARIABLES, reduce_daily
from .scale import xy, blocks, SCALES
from .process import TRANSFORM


def geometry():
    with np.load(WORK / "grid.npz") as g:
        return g["mask"], xy(g["lon"], g["lat"])


def sample(ds, p, order):
    x, y = p.T * 1000
    rc = np.vstack(((y - ds["y"][0]) / 1000, (x - ds["x"][0]) / 1000))
    return map_coordinates(ds["prediction"][0].filled(np.nan), rc, order=order, cval=np.nan)


def write(name, mask, fields):
    folder = OUT / "layers"
    folder.mkdir(exist_ok=True, parents=True)
    with rasterio.open(
        folder / f"{name}.tif",
        "w",
        driver="GTiff",
        width=mask.shape[1],
        height=mask.shape[0],
        count=len(fields),
        crs="EPSG:4326",
        transform=TRANSFORM,
        dtype="float32",
        compress="deflate",
        predictor=3,
        nodata=np.nan,
    ) as f:
        for i, (label, a) in enumerate(fields.items(), 1):
            field = np.full(mask.shape, np.nan, "f4")
            field[mask] = a
            f.write(field, i)
            f.set_band_description(i, label)


def geography(mask, p, stations):
    with np.load(WORK / "geography.npz") as g:
        elev = g["elevation"]
        coast = g["coast"]
    a = np.full(mask.shape, np.nan)
    a[mask] = elev

    def smooth(x):
        return uniform_filter(x, size=(5, 9), mode="constant")

    support = np.maximum(smooth(mask.astype(float)), 1e-8)
    a = np.nan_to_num(a)
    relief = np.sqrt(np.maximum(0, smooth(a * a) / support - (smooth(a) / support) ** 2))[mask]
    return dict(
        elevation=elev, coast_km=coast, local_sd=relief, station_km=cKDTree(stations).query(p)[0]
    )


def pilot():
    OUT.mkdir(parents=True, exist_ok=True)
    mask, p = geometry()
    d = pd.Timestamp("2015-07-01")
    path = ARCHIVE / "Tg1.nc"
    if not path.exists():
        path = ARCHIVE / "Tg1" / filename("Tg1", d)
    check(path, d)
    with np.load(ROOT / f"daily/tas/2015/{d.date()}.npz") as f:
        c = f["raw"][mask].astype(float) / 10 - 273.15
    e = np.load(WORK / "tas-2015.npy", mmap_mode="r")[d.day_of_year - 1].astype(float)
    rows = []
    associations = []
    with nc.Dataset(path) as ds:
        j, i = np.where(~np.ma.getmaskarray(ds["stations"][0]) & (ds["stations"][0].filled(0) > 0))
        points = np.column_stack([ds["x"][:].data[i], ds["y"][:].data[j]]) / 1000
        if not 10 <= len(points) <= 60:
            raise ValueError(len(points))
        geo = geography(mask, p, points)
        for order in (0, 1):
            obs = sample(ds, p, order)
            ok = np.isfinite(obs + c + e)
            gain = abs(e - obs) - abs(c - obs)
            if order == 1:
                write("2015-07-01-Tg1", mask, dict(knmi=obs, chelsa=c, era=e, av=gain))
                for label, x in geo.items():
                    associations.append(
                        dict(variable=label, n=ok.sum(), rho=spearmanr(x[ok], gain[ok]).statistic)
                    )
            for k in (0, *SCALES):
                data = pd.DataFrame(dict(knmi=obs[ok], chelsa=c[ok], era=e[ok]))
                if k:
                    data = data.groupby(blocks(p[ok], k)).mean()
                for source in ("chelsa", "era"):
                    diff = data[source] - data.knmi
                    rows.append(
                        dict(
                            date=d.date(),
                            interpolation=["nearest", "linear"][order],
                            km=k,
                            model=source,
                            cells=len(data),
                            bias=diff.mean(),
                            mae=diff.abs().mean(),
                            rmse=np.sqrt((diff**2).mean()),
                            spatial_sd=data[source].std(),
                            knmi_sd=data.knmi.std(),
                            spatial_r=data[source].corr(data.knmi),
                        )
                    )
    pd.DataFrame(rows).to_csv(OUT / "pilot.csv", index=False, float_format="%.6f")
    pd.DataFrame(associations).to_csv(OUT / "geography.csv", index=False, float_format="%.6f")


def official():
    mask, p = geometry()
    for product, v in zip(PRODUCTS, VARIABLES, strict=True):
        prev = None
        for year in YEARS:
            dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
            files = [ARCHIVE / product / filename(product, d) for d in dates]
            if not all(f.exists() for f in files):
                prev = None
                continue
            wait_for_ram(2048)
            x = np.empty((len(dates), mask.sum()), "f4")
            for i, (d, f) in enumerate(zip(dates, files, strict=True)):
                check(f, d)
                with nc.Dataset(f) as ds:
                    x[i] = sample(ds, p, 1)
            np.save(DATA / f"knmi-{v}-{year}.npy", x)
            np.savez(DATA / f"knmi-{v}-{year}.npz", **reduce_daily(x, v, dates, prev))
            prev = x[-31:].copy()


if __name__ == "__main__":
    pilot()
    official()
