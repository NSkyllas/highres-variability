"""Empirical calendar-day weather curves on matched daily support."""

from pathlib import Path
import numpy as np
import pandas as pd
from .download import ROOT
from .memory import wait_for_ram
from .product_scores import load, DATES, SITES, NAMES as NAMES

CACHE = ROOT / "s11"
OUT = Path("results/session-11")
CAL = pd.date_range("2001-01-01", "2001-12-31")
KEEP = ~((DATES.month == 2) & (DATES.day == 29))
WIDTHS = (15, 31, 61)
VARS = ("tas", "tasmin", "tasmax", "pr")
Q = [5, 10, 25, 50, 75, 90, 95]
COMMON = ["days", "years", "mean", "sd", "iqr", *[f"q{i:02}" for i in Q], "ties50"]
TEMP = ["below0", "above5", "above10", "above15", "above25", "atleast30"]
RAIN = [
    "wet",
    "wet01",
    "wet2",
    "heavy10",
    "heavy20",
    "heavy30",
    "trace",
    "wet_days",
    "wet_years",
    "wet_mean",
    *[f"wet_q{i:02}" for i in Q],
]
KEYS = {v: COMMON + (RAIN if v == "pr" else TEMP) for v in VARS}


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.7f")


def supported(v):
    x = load(v, True)[KEEP].reshape(30, 365, len(SITES), 6)
    x[~np.isfinite(x).all(-1)] = np.nan
    return x


def window(w):
    return (np.arange(365)[:, None] + np.arange(-(w // 2), w // 2 + 1)) % 365


def percentiles(x, n, qs=Q):
    z = np.sort(x, axis=-1)
    result = []
    for q in qs:
        t = (np.maximum(n, 1) - 1) * (q / 100)
        i = np.floor(t).astype(int)
        j = np.ceil(t).astype(int)
        lo = np.take_along_axis(z, i[..., None], -1)[..., 0]
        hi = np.take_along_axis(z, j[..., None], -1)[..., 0]
        result.append(lo + (hi - lo) * (t - i))
    return np.stack(result, -1)


def distribution(x, v, train=False):
    # (..., years, days), shared support across sources before conditioning on wet days.
    valid = np.isfinite(x)
    n = valid.sum((-2, -1))
    years = valid.any(-1).sum(-1)
    a = x.reshape(*n.shape, -1)
    den = np.where(n > 0, n, np.nan)
    mean = np.nansum(a, -1, dtype=float) / den
    quant = percentiles(a, n, [5, 95] if train else Q)

    def prob(flag):
        return 100 * flag.sum(-1) / den

    if train:
        return np.stack(
            [
                mean,
                quant[..., 0],
                quant[..., 1],
                prob(
                    a >= 1
                    if v == "pr"
                    else a < 0
                    if v == "tasmin"
                    else a > 25
                    if v == "tasmax"
                    else a > 10
                ),
            ],
            -1,
        )
    ss = np.nansum(a * a, -1, dtype=float) - n * mean * mean
    sd = np.sqrt(np.maximum(0, ss) / np.where(n > 1, n - 1, np.nan))
    out = [
        n,
        years,
        mean,
        sd,
        quant[..., 4] - quant[..., 2],
        *np.moveaxis(quant, -1, 0),
        (a == quant[..., 3, None]).sum(-1),
    ]
    if v == "pr":
        wet = a >= 1
        nw = wet.sum(-1)
        w = np.where(wet, a, np.nan)
        out.extend(
            [
                prob(wet),
                prob(a >= 0.1),
                prob(a >= 2),
                prob(a > 10),
                prob(a > 20),
                prob(a > 30),
                prob((a > 0) & (a < 1)),
                nw,
                (x >= 1).any(-1).sum(-1),
                np.nansum(w, -1, dtype=float) / np.where(nw > 0, nw, np.nan),
                *np.moveaxis(percentiles(w, nw), -1, 0),
            ]
        )
    else:
        out.extend(prob(f) for f in [a < 0, a > 5, a > 10, a > 15, a > 25, a >= 30])
    return np.stack(out, -1)


def curve(x, v, w, train=False):
    # site x calendar day x product -> product x day x year x offset
    result = []
    for ix in np.array_split(window(w), 8):
        z = x.transpose(2, 0, 1)[:, :, ix].transpose(0, 2, 1, 3).copy()
        z[np.isfinite(z).sum(-1) < 0.9 * w] = np.nan
        result.append(distribution(z, v, train).astype("f4"))
    return np.concatenate(result, axis=1)


def build(v):
    CACHE.mkdir(exist_ok=True, parents=True)
    data = supported(v)
    for i in SITES.index:
        path = CACHE / f"{v}-{i}.npz"
        if path.exists():
            continue
        wait_for_ram(2048)
        x = data[:, :, i]
        full = []
        training = []
        for w in WIDTHS:
            full.append(curve(x, v, w))
            t = curve(x[:20], v, w, True)
            support = np.isfinite(x[:20, :, 0][:, window(w)]).sum(-1) >= 0.9 * w
            t[:, support.sum(0) < 12] = np.nan
            training.append(t)
        with path.with_suffix(".tmp").open("wb") as f:
            np.savez(f, full=full, training=training)
        path.with_suffix(".tmp").replace(path)
        if i % 10 == 0:
            print(v, i, flush=True)


if __name__ == "__main__":
    import sys

    build(sys.argv[1])
