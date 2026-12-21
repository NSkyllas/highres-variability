"""Write native-resolution GIS layers with a band dictionary and coverage counts."""

import numpy as np
import pandas as pd
import rasterio
from .ten import CACHE, OUT, STATS, FIELDS, WINDOWS, grid, wait_for_ram
from .metrics import cv

DEFS = {
    "temp": ("degC", "Mean daily mean 2 m air temperature"),
    "tmin": ("degC", "Mean daily minimum temperature"),
    "tmax": ("degC", "Mean daily maximum temperature"),
    "rain": ("mm", "Total precipitation including snow water equivalent"),
    "dtr": ("degC", "Mean daily maximum minus minimum temperature"),
    "gdd5": ("degC day", "Sum of positive daily mean temperature departures above 5 degC"),
    "daily_change": (
        "degC",
        "Mean absolute difference between consecutive daily mean temperatures",
    ),
    "anomaly_sd": ("degC", "Sample SD of daily mean temperature anomalies"),
    "lag1": ("1", "Pearson correlation of consecutive daily temperature anomalies"),
    "cold": ("degC", "Lowest daily minimum"),
    "frost": ("days", "Count of daily minima below 0 degC"),
    "frost_run": ("days", "Longest run of minima below 0 degC"),
    "hot": ("degC", "Highest daily maximum"),
    "summer": ("days", "Count of maxima above 25 degC"),
    "warm_run": ("days", "Longest run of maxima at least 25 degC"),
    "wet_pct": ("%", "Days receiving at least 1 mm as a percentage of all days"),
    "intensity": ("mm", "Mean amount on days with at least 1 mm"),
    "rx1": ("mm", "Largest one-day precipitation"),
    "rx5": ("mm", "Largest five-day total wholly inside window"),
    "dry": ("days", "Longest run below 1 mm per day"),
    "wet_run": ("days", "Longest run of days with at least 1 mm"),
    "dry14": ("%", "Percentage of years with at least 14 consecutive dry days"),
    "any_frost": ("%", "Percentage of years with at least one subzero minimum"),
    "onset": ("days", "Start of first six-day run above 5 degC in Jan-Jun relative to March 1"),
    "end": ("days", "Start of first six-day run below 5 degC in Jul-Dec relative to March 1"),
    "length": ("days", "End minus onset"),
    "last": ("days", "Last Jan-Jun frost relative to March 1"),
    "first_frost": ("days", "First Jul-Dec frost relative to March 1"),
    "ffp": ("days", "Days strictly between last Jan-Jun and first Jul-Dec frost"),
    **{
        f"gdd{n}": (
            "days",
            f"First date reaching {n} degree days above 5 degC since Jan 1 relative to March 1",
        )
        for n in (100, 250, 500)
    },
}


def layers():
    for w in WINDOWS:
        band = 0
        for i, (window, k) in enumerate(FIELDS):
            if w != window:
                continue
            for stat in (
                ["mean", "years"]
                if k in ["dry14", "any_frost"]
                else STATS + (["cv"] if k == "rain" else [])
            ):
                band += 1
                unit, definition = DEFS[k]
                if stat == "years":
                    unit = "years"
                if stat == "trend":
                    unit += " per decade"
                if stat == "cv":
                    unit = "%"
                yield dict(
                    window=w,
                    band=band,
                    index=i,
                    metric=k,
                    stat=stat,
                    unit=unit,
                    definition=definition,
                    name=f"{w}_{k}_{stat}",
                )


def write(path, mask, tr, items, values):
    temp = path.with_suffix(".tmp")
    with (
        rasterio.Env(GDAL_CACHEMAX=24000000),
        rasterio.open(
            temp,
            "w",
            driver="GTiff",
            crs=4326,
            transform=tr,
            width=mask.shape[1],
            height=mask.shape[0],
            count=len(items),
            dtype="float32",
            nodata=-9999,
            compress="deflate",
            predictor=3,
            interleave="band",
            tiled=True,
            blockxsize=128,
            blockysize=128,
        ) as dst,
    ):
        dst.update_tags(
            source="CHELSA Daily v2.1", period="1990-2019", minimum_years="20", window=path.stem
        )
        for j, (row, x) in enumerate(zip(items, values), 1):
            z = np.full(mask.shape, -9999, "f4")
            z[mask] = np.where(np.isfinite(x), x, -9999)
            dst.write(z, j)
            dst.set_band_description(j, row["name"])
            dst.update_tags(j, unit=row["unit"], definition=row["definition"])
    temp.replace(path)


def export(c):
    wait_for_ram(2048)
    folder = CACHE / c
    mask, tr = grid(c)
    n = int(mask.sum())
    data = np.lib.format.open_memmap(
        folder / "summary.npy", mode="w+", dtype="f4", shape=(len(FIELDS), 6, n)
    )
    flags = np.empty((3, n))
    for i in range(0, n, 512):
        with np.load(folder / f"chunk-{i:06}.npz") as f:
            data[:, :, i : i + 512] = f["data"].transpose(1, 2, 0)
            flags[:, i : i + 512] = f["flags"].T
    data.flush()
    del data
    data = np.load(folder / "summary.npy", mmap_mode="r")
    records = []
    path = folder / "atlas"
    path.mkdir(exist_ok=True)
    for w in WINDOWS:
        items = [q for q in layers() if q["window"] == w]

        def values():
            for row in items:
                z = data[row["index"]]
                v = cv(z[1], z[0]) if row["stat"] == "cv" else z[STATS.index(row["stat"])]
                good = v[np.isfinite(v)]
                points = np.percentile(good, [5, 50, 95]) if len(good) else [np.nan] * 3
                records.append(
                    dict(
                        name=row["name"],
                        land=n,
                        valid=len(good),
                        p05=points[0],
                        median=points[1],
                        p95=points[2],
                    )
                )
                yield v

        write(path / f"{w}.tif", mask, tr, items, values())
        print(c, w, flush=True)
    qa = ["days_missing_any_input", "days_min_above_max", "days_mean_outside_extrema"]
    write(
        path / "quality.tif",
        mask,
        tr,
        [dict(name=k, unit="days", definition=k.replace("_", " ")) for k in qa],
        flags,
    )
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(records).to_csv(OUT / f"{c}-distribution.csv", index=False, float_format="%.6f")
    pd.DataFrame(dict(flag=qa, pixels=(flags > 0).sum(1), maximum=flags.max(1))).to_csv(
        OUT / f"{c}-quality.csv", index=False
    )


if __name__ == "__main__":
    import sys

    for c in sys.argv[1:]:
        export(c)
    pd.DataFrame(layers()).drop(columns="index").to_csv(OUT / "catalogue.csv", index=False)
