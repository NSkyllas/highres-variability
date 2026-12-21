"""Common-support comparisons on WorldClim cells, preserving missing values."""

import json
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from .extension_archive import ROOT, CACHE, OUT, wait_for_ram
from .extension_scores import YEARS, source, reduce_months, save
from .process import TRANSFORM
from .swiss_archive import GRID
from .metrics import variability


def footprint(country):
    tr = from_origin(3, 54, 1 / 24, 1 / 24)
    shapes = json.loads((ROOT / "countries.json").read_text())["features"]
    poly = next(f["geometry"] for f in shapes if f["properties"]["ADM0_A3"] == country)
    lakes = json.loads((ROOT / "lakes.json").read_text())["features"]
    mask = geometry_mask([poly], (216, 192), tr, invert=True) & geometry_mask(
        [f["geometry"] for f in lakes], (216, 192), tr
    )
    y, x = np.where(mask)
    return mask[y.min() : y.max() + 1, x.min() : x.max() + 1], tr @ rasterio.Affine.translation(
        x.min(), y.min()
    )


def blocks(a, r, c):
    return np.mean([a[r + i, c + j] for i in range(-2, 3) for j in range(-2, 3)], axis=0)


def chelsa(country, x, y):
    tr = GRID if country == "CHE" else TRANSFORM
    col, row = (~tr) @ (x, y)
    r, c = np.floor(row).astype(int), np.floor(col).astype(int)
    mid = []
    prec = []
    for yr in YEARS:
        with np.load(CACHE / f"{country}-{yr}.npz") as f:
            a = (f["tasmin"] + f["tasmax"]) / 2
            keep = (r >= 2) & (c >= 2) & (r + 2 < a.shape[0]) & (c + 2 < a.shape[1])
            for values, z in [(mid, a), (prec, f["pr"])]:
                b = np.full(len(x), np.nan)
                b[keep] = blocks(z, r[keep], c[keep])
                values.append(b)
    return np.stack(mid), np.stack(prec)


def build():
    rows = []
    for country in ["CHE", "NLD"]:
        wait_for_ram(2048)
        mask, tr = footprint(country)
        r, c = np.where(mask)
        x, y = tr @ (c + 0.5, r + 0.5)
        mid, pr = chelsa(country, x, y)
        for v, base in [("mid", mid), ("prec", pr)]:
            data = {"CHELSA": base}
            for p in ["WorldClim", "TerraClimate"]:
                if v == "mid":
                    a = (source(p, "tmin", x, y) + source(p, "tmax", x, y)) / 2
                else:
                    a = source(p, "prec", x, y)
                data[p] = reduce_months(a, v == "prec")
            ok = np.isfinite(np.stack(list(data.values()))).all((0, 1))
            layers = {}
            for name, a in data.items():
                sd, trend, resid = variability(a, YEARS)
                layers.update(
                    {
                        name + "_mean": a.mean(0),
                        name + "_sd": sd,
                        name + "_residual_sd": resid,
                        name + "_trend_decade": trend,
                    }
                )
            for k in ["mean", "sd", "residual_sd", "trend_decade"]:
                z = np.stack([layers[p + "_" + k] for p in data])
                layers["range_" + k] = np.ptp(z, axis=0)
                for i, p in enumerate(list(data)[1:], 1):
                    layers["CHELSA_minus_" + p + "_" + k] = z[0] - z[i]
            OUT.mkdir(exist_ok=True, parents=True)
            with rasterio.open(
                OUT / f"{country}-{v}.tif",
                "w",
                driver="GTiff",
                width=mask.shape[1],
                height=mask.shape[0],
                count=len(layers),
                crs=4326,
                transform=tr,
                dtype="float32",
                nodata=-9999,
                compress="deflate",
            ) as f:
                f.update_tags(
                    period="1990-2019",
                    units="degC" if v == "mid" else "mm",
                    metric="annual Tmin/Tmax midpoint" if v == "mid" else "annual precipitation",
                )
                for i, (name, z) in enumerate(layers.items(), 1):
                    a = np.full(mask.shape, -9999, "f4")
                    a[r[ok], c[ok]] = z[ok]
                    f.write(a, i)
                    f.set_band_description(i, name)
                    q = np.quantile(z[ok], [0.1, 0.5, 0.9])
                    rows.append(
                        dict(
                            country=country,
                            metric=v,
                            layer=name,
                            candidates=len(x),
                            cells=ok.sum(),
                            p10=q[0],
                            median=q[1],
                            p90=q[2],
                        )
                    )
    save("maps", pd.DataFrame(rows))


if __name__ == "__main__":
    build()
