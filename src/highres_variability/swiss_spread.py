"""Resample paired errors in the magnitude of interannual variability."""

import numpy as np
import pandas as pd

from .contrast_scores import year_weights
from .swiss_scores import CACHE, CORE, OUT


def spread(x, groups):
    complete = np.isfinite(x).all(-1)
    keep = complete.sum(0) >= 20
    if not keep.any():
        return
    x = x[:, keep].astype(float)
    ok = complete[:, keep]
    x = np.where(ok[:, :, None], x, 0.0)
    # Center before second moments to protect small variance around large means.
    x = np.where(ok[:, :, None], x - x.sum(0) / ok.sum(0)[:, None], 0)
    weights = np.vstack([np.ones(len(x)), year_weights(n=1000, years=len(x))])
    count = weights @ ok
    shape = (len(weights), len(groups[keep]), 3)
    total = (weights @ x.reshape(len(x), -1)).reshape(shape)
    squares = (weights @ (x * x).reshape(len(x), -1)).reshape(shape)
    count = count[:, :, None]
    variance = (squares - total**2 / np.maximum(count, 1)) / np.maximum(count - 1, 1)
    sd = np.sqrt(np.maximum(0, variance))
    err = abs(sd[:, :, 1:] - sd[:, :, :1])
    gain = err[:, :, 1] - err[:, :, 0]
    _, ix = np.unique(groups[keep], return_inverse=True)
    b = ix.max() + 1
    w = np.random.default_rng(42).multinomial(b, np.ones(b) / b, 1000)[:, ix]
    w = w * (count[1:, :, 0] >= 2)
    draws = (gain[1:] * w).sum(1) / w.sum(1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return {
        "sites": keep.sum(),
        "blocks": b,
        "observed": sd[0, :, 0].mean(),
        "chelsa": sd[0, :, 1].mean(),
        "era": sd[0, :, 2].mean(),
        "chelsa_error": err[0, :, 0].mean(),
        "era_error": err[0, :, 1].mean(),
        "gain": gain[0].mean(),
        "low": low,
        "high": high,
    }


def build():
    s = pd.read_csv(OUT / "sites.csv")
    rows = []
    with np.load(CACHE / "metrics.npz") as data:
        for metric in CORE:
            for band, g in s.groupby("band"):
                rec = spread(data[metric][:, g.index, :3], g.block.values)
                if rec:
                    rows.append(dict(metric=metric, band=band, **rec))
    pd.DataFrame(rows).to_csv(OUT / "spread.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    build()
