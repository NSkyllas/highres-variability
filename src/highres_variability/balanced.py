"""Hold sites and years fixed across all seven spatial supports."""

import numpy as np
import pandas as pd
from .scale import operators, stack, blocks, xy, aggregate, interval
from .exposure import DATA, OUT, VARIABLES


def run():
    sites = pd.read_csv(DATA / "sites.csv")
    ops = list(operators(sites))
    groups = blocks(xy(sites.lon, sites.lat), 50)
    rows = []
    for v in VARIABLES:
        with np.load(DATA / f"station-{v}-2019.npz") as f:
            keys = [k for k in f.files if k.startswith("annual_")]
        for key in keys:
            o, c, e = [stack(name, v, key) for name in ("station", "chelsa", "era")]
            valid = np.isfinite(c + e)
            gains = np.array(
                [
                    abs(aggregate(w, np.where(valid, e, np.nan)) - o)
                    - abs(aggregate(w, np.where(valid, c, np.nan)) - o)
                    for k, w in ops
                ]
            )
            good = np.isfinite(gains).all(0)
            for (k, _), gain in zip(ops, gains, strict=True):
                av, lo, hi, jlo, jhi = interval(np.where(good, gain, np.nan), groups)
                rows.append(
                    dict(
                        metric=key[7:],
                        km=k,
                        sites=(good.sum(0) >= 20).sum(),
                        av=av,
                        time_low=lo,
                        time_high=hi,
                        joint_low=jlo,
                        joint_high=jhi,
                    )
                )
    pd.DataFrame(rows).to_csv(OUT / "balanced.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    run()
