"""Separate normal-period contrasts and short daily diagnostics."""

import numpy as np
import pandas as pd
from .extension_archive import CACHE
from .product_archive import SITES, CACHE as OLD, OUT as PREVIOUS
from .product_scores import load
from .extension_scores import save


def normals():
    frames = []
    with np.load(next(CACHE.glob("Normal*.npz"))) as f:
        eu = {n.split("/")[-1]: z for n, z in zip(f["names"], f["data"])}
    for v, key, file, stat, fn in [
        ("tas", "tg", "tavg", "MAT", np.mean),
        ("pr", "rr", "prec", "MAP", np.sum),
    ]:
        a = pd.read_csv(PREVIOUS / f"normals-{v}.csv", dtype={"station": str})
        assert np.array_equal(a.station, SITES.station)
        wc = fn(np.load(CACHE / f"wc2.1_30s_{file}.npz")["data"], axis=0)
        x = np.concatenate(
            [
                np.load(OLD / f"{key}-{period}.npy")
                for period in ["1965-1979", "1980-1994", "1995-2010"]
            ]
        )
        dates = pd.date_range("1965-01-01", "2010-12-31")
        m = pd.DataFrame(x, index=dates).loc["1971":"2000"].resample("MS")
        z = m.mean() if key == "tg" else m.sum()
        z = z.where(m.count().eq(z.index.days_in_month, axis=0))
        ref = fn(z.values.reshape(30, 12, -1).mean(0), axis=0)
        for p, start, b, c in [
            ("WorldClim 30s", 1970, wc, a.EOBS),
            ("WorldClim 150s", 1970, a.WorldClim, a.EOBS),
            ("ClimateEU", 1971, eu[stat + ".tif"], ref),
        ]:
            row = SITES[["station", "band"]].copy()
            row["metric"] = v
            row["product"] = p
            row["start"] = start
            row["value"] = b
            row["EOBS"] = c
            row["difference"] = b - c
            frames.append(row)
    data = pd.concat(frames)
    save("normal-sites", data)
    save(
        "normals",
        data.groupby(["metric", "band", "product", "start"])
        .difference.agg(sites="count", median="median", median_absolute=lambda x: x.abs().median())
        .reset_index(),
    )


def daily():
    rows = []
    for v, key in [("tas", "cerra"), ("tasmin", "emo-tn"), ("tasmax", "emo-tx"), ("pr", "emo-pr")]:
        obs = load(v, True)[:32, :, :3].astype(float)
        extra = np.load(CACHE / f"{key}.npy")
        for shift in [0, 1] if v == "pr" else [0]:
            a = np.dstack([obs[shift : shift + 31], extra])
            a[~np.isfinite(a).all(2)] = np.nan
            for i, s in SITES.iterrows():
                x = a[:, i]
                x = x[np.isfinite(x[:, 0])]
                if len(x) < 25:
                    continue
                for j, p in enumerate(["CHELSA", "ERA5", "CERRA" if v == "tas" else "EMO-1"], 1):
                    err = x[:, j] - x[:, 0]
                    rows.append(
                        dict(
                            station=s.station,
                            band=s.band,
                            metric=v,
                            shift=shift,
                            product=p,
                            days=len(x),
                            bias=err.mean(),
                            mae=abs(err).mean(),
                            sd_error=abs(x[:, j].std(ddof=1) - x[:, 0].std(ddof=1)),
                        )
                    )
    data = pd.DataFrame(rows)
    save("daily-sites", data)
    save(
        "daily",
        data.groupby(["metric", "shift", "band", "product"])
        .agg(
            sites=("station", "size"),
            days=("days", "sum"),
            bias=("bias", "mean"),
            mae=("mae", "mean"),
            sd_error=("sd_error", "mean"),
        )
        .reset_index(),
    )


if __name__ == "__main__":
    daily()
    normals()
