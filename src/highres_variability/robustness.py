"""Sensitivity to the years sampled and to matching sites by their mean climate."""
from pathlib import Path

import numpy as np
import pandas as pd

from .download import ROOT
from .maps import CORE, summarize
from .metrics import cv

YEARS = list(range(1990, 2020))


def block_weights(n, length, replicates, seed=20261220):
    """Circular year blocks with shared indices for all cells and metrics."""
    rng = np.random.default_rng(seed)
    starts = rng.integers(n, size=(replicates, (n+length-1)//length))
    indices = ((starts[:, :, None]+np.arange(length)) % n).reshape(replicates, -1)[:, :n]
    return np.array([np.bincount(row, minlength=n) for row in indices], dtype=float)


def moments(x, weights):
    n = weights.sum(axis=1, keepdims=True)
    mean = weights @ x / n
    variance = (weights @ (x*x) - n*mean**2)/(n-1)
    return mean, np.sqrt(np.maximum(0, variance))


def uncertainty(folder, n=2000):
    metrics = ["temp", "rain", "frost", "dry", "hot"]
    annual = {k: [] for k in metrics}
    # One spatially systematic subsample, with all annual metrics paired.
    for year in YEARS:
        with np.load(ROOT/f"annual/{year}.npz") as f:
            for k in metrics:
                annual[k].append(f[k][::100])
    rows = []
    for length in (1, 3, 5):
        w = block_weights(len(YEARS), length, n)
        for k, values in annual.items():
            mean, sd = moments(np.stack(values).astype(float), w)
            measures = {k: mean, k+"_sd": sd}
            if k == "rain":
                measures["rain_cv"] = cv(sd, mean)
            for name, draws in measures.items():
                if name not in CORE:
                    continue
                low, high = np.quantile(draws, [.025, .975], axis=0)
                width = high-low
                rows.append(dict(metric=name, unit=CORE[name][1], block=length,
                                 replicates=n, cells=len(width), median_width=np.median(width),
                                 p05_width=np.quantile(width, .05), p95_width=np.quantile(width, .95)))
    pd.DataFrame(rows).to_csv(folder/"year_sensitivity.csv", index=False, float_format="%.5f")


def matched(folder):
    layers = summarize(YEARS)
    rows = []
    for control, width, metrics in [("temp", .1, ["temp_sd", "frost_sd"]),
                                    ("rain", 10., ["rain_cv", "dry_sd"])]:
        bins = np.floor(layers[control]/width).astype(int)
        for b in np.unique(bins):
            index = bins == b
            if index.sum() < 500:
                continue
            for metric in metrics:
                v = layers[metric][index]
                rows.append(dict(control=control, lower=b*width, upper=(b+1)*width,
                                 cells=index.sum(), metric=metric, p05=np.quantile(v, .05),
                                 median=np.median(v), p95=np.quantile(v, .95)))
    pd.DataFrame(rows).to_csv(folder/"matched_means.csv", index=False, float_format="%.5f")


if __name__ == "__main__":
    folder = Path("results/1990-2019")
    uncertainty(folder)
    matched(folder)
