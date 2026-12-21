"""Common-year validation by map band, with sensitivity to period and product."""

import warnings
import numpy as np
import pandas as pd
from .ten import CACHE, OUT, STATS, VARIABLES, calculate
from .ten_export import layers
from .product_scores import load, NAMES, SITES


def summaries(x, minimum):
    # x is station x product x annual indicator x year.
    ok = np.isfinite(x).all(1, keepdims=True)
    t = np.arange(x.shape[-1], dtype=float)
    a = np.where(ok, x, np.nan).astype(float)
    n = ok.sum(-1)
    with warnings.catch_warnings(), np.errstate(invalid="ignore", divide="ignore"):
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(a, -1)
        sd = np.nanstd(a, -1, ddof=1)
        time = np.where(ok, t, np.nan)
        time -= np.nanmean(time, -1, keepdims=True)
        slope = np.nansum(a * time, -1) / np.nansum(time * time, -1)
        res = np.nanstd(a - slope[..., None] * time, -1, ddof=2)
        q = np.nanpercentile(a, [25, 75], axis=-1)
        values = [
            mean,
            sd,
            res,
            slope * 10,
            q[1] - q[0],
            np.where(mean > 0, 100 * sd / mean, np.nan),
        ]
        return np.where((n >= minimum)[..., None], np.stack(values, -1), np.nan)


def build():
    CACHE.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    a = np.empty((len(SITES), 6, 4, 10957), "f4")
    for j, v in enumerate(VARIABLES):
        a[:, :, j] = load(v, True).transpose(1, 2, 0)
    x = calculate(a.reshape(-1, 4, 10957), False).reshape(len(SITES), 6, -1, 30)
    del a
    np.save(CACHE / "station-years.npy", x)
    z = summaries(x, 20)
    early = summaries(x[..., :15], 10)
    late = summaries(x[..., 15:], 10)
    rows = []
    for item in layers():
        if item["stat"] == "years":
            continue
        j = item["index"]
        k = (STATS[:5] + ["cv"]).index(item["stat"])
        for c, g in SITES.groupby("country"):
            ix = g.index.to_numpy()
            y = z[ix, :, j, k]
            good = np.isfinite(y).all(1)
            y = y[good]
            ix = ix[good]
            record = dict(country=c, name=item["name"], sites=len(y))
            if len(y):
                observed = y[:, 0]
                errors = abs(y[:, 1:] - y[:, :1])
                scale = np.ptp(np.percentile(observed, [25, 75]))
                change = abs(early[ix, 1, j, k] - late[ix, 1, j, k])
                record.update(
                    bias=np.mean(y[:, 1] - observed),
                    station_iqr=scale,
                    product_range=np.median(np.ptp(y[:, 1:], axis=1)),
                    period_shift=np.nanmedian(change) if np.isfinite(change).any() else np.nan,
                    period_sites=np.isfinite(change).sum(),
                    **{p + "_mae": errors[:, i].mean() for i, p in enumerate(NAMES[1:])},
                )
                # Descriptive screening relative to the spatial contrast.
                ratio = errors[:, 0].mean() / scale if scale > 1e-8 else np.nan
                record["error_over_iqr"] = ratio
                record["screen"] = (
                    "limited"
                    if len(y) < 15 or not np.isfinite(ratio)
                    else (
                        "lower error"
                        if ratio <= 0.5
                        else "caution"
                        if ratio <= 1
                        else "higher error"
                    )
                )
            else:
                record["screen"] = "limited"
            rows.append(record)
    pd.DataFrame(rows).to_csv(OUT / "validation.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    build()
