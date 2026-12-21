"""Out-of-period comparison of fixed local climatology with daily downscaling."""

from pathlib import Path
import numpy as np
import pandas as pd
from .product_archive import SITES, DATES
from .product_scores import load, stats
from .swiss_scores import measures, read, CORE
from .scale import stack
from .download import ROOT, VARIABLES
from .memory import wait_for_ram

OUT = Path("results/session-9")
CACHE = ROOT / "s9"
YEARS = np.arange(2000, 2020)
NAMES = ["Station", "CHELSA", "ERA5", "Fixed"]


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.7f")


def correct(a, dates, prec=False, end=2000):
    out = np.full_like(a[:, :, 2], np.nan)
    for m in range(1, 13):
        ix = dates.month == m
        c, e = a[ix & (dates.year < end), :, 1:3].mean(0, dtype=float).T
        out[ix] = a[ix, :, 2] * (c / e) if prec else a[ix, :, 2] + (c - e)
    return out


def prepare():
    CACHE.mkdir(exist_ok=True, parents=True)
    for v in VARIABLES:
        wait_for_ram(2048)
        a = load(v, True)[:, :, :3]
        np.save(CACHE / f"base-{v}.npy", np.dstack([a, correct(a, DATES, v == "pr")]))


def panel():
    x = [np.load(CACHE / f"base-{v}.npy", mmap_mode="r") for v in VARIABLES]
    chunks = []
    for i in range(0, len(SITES), 14):
        wait_for_ram(2048)
        a = measures([z[:, i : i + 14] for z in x], sources=4)
        chunks.append(
            {
                k: v[10:]
                for k, v in a.items()
                if k
                in CORE
                + [
                    "mam_daily_change",
                    "mam_wet_pct",
                    "mam_frost_run",
                    "mam_warm_run",
                    "mam_dry_run",
                    "mam_wet_run",
                    "mam_heatwave",
                    "frost_cue_station",
                ]
            }
        )
    return {k: np.concatenate([a[k] for a in chunks], axis=1) for k in chunks[0]}


def native(v, key):
    from .metrics import annual

    nl = pd.read_csv(ROOT / "session4/sites.csv")
    idx = [list(nl.station).index(int(i)) for i in SITES.station[86:]]
    swiss = read(v, "native")
    ch = np.stack([annual(swiss[DATES.year == y], v)[key] for y in YEARS])
    return np.column_stack([ch, stack("native", v, "annual_" + key)[10:, idx]])


def interval(a, groups):
    # All products share each station's valid years. Sample paired whole blocks.
    rng = np.random.default_rng(905)
    n = len(a)
    starts = rng.integers(n, size=(1000, (n + 2) // 3))
    ix = ((starts[:, :, None] + np.arange(3)) % n).reshape(1000, -1)[:, :n]
    counts = np.stack([(ix == j).sum(1) for j in range(n)], 1)
    _, g = np.unique(groups, return_inverse=True)
    b = g.max() + 1
    w = rng.multinomial(b, np.full(b, 1 / b), size=1000)[:, g]
    valid = np.isfinite(a).all(2)
    a = np.where(valid[:, :, None], a, 0.0).astype(float)
    cnt = counts @ valid
    w = w * (cnt > 1)

    def avg(x):
        return (counts @ x.reshape(n, -1)).reshape(1000, len(g), 3) / np.maximum(cnt, 1)[:, :, None]

    mean = avg(a)
    sd = np.sqrt(
        np.maximum(0, avg(a * a) - mean**2) * cnt[:, :, None] / np.maximum(cnt - 1, 1)[:, :, None]
    )

    def ci(d):
        return np.nanquantile(
            (w * d).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan), [0.025, 0.975]
        )

    e = avg(abs(a - a[:, :, :1]))
    return *ci(e[:, :, 2] - e[:, :, 1]), *ci(
        abs(sd[:, :, 2] - sd[:, :, 0]) - abs(sd[:, :, 1] - sd[:, :, 0])
    )


def score(fields):
    rows = []
    summary = []
    for metric, a in fields.items():
        names = NAMES.copy()
        if metric in ("annual_temp", "annual_rain"):
            v = "tas" if metric == "annual_temp" else "pr"
            a = np.dstack([a, native(v, metric[7:])])
            names.append("Nearest")
        for band, g in SITES.groupby("band"):
            x = a[:, g.index].astype(float)
            ok = np.isfinite(x).all(2)
            keep = ok.sum(0) >= 15
            if not keep.any():
                continue
            x[~ok] = np.nan
            r = []
            for j, i in enumerate(g.index):
                if not keep[j]:
                    continue
                q = stats(x[ok[:, j], j], YEARS[ok[:, j]])
                if metric == "annual_rain":
                    q["cv_obs"] = 100 * q["sd_obs"] / q["observed"]
                    q["cv"] = 100 * q["sd"] / q["mean"]
                    q["cv_error"] = abs(q["cv"] - q["cv_obs"])
                for k, p in enumerate(names[1:]):
                    r.append(
                        dict(
                            metric=metric,
                            band=band,
                            station=SITES.at[i, "station"],
                            product=p,
                            years=ok[:, j].sum(),
                            **{
                                key: np.broadcast_to(z, (len(names) - 1,))[k]
                                for key, z in q.items()
                            },
                        )
                    )
            rows.extend(r)
            tab = pd.DataFrame(r).groupby("product").mean(numeric_only=True)
            for k, p in enumerate(names[1:], 1):
                lo, hi, sl, sh = interval(x[:, keep][:, :, [0, 1, k]], g.block.values[keep])
                summary.append(
                    dict(
                        metric=metric,
                        band=band,
                        product=p,
                        sites=keep.sum(),
                        blocks=g.block[keep].nunique(),
                        gain=tab.loc[p, "mae"] - tab.loc["CHELSA", "mae"],
                        low=lo,
                        high=hi,
                        sd_gain=tab.loc[p, "sd_error"] - tab.loc["CHELSA", "sd_error"],
                        sd_low=sl,
                        sd_high=sh,
                        **tab.loc[p].to_dict(),
                    )
                )
    save("sites", rows)
    save("scores", summary)


if __name__ == "__main__":
    prepare()
    data = panel()
    np.savez(CACHE / "metrics.npz", **data)
    score(data)
