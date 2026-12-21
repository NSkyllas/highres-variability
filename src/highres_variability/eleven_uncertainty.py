"""Resample calendar years in pairs across stations and sources, retaining all daily sequences."""

import numpy as np
import pandas as pd
from .contrast_scores import year_weights
from .eleven import SITES, NAMES, VARS, supported, window, save, KEEP, DATES, CAL
from .eleven_maps import DAYS, TARGET
from .eleven_scores import flag


def excluded(v, c):
    flags = pd.read_csv("results/session-10/flagged-dates.csv")
    dates = set(flags.loc[(flags.country == c) & (flags.inversions > 0), "date"])
    if v in ["tasmin", "tasmax"]:
        dates.update(pd.read_csv("results/session-2/flagged_days.csv").date)
    return DATES[KEEP].isin(pd.to_datetime(sorted(dates))).reshape(30, 365)


def probabilities(x, v, w):
    n = np.isfinite(x[..., 0]).sum(1)
    keep = n >= 0.9 * x.shape[1]
    counts = w @ (n * keep)
    events = (flag(x, v) & np.isfinite(x)).sum(1) * keep[:, :, None]
    p = (w @ events.reshape(len(x), -1)).reshape(len(w), x.shape[2], 6)
    return 100 * p / np.where(counts > 0, counts, np.nan)[:, :, None], keep.sum(0) >= 20


def build():
    weights = np.vstack([np.ones(30), year_weights(seed=110, n=1000, years=30)])
    rows = []
    sens = []
    tails = []
    for v in VARS:
        data = supported(v)
        for c, g in SITES.groupby("country"):
            banned = excluded(v, c)
            for day, centre in zip(DAYS, TARGET):
                idx = window(31)[centre]
                a = data[:, idx][:, :, g.index, :]
                p, ok = probabilities(a, v, weights)
                for k, product in enumerate(NAMES):
                    score = p[:, ok, k].mean(1)
                    diff = score - p[:, ok, 0].mean(1)
                    low, high = np.quantile(score[1:], [0.025, 0.975])
                    l, h = np.quantile(diff[1:], [0.025, 0.975])
                    rows.append(
                        dict(
                            country=c,
                            variable=v,
                            date=day,
                            product=product,
                            sites=ok.sum(),
                            probability=score[0],
                            low=low,
                            high=high,
                            bias=diff[0],
                            bias_low=l,
                            bias_high=h,
                        )
                    )
                # Estimate tails on two long-record illustration sites only.
                name = "BER" if c == "CHE" else "260"
                anchor = np.where(g.station.values == name)[0][0]
                z = a[:, :, anchor]
                z = z.copy()
                z[np.isfinite(z[:, :, 0]).sum(1) < 28] = np.nan
                for k in [0, 1, 2]:
                    series = z[:, :, k]
                    if v == "pr":
                        series = np.where(series >= 1, series, np.nan)
                    draws = np.array([np.repeat(np.arange(30), w.astype(int)) for w in weights])
                    vals = series[draws].reshape(len(draws), -1)
                    for q in [0.05, 0.95]:
                        result = np.nanquantile(vals, q, axis=1)
                        lo, hi = np.quantile(result[1:], [0.025, 0.975])
                        tails.append(
                            dict(
                                station=name,
                                variable=v,
                                date=day,
                                product=NAMES[k],
                                q=q,
                                estimate=result[0],
                                low=lo,
                                high=hi,
                            )
                        )
            if v not in ("tasmin", "tasmax"):
                continue
            for centre in range(365):
                idx = window(31)[centre]
                if not banned[:, idx].any():
                    continue
                a = data[:, idx][:, :, g.index, :]
                b = a.copy()
                b[banned[:, idx]] = np.nan
                p, ok = probabilities(a, v, weights[:1])
                z, keep = probabilities(b, v, weights[:1])
                ix = ok & keep
                for k in [0, 1, 2]:
                    diff = z[0, ix, k] - p[0, ix, k]
                    sens.append(
                        dict(
                            country=c,
                            date=CAL[centre].strftime("%m-%d"),
                            variable=v,
                            product=NAMES[k],
                            removed=banned[:, idx].sum(),
                            sites=ix.sum(),
                            lost=(ok & ~keep).sum(),
                            mean_change=diff.mean(),
                            max_abs=abs(diff).max(),
                        )
                    )
        print(v, flush=True)
    save("probability-intervals", rows)
    save("flag-sensitivity", sens)
    save("tail-intervals", tails)


if __name__ == "__main__":
    build()
