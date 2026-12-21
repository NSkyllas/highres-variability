"""Sensitivity to training period, spatial support, relief and archive flags."""

import numpy as np
import pandas as pd
from .nine import CACHE, SITES, DATES, correct, save, read, YEARS, ROOT
from .nine_archive import DATES as WINDOWS


def sensitivity():
    rows = []
    for v in ["tas", "pr"]:
        data = np.load(CACHE / f"base-{v}.npy", mmap_mode="r")
        for width in [0, 5, 10, 25]:
            if width:
                a = np.stack(
                    [data[:, :86, 0]]
                    + [read(v, k)[:, :, [0, 5, 10, 25].index(width)] for k in ["chelsa", "era"]],
                    2,
                )
            else:
                a = data[:, :, :3]
            for label in ["main", "last5", "audit"] if not width else ["main"]:
                train = DATES.year >= (1995 if label == "last5" else 1990)
                x = np.dstack([a[train], correct(a[train], DATES[train], v == "pr")])
                years = YEARS[YEARS != 2007] if label == "audit" else YEARS
                z = np.stack(
                    [
                        (np.mean if v == "tas" else np.sum)(
                            x[DATES[train].year == y], axis=0, dtype=float
                        )
                        for y in years
                    ]
                )
                for i, s in SITES.iloc[: z.shape[1]].iterrows():
                    b = z[:, i]
                    b = b[np.isfinite(b).all(1)]
                    if len(b) < 15:
                        continue
                    mae = abs(b - b[:, :1]).mean(0)
                    sd = abs(b.std(0, ddof=1) - b[:, 0].std(ddof=1))
                    rows.append(
                        dict(
                            station=s.station,
                            band=s.band,
                            variable=v,
                            width=width,
                            case=label,
                            years=len(b),
                            mismatch=abs(s.coarse_minus_station),
                            roughness=s.sd5,
                            mae_gain=mae[3] - mae[1],
                            sd_gain=sd[3] - sd[1],
                            era_gain=mae[2] - mae[1],
                        )
                    )
    df = pd.DataFrame(rows)
    save("sensitivity-sites", df)
    save(
        "sensitivity",
        df.groupby(["variable", "band", "case", "width"])
        .agg(
            sites=("station", "size"),
            mae_gain=("mae_gain", "mean"),
            sd_gain=("sd_gain", "mean"),
            era_gain=("era_gain", "mean"),
        )
        .reset_index(),
    )
    a = df.query('width==0 and case=="main" and band!="NL"').copy()
    a["elevation_mismatch"] = np.where(a.mismatch >= 300, "300+", "under300")
    a["terrain"] = np.where(a.roughness >= 200, "200+", "under200")
    save(
        "elevation",
        a.groupby(["variable", "elevation_mismatch", "terrain"])
        .agg(
            sites=("station", "size"),
            mae_gain=("mae_gain", "mean"),
            sd_gain=("sd_gain", "mean"),
            era_gain=("era_gain", "mean"),
        )
        .reset_index(),
    )


def daily():
    rows = []
    for v, key in [("tas", "cerra"), ("tasmin", "tn"), ("tasmax", "tx"), ("pr", "pr")]:
        main = np.load(CACHE / f"base-{v}.npy", mmap_mode="r")
        for year, m in WINDOWS:
            if year == 1990 and m == 1:
                path = ROOT / "ext8" / ("cerra.npy" if v == "tas" else f"emo-{key}.npy")
            else:
                path = CACHE / (
                    f"cerra-{year}-{m}.npy" if v == "tas" else f"emo-{year}-{m}-{key}.npy"
                )
            x = np.dstack([main[(DATES.year == year) & (DATES.month == m), :, :3], np.load(path)])
            for i, s in SITES.iterrows():
                a = x[:, i]
                a = a[np.isfinite(a).all(1)]
                if len(a) < 25:
                    continue
                for j, p in enumerate(["CHELSA", "ERA5", "CERRA" if v == "tas" else "EMO-1"], 1):
                    err = a[:, j] - a[:, 0]
                    rows.append(
                        dict(
                            year=year,
                            month=m,
                            variable=v,
                            band=s.band,
                            station=s.station,
                            product=p,
                            days=len(a),
                            bias=err.mean(),
                            mae=abs(err).mean(),
                            sd_error=abs(a[:, j].std(ddof=1) - a[:, 0].std(ddof=1)),
                        )
                    )
    df = pd.DataFrame(rows)
    save("window-sites", df)
    a = df.groupby(["variable", "band", "station", "month", "product"]).filter(
        lambda g: len(g) == 3
    )
    save(
        "windows",
        a.groupby(["variable", "band", "month", "product"])
        .agg(
            sites=("station", "nunique"),
            days=("days", "sum"),
            mae=("mae", "mean"),
            bias=("bias", "mean"),
            sd_error=("sd_error", "mean"),
        )
        .reset_index(),
    )


if __name__ == "__main__":
    sensitivity()
    daily()
