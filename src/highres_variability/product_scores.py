"""Common-year product comparisons with station and spatial block summaries."""

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from .contrast_scores import year_weights
from .memory import wait_for_ram
from .metrics import annual, variability
from .product_archive import CACHE, DATES, FIELDS, OUT, SITES
from .swiss_archive import CACHE as OLD
from .swiss_scores import CORE, YEARS, measures
from .swiss_spread import spread

NAMES = ["Station", "CHELSA", "ERA5", "Land", "AgERA5", "EOBS"]
PRIMARY = CORE + [
    "mam_daily_change",
    "mam_wet_pct",
    "mam_frost_run",
    "mam_warm_run",
    "mam_dry_run",
    "mam_wet_run",
    "mam_heatwave",
    "frost_cue_station",
    "frost_cue_own",
    "mam_fits7",
    "annual_gdd5",
]


def load(v, exact):
    a = np.load(OLD / f"combined-{v}.npy", mmap_mode="r")
    base = a[:, :, :3].copy()
    if exact and v in ("tasmin", "tasmax"):
        base[:, :86, 2] = np.load(CACHE / f"forecast-{v}.npy")
    return np.dstack([base] + [np.load(CACHE / f"{name}-{v}.npy") for name in NAMES[3:]]).astype(
        "f4"
    )


def panel(exact=False, w5=False):
    for v in FIELDS.values():
        a = load(v, exact)
        if w5:
            b = np.concatenate(
                [
                    np.load(CACHE / f"{v}-{y}{m:02}.npy")
                    for y in range(1990, 2017)
                    for m in range(1, 13)
                ]
            )
            x = np.full(a.shape[:2], np.nan, "f4")
            x[: len(b)] = b
            a = np.dstack([a, x])
            a[len(b) :] = np.nan
        np.save(CACHE / f"products-{v}.npy", a)
    del a
    x = [np.load(CACHE / f"products-{v}.npy", mmap_mode="r") for v in FIELDS.values()]
    results = []
    for i in range(0, len(SITES), 24):
        wait_for_ram(2048)
        f = measures([z[:, i : i + 24] for z in x], sources=x[0].shape[-1])
        results.append(f)
    return {k: np.concatenate([f[k] for f in results], 1) for k in results[0]}


def corr(z):
    x = z - z.mean(0)
    den = np.linalg.norm(x[:, 0]) * np.linalg.norm(x[:, 1:], axis=0)
    return np.divide(x[:, 0] @ x[:, 1:], den, out=np.full(len(den), np.nan), where=den > 0)


def stats(x, years):
    o = x[:, :1]
    err = x[:, 1:] - o
    sd, trend, res = variability(x, years)
    return {
        "observed": o.mean(),
        "mean": x[:, 1:].mean(0),
        "bias": err.mean(0),
        "mae": abs(err).mean(0),
        "rmse": np.sqrt((err**2).mean(0)),
        "sd_obs": sd[0],
        "sd": sd[1:],
        "sd_error": abs(sd[1:] - sd[0]),
        "resid_obs": res[0],
        "resid_sd": res[1:],
        "trend_obs": trend[0],
        "trend": trend[1:],
        "r": corr(x),
    }


def overlap(x):
    # Fractional membership at a tied boundary keeps the selected mass fixed.
    k = int(np.ceil(len(x) / 10))
    threshold = np.sort(x, axis=0)[-k]
    above = x > threshold
    tied = x == threshold
    weights = above + tied * ((k - above.sum(0)) / tied.sum(0))
    return np.minimum(weights[:, :1], weights[:, 1:]).sum(0) / k


def intervals(err, blocks):
    keep = np.isfinite(err).sum(0) >= 20
    a = err[:, keep]
    counts = year_weights(n=1000, years=len(err))
    n = counts @ np.isfinite(a)
    m = np.divide(counts @ np.nan_to_num(a), n, out=np.zeros_like(n, dtype=float), where=n > 0)
    _, ix = np.unique(blocks[keep], return_inverse=True)
    b = ix.max() + 1
    w = np.random.default_rng(42).multinomial(b, np.ones(b) / b, 1000)[:, ix] * (n > 0)
    return np.nanquantile((m * w).sum(1) / w.sum(1), [0.025, 0.975])


def evaluate(fields, names, label):
    ny = 27 if "W5E5" in names else 30
    scores = []
    sites = []
    events = []
    for metric, a in fields.items():
        main = metric in PRIMARY
        for band, g in SITES.groupby("band"):
            z = a[:, g.index].astype(float)
            ok = np.isfinite(z).all(-1)
            keep = ok.sum(0) >= 20
            if not keep.any():
                continue
            summary = []
            for j in np.flatnonzero(keep):
                x = z[ok[:, j], j]
                st = stats(x, YEARS[ok[:, j]])
                if metric == "annual_rain":
                    cv = 100 * x.std(0, ddof=1) / x.mean(0)
                    st.update(cv_obs=cv[0], cv=cv[1:])
                if main:
                    st.update(
                        rank=corr(rankdata(x, axis=0)),
                        upper_decile=overlap(x),
                        lower_decile=overlap(-x),
                    )
                    means = x[:, 1:].mean(0)
                    sd = x[:, 1:].std(0, ddof=1)
                    rec = {
                        "station": g.station.iloc[j],
                        "band": band,
                        "metric": metric,
                        "years": len(x),
                        "obs": x[:, 0].mean(),
                        "obs_sd": x[:, 0].std(ddof=1),
                        "mean_range": np.ptp(means),
                        "mean_disagreement": means.std(ddof=1),
                        "sd_range": np.ptp(sd),
                        "sd_disagreement": sd.std(ddof=1),
                        "annual_disagreement": x[:, 1:].std(1, ddof=1).mean(),
                        "annual_range": np.ptp(x[:, 1:], axis=1).mean(),
                        "no_eobs_range": np.ptp(np.delete(means, names.index("EOBS") - 1)),
                        "chelsa_gain": st["mae"][1] - st["mae"][0],
                    }
                    for i, name in enumerate(names[1:]):
                        rec[name + "_mae"] = st["mae"][i]
                        rec[name + "_sd"] = sd[i]
                    sites.append(rec)
                summary.append(st)
            for i, name in enumerate(names[1:]):
                rec = {
                    "band": band,
                    "metric": metric,
                    "product": name,
                    "sites": keep.sum(),
                    "years": ok[:, keep].sum(),
                    "blocks": g.block[keep].nunique(),
                }
                for k in summary[0]:
                    b = np.array([np.broadcast_to(row[k], (len(names) - 1,))[i] for row in summary])
                    rec[k] = np.nanmean(b) if np.isfinite(b).any() else np.nan
                if main:
                    error = np.where(ok, abs(z[:, :, i + 1] - z[:, :, 0]), np.nan)
                    ref = np.where(ok, abs(z[:, :, 1] - z[:, :, 0]), np.nan)
                    rec["low"], rec["high"] = intervals(error[:ny], g.block.values)
                    rec["gain_vs_chelsa"] = np.nanmean((ref - error)[:, keep], 0).mean()
                    rec["gain_low"], rec["gain_high"] = intervals(
                        (ref - error)[:ny], g.block.values
                    )
                    if metric in ("annual_temp", "annual_rain", "annual_rx1", "gdd250"):
                        triple = z[:ny, :, [0, 1, i + 1]].copy()
                        triple[~ok[:ny]] = np.nan
                        ci = spread(triple, g.block.values)
                        rec.update(
                            sd_gain_vs_chelsa=-ci["gain"],
                            sd_gain_low=-ci["high"],
                            sd_gain_high=-ci["low"],
                        )
                scores.append(rec)
                if metric.startswith(
                    ("frost7_", "frost14_", "frost21_", "frost_cue_")
                ) or metric.endswith("fits7"):
                    obs, model = z[ok & keep][:, [0, i + 1]].T
                    events.append(
                        {
                            "band": band,
                            "metric": metric,
                            "product": name,
                            "years": len(obs),
                            "positive": obs.sum(),
                            "miss": ((obs == 1) & (model == 0)).sum(),
                            "false_alarm": ((obs == 0) & (model == 1)).sum(),
                            "negative_predictions": (model == 0).sum(),
                        }
                    )
    for suffix, data in [("scores", scores), ("sites", sites), ("events", events)]:
        if not data:
            continue
        pd.DataFrame(data).to_csv(OUT / f"{label}-{suffix}.csv", index=False, float_format="%.6f")


def rain():
    p = load("pr", False)
    ch = np.concatenate([np.load(CACHE / f"precip-{y}.npy") for y in YEARS])
    z = np.full(p.shape[:2], np.nan, "f4")
    z[:, :86] = ch
    p = np.dstack([p, z])
    rows = [annual(p[DATES.year == y], "pr") for y in YEARS]
    evaluate(
        {"annual_" + k: np.stack([r[k] for r in rows]) for k in rows[0]},
        NAMES + ["CHIRPS"],
        "chirps",
    )


if __name__ == "__main__":
    import sys

    mode = sys.argv[1]
    if mode == "rain":
        rain()
    else:
        w5 = mode in ("w5", "w5-pilot")
        evaluate(panel(mode in ("exact", "w5"), w5), NAMES + (["W5E5"] if w5 else []), mode)
