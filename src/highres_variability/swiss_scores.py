"""Matched station validation across elevation bands and countries."""

import numpy as np
import pandas as pd

from .exposure import reduce_daily
from .memory import wait_for_ram
from .metrics import variability
from .scale import interval
from .sequences import PERIODS, anomalies, opportunity, season, timing
from .swiss_archive import CACHE, DATES, ROOT, VARIABLES
from .swiss_terrain import OUT

YEARS = np.arange(1990, 2020)
CORE = [
    "annual_temp",
    "annual_frost",
    "annual_summer",
    "annual_rain",
    "annual_rx1",
    "annual_rx5",
    "annual_hot",
    "annual_cold",
    "annual_dry",
    "annual_gdd5",
    "annual_last",
    "annual_ffp",
    "gdd250",
    "mam_anomaly_sd",
    "mam_lag1",
    "mam_longest",
    "apr_sep_longest",
    "frost14_45",
]


def read(v, key):
    return np.concatenate([np.load(CACHE / f"panel-{y}-{v}.npz")[key] for y in YEARS])


def panel(s, grid=False):
    nl = s.query("band=='NL'")
    with np.load(ROOT / "session5/panel.npz") as f:
        idx = [list(f["station"]).index(int(i)) for i in nl.station]
        raw = np.load(CACHE / "obs.npz")["raw"]
        bad = raw[:, :, 1] > raw[:, :, 2]
        raw[:, :, 1:3][bad] = np.nan
        for j, v in enumerate(VARIABLES):
            wait_for_ram(2048)
            c, e = read(v, "chelsa"), read(v, "era")
            a = [raw[:, :, j], c[:, :, 0], e[:, :, 0], read(v, "native")]
            if grid:
                a.append(np.concatenate([np.load(CACHE / f"{v}-{y}.npy") for y in YEARS]))
            x = np.stack(a, -1).astype("f4")
            if len(nl):
                n = np.pad(f[v][:, idx], ((0, 0), (0, 0), (0, len(a) - 3)), constant_values=np.nan)
                x = np.concatenate([x, n], 1)
            np.save(CACHE / f"combined-{v}.npy", x)


def measures(x, sources=3):
    t, lo, _hi, p = x
    # Match the anomaly climatology over the three primary series.
    a = anomalies(t[:, :, :sources], DATES, 31)
    prev = {}
    rows = []
    for year in YEARS:
        ix = DATES.year == year
        d = DATES[ix]
        out = {}
        for v, z in zip(VARIABLES, x):
            current = z[ix].reshape(len(d), -1)
            fields = reduce_daily(current, v, d, prev.get(v))
            prev[v] = current[-31:]
            out.update({k: q.reshape(t.shape[1:]) for k, q in fields.items()})
        out.update(timing(t[ix], d))
        for name, months in PERIODS.items():
            mask = ix & DATES.month.isin(months)
            if name == "djf":
                if year == 1990:
                    continue
                mask = ((DATES.year == year - 1) & (DATES.month == 12)) | (ix & (DATES.month <= 2))
            fields = season(a[mask], *[z[mask, :, :sources] for z in x])
            if name in ("mam", "apr_sep"):
                fields.update(opportunity(lo[mask], t[mask], p[mask]))
            out.update({name + "_" + k: q for k, q in fields.items()})
        march = d.get_loc(pd.Timestamp(year, 3, 1))
        for n in (7, 14, 21):
            for start in (35, 45, 55):
                cold = lo[ix][march + start : march + start + n].min(0)
                out[f"frost{n}_{start}"] = np.where(np.isfinite(cold), cold < 0, np.nan)
        for rule in ("station", "own"):
            start = out["gdd250"]
            if rule == "station":
                start = np.broadcast_to(start[:, :1], start.shape)
            ok = (start >= 0) & (start < 92)
            idx = np.where(ok, start, 0).astype(int)
            windows = np.lib.stride_tricks.sliding_window_view(
                lo[ix][march : march + 105], 14, axis=0
            ).min(-1)
            cold = np.take_along_axis(windows, idx[None], axis=0)[0]
            out["frost_cue_" + rule] = np.where(ok & np.isfinite(cold), cold < 0, np.nan)
        rows.append(out)
    return {
        k: np.stack([r.get(k, np.full_like(rows[-1][k], np.nan)) for r in rows]) for k in rows[-1]
    }


def station_stats(a, years):
    o = a[:, 0]
    m = a[:, 1:]
    diff = m - o[:, None]
    avg = a.mean(0)
    sd, _, res = variability(a, years)
    centered = a - avg
    norm = np.linalg.norm(centered, axis=0)
    den = norm[0] * norm[1:]
    cor = np.divide(
        centered[:, 0] @ centered[:, 1:], den, out=np.full_like(den, np.nan), where=den > 0
    )
    return {
        "observed": avg[0],
        "sd_obs": sd[0],
        "resid_obs": res[0],
        "bias": diff.mean(0),
        "mae": abs(diff).mean(0),
        "sd_error": sd[1:] - sd[0],
        "resid_error": res[1:] - res[0],
        "r": cor,
    }


def score(s, fields):
    records = []
    detail = []
    events = []
    for band, g in s.groupby("band"):
        for metric, arr in fields.items():
            a = arr[:, g.index, :3].astype(float)
            tests = {"all": np.ones_like(a[:, :, 0], bool)}
            if metric in CORE:
                tests.update(
                    no2007=(YEARS != 2007)[:, None],
                    clean=(~np.isin(YEARS, [1991, 2002, 2007]))[:, None],
                    full=(g.years.values == 30)[None, :],
                )
            for test, mask in tests.items():
                ok = np.isfinite(a).all(-1) & mask
                if test != "all" and metric.startswith("djf"):
                    continue
                keep = ok.sum(0) >= 20
                if not keep.any():
                    continue
                gain = abs(a[:, :, 2] - a[:, :, 0]) - abs(a[:, :, 1] - a[:, :, 0])
                gain[~ok] = np.nan
                ci = interval(gain, g.block.values) if metric in CORE else [np.nan] * 5
                values = []
                for i in np.flatnonzero(keep):
                    x = a[ok[:, i], i]
                    st = station_stats(x, YEARS[ok[:, i]])
                    if metric == "annual_rain":
                        cv = 100 * x.std(0, ddof=1) / x.mean(0)
                        st.update(cv_obs=cv[0], cv_error=cv[1:] - cv[0])
                    values.append(st)
                    if metric in CORE and test == "all":
                        detail.append(
                            dict(
                                station=g.station.iloc[i],
                                band=band,
                                metric=metric,
                                years=len(x),
                                gain=st["mae"][1] - st["mae"][0],
                                **{
                                    k + "_" + str(j): v
                                    for k, row in st.items()
                                    for j, v in enumerate(np.atleast_1d(row))
                                },
                            )
                        )
                for j, name in enumerate(("CHELSA", "ERA5")):
                    rec = {
                        "band": band,
                        "metric": metric,
                        "test": test,
                        "source": name,
                        "sites": keep.sum(),
                        "blocks": g.block[keep].nunique(),
                        "pairs": ok[:, keep].sum(),
                        "gain": ci[0],
                        "low": ci[3],
                        "high": ci[4],
                    }
                    for k in values[0]:
                        vals = np.array([np.broadcast_to(z[k], (2,))[j] for z in values])
                        rec[k] = np.nanmean(vals) if np.isfinite(vals).any() else np.nan
                    records.append(rec)
                    if metric.startswith(
                        ("frost_cue_", "frost7_", "frost14_", "frost21_")
                    ) or metric.endswith("fits7"):
                        o, c = a[ok & keep][:, [0, j + 1]].T
                        events.append(
                            dict(
                                **rec,
                                positive=o.sum(),
                                miss=((o == 1) & (c == 0)).sum(),
                                false_alarm=((o == 0) & (c == 1)).sum(),
                                predicted_negative=(c == 0).sum(),
                            )
                        )
    for name, data in [("scores", records), ("stations", detail), ("events", events)]:
        pd.DataFrame(data).to_csv(OUT / f"{name}.csv", index=False, float_format="%.6f")


def build(grid=True):
    s = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    panel(s, grid)
    x = [np.load(CACHE / f"combined-{v}.npy", mmap_mode="r") for v in VARIABLES]
    fields = measures(x)
    np.savez(CACHE / "metrics.npz", **fields)
    score(s, fields)


if __name__ == "__main__":
    build()
