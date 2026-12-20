"""Station diagnostics and paired sensitivity analyses."""

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .metrics import annual
from .swiss_archive import CACHE, DATES, ROOT, VARIABLES, sites
from .swiss_scores import YEARS, read, station_stats
from .swiss_terrain import OUT


def summarize(x, groups, metric, kind, records):
    for band, g in groups.groupby("band"):
        a = x[:, g.index].astype(float)
        valid = np.isfinite(a).all(-1)
        keep = valid.sum(0) >= 20
        if not keep.any():
            continue
        sd = np.stack([a[valid[:, j], j].std(axis=0, ddof=1) for j in np.flatnonzero(keep)])
        sd_error = abs(sd[:, 1:] - sd[:, :1]).mean(axis=0)
        mae = np.stack(
            [
                station_stats(a[valid[:, j], j], YEARS[valid[:, j]])["mae"]
                for j in np.flatnonzero(keep)
            ]
        )
        records.append(
            {
                "band": band,
                "metric": metric,
                "comparison": kind,
                "sites": keep.sum(),
                "years": valid[:, keep].sum(),
                "sd_error_first": sd_error[0],
                "sd_error_second": sd_error[1],
                "first": mae[:, 0].mean(),
                "second": mae[:, 1].mean(),
                "gain": (mae[:, 1] - mae[:, 0]).mean(),
            }
        )


def byyear(x, v):
    a = [annual(x[DATES.year == y], v) for y in YEARS]
    return {k: np.stack([r[k] for r in a]) for k in a[0]}


def audit():
    s = sites()
    with np.load(CACHE / "obs.npz") as o:
        raw, hom = o["raw"], o["hom"]
    out = s[["station", "years"]].copy()
    out["reversed_extrema"] = (raw[:, :, 1] > raw[:, :, 2]).sum(0)
    out["mean_outside"] = ((raw[:, :, 0] < raw[:, :, 1]) | (raw[:, :, 0] > raw[:, :, 2])).sum(0)
    out["homogeneous_days"] = np.isfinite(hom[:, :, 0] - raw[:, :, 0]).sum(0)
    for j, v in enumerate(VARIABLES[:3]):
        delta = pd.DataFrame(hom[:, :, j] - raw[:, :, j])
        means = delta.groupby(DATES.year).mean()
        out[v + "_adjustment"] = delta.abs().mean()
        out[v + "_max_annual_step"] = means.diff().abs().max()
        out[v + "_step_year"] = means.diff().abs().dropna(axis=1, how="all").idxmax()
    out.to_csv(OUT / "history.csv", index=False, float_format="%.4f")


def checks(grid=True):
    s = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    ch = s.query("country=='CHE'")
    n = s.query("country=='NLD'")
    records = []
    hom = np.load(CACHE / "obs.npz")["hom"]
    native_ids = pd.read_csv(ROOT / "session4/sites.csv", dtype={"station": str}).station.tolist()
    cols = [native_ids.index(i) for i in n.station]
    for j, v in enumerate(VARIABLES):
        x = np.load(CACHE / f"combined-{v}.npy", mmap_mode="r")[:, : len(ch)]
        c, e = read(v, "chelsa"), read(v, "era")
        fields = byyear(x, v)
        for metric, z in fields.items():
            summarize(z[:, :, [0, 1, 3]], ch, metric, "CHELSA vs native", records)
            if grid:
                summarize(z[:, :, [4, 1, 2]], ch, metric, "grid reference", records)
                summarize(z[:, :, [0, 4, 1]], ch, metric, "grid vs CHELSA", records)
            q = np.stack(
                [
                    np.load(ROOT / f"session4/native-{v}-{y}.npz")["annual_" + metric][cols]
                    for y in YEARS
                ]
            )
            base = np.load(CACHE / "metrics.npz")["annual_" + metric][:, n.index, :2]
            summarize(
                np.dstack([base, q]), n.reset_index(drop=True), metric, "CHELSA vs native", records
            )
        for width in range(1, 4):
            a = np.stack([x[:, :, 0], c[:, :, width], e[:, :, width]], -1)
            for k, z in byyear(a, v).items():
                summarize(z, ch, k, f"stencil {[0, 5, 10, 25][width]} km", records)
        if j < 3:
            pair = np.dstack([hom[:, :, j], x[:, :, 1:3]])
            pair[~np.isfinite(x[:, :, 0])] = np.nan
            for k, z in byyear(pair, v).items():
                summarize(z, ch, k, "homogeneous reference", records)
                original = fields[k][:, :, :3].copy()
                original[~np.isfinite(z).all(-1)] = np.nan
                summarize(original, ch, k, "same raw subset", records)
        else:
            p = read("pr06", "era")
            for k, z in byyear(np.dstack([x[:, :, 0], x[:, :, 2], p]), v).items():
                summarize(z, ch, k, "ERA midnight vs 06", records)
            daily = []
            for b, g in ch.groupby("band"):
                for label, a in [
                    ("CHELSA", c[:, :, 0]),
                    ("ERA midnight", e[:, :, 0]),
                    ("ERA 06", p),
                ]:
                    for part, mask in [
                        ("all", np.ones_like(p, bool)),
                        ("cold", np.load(CACHE / "obs.npz")["raw"][:, :, 0] <= 0),
                    ]:
                        err = np.where(mask, abs(a - x[:, :, 0]), np.nan)[:, g.index]
                        daily.append(
                            {
                                "band": b,
                                "source": label,
                                "subset": part,
                                "days": np.isfinite(err).sum(),
                                "mae": np.nanmean(np.nanmean(err, 0)),
                            }
                        )
            pd.DataFrame(daily).to_csv(OUT / "rain_clock.csv", index=False, float_format="%.5f")
    pd.DataFrame(records).to_csv(OUT / "sensitivity.csv", index=False, float_format="%.5f")
    st = pd.read_csv(OUT / "stations.csv", dtype={"station": str}).merge(ch, on=["station", "band"])
    rows = []
    for metric, g in st.groupby("metric"):
        for k in ["height", "slope", "aspect", "pixel_minus_station", "coarse_minus_station"] + [
            f"{v}{r}" for v in ["sd", "range", "tpi"] for r in (1, 5, 10, 25)
        ]:
            z = g[k]
            if k == "aspect":
                z = np.cos(np.deg2rad(z))
            if k.endswith("station"):
                z = z.abs()
            if g.gain.nunique() < 2:
                continue
            co = spearmanr(z, g.gain, nan_policy="omit").statistic
            rows.append(
                {
                    "metric": metric,
                    "predictor": k if k != "aspect" else "northness",
                    "sites": z.count(),
                    "rho": co,
                }
            )
    pd.DataFrame(rows).to_csv(OUT / "terrain.csv", index=False, float_format="%.5f")
    st.groupby(["metric", "fold"]).gain.agg(["size", "mean"]).to_csv(
        OUT / "folds.csv", float_format="%.5f"
    )


if __name__ == "__main__":
    audit()
    checks()
