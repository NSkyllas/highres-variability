"""Iteration 2, layer 2: the 19 bioclimatic variables at stations (docs/bioclim-protocol.md).

Definitions follow the CHELSA bioclim code, with monthly mean temperature as the average of
monthly minimum and maximum. Averages use the 1990-2019 monthly means; yearly values use each
calendar year. Writes results/iteration-2/bioclim-*.csv.

Run from the repository root: python -m src.highres_variability.bioclim
"""
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import core
from .seventeen_archive import CACHE as S17
from .sixteen import ALL, complete_years, draws, raw, stations
from .ten import DATES

OUT = core.OUT
SOURCES = ["Station", "CHELSA", "ERA5", "TerraClimate", "WorldClim"]
NAMES = [f"bio{i}" for i in range(1, 20)]
SELECTED = {"bio8": "wettest", "bio9": "driest", "bio18": "warmest", "bio19": "coldest"}
GROUPS = {"level": ["bio1", "bio5", "bio6", "bio10", "bio11"], "range": ["bio2", "bio3", "bio4", "bio7"],
          "amount": ["bio12", "bio13", "bio14", "bio16", "bio17"], "seasonality": ["bio15"], "selected": list(SELECTED)}
LABEL_RANK = {"small": 0, "moderate": 1, "large": 2}


def quarters(a, kind):
    """Centred three-month windows wrapping within the 12 months: mean or sum over the last axis."""
    q = a + np.roll(a, 1, -1) + np.roll(a, -1, -1)
    return q / 3 if kind == "mean" else q


def bioclim(tmin, tmax, pr, tmean=None):
    """The 19 variables from monthly arrays (..., 12). Returns (variables (..., 19), selected quarter indices)."""
    t = (tmin + tmax) / 2 if tmean is None else tmean
    qt, qp = quarters(t, "mean"), quarters(pr, "sum")
    with np.errstate(invalid="ignore", divide="ignore"):
        bio5, bio6 = tmax.max(-1), tmin.min(-1)
        bio2 = (tmax - tmin).mean(-1)
        pick = {k: np.nan_to_num(v, nan=-np.inf).argmax(-1) if f == "max" else np.nan_to_num(v, nan=np.inf).argmin(-1)
                for k, (v, f) in dict(wettest=(qp, "max"), driest=(qp, "min"), warmest=(qt, "max"), coldest=(qt, "min")).items()}
        take = lambda a, i: np.take_along_axis(a, i[..., None], -1)[..., 0]
        out = [
            t.mean(-1), bio2, 100 * bio2 / (bio5 - bio6), t.std(-1), bio5, bio6, bio5 - bio6,
            take(qt, pick["wettest"]), take(qt, pick["driest"]), qt.max(-1), qt.min(-1),
            pr.sum(-1), pr.max(-1), pr.min(-1), 100 * pr.std(-1) / pr.mean(-1),
            qp.max(-1), qp.min(-1), take(qp, pick["warmest"]), take(qp, pick["coldest"]),
        ]
    v = np.stack(out, -1)
    bad = ~np.isfinite(t).all(-1) | ~np.isfinite(pr).all(-1)
    v[bad] = np.nan
    return v, pick


def monthly(c, s):
    """Site x source x (tmin, tmax, pr) x 30 x 12, on years without known CHELSA faults; and CHELSA/station tas."""
    x = core.daily(c, s, core.faulty(c))[:, [0, 1, 2]]  # Station, CHELSA, ERA5
    first = np.flatnonzero(DATES.day == 1)
    length = np.diff(np.append(first, len(DATES)))
    m = np.stack([np.add.reduceat(x[:, :, i].astype(float), first, -1) for i in (1, 2, 3)], 2)
    m[:, :, :2] /= length
    k = (s.country == c).to_numpy()
    more = np.stack([np.stack([np.load(S17 / f"{p}-{v}.npy")[:, k].T for v in ("tmin", "tmax", "prec")], 1) for p in SOURCES[3:]], 1)
    m = np.concatenate([m, more.astype(float)], 1).reshape(len(x), len(SOURCES), 3, 30, 12)
    good = np.isfinite(m).all((1, 2, 4))
    m[np.broadcast_to(~good[:, None, None, :, None], m.shape)] = np.nan
    tas = None
    if c != "FRM":
        r, _ = complete_years(raw(c, s), core.faulty(c))
        tas = np.stack([np.add.reduceat(r[:, i, 0].astype(float), first, -1) / length for i in (0, 1)], 1).reshape(len(x), 2, 30, 12)
        tas[np.broadcast_to(~good[:, None, :, None], tas.shape)] = np.nan
    return m, good, tas


def averages(m, years=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mm = np.nanmean(m if years is None else m[..., years, :], -2)
    return bioclim(mm[..., 0, :], mm[..., 1, :], mm[..., 2, :])[0]


def score(c, s, m, good):
    g = s[s.country == c].reset_index(drop=True)
    block = g.block.to_numpy()
    enough = good.sum(1) >= 20
    m = np.where(enough[:, None, None, None, None], m, np.nan)
    avg = averages(m)  # site x source x 19
    yearly, pick = bioclim(m[..., 0, :, :], m[..., 1, :, :], m[..., 2, :, :])  # site x source x 30 x 19
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        sd_station = np.nanstd(yearly[:, 0], 1, ddof=1)  # site x 19
    # resamples: three-year blocks of years and 50 km blocks of stations
    rng = np.random.default_rng(42)
    w = draws(block)
    year_draws = [(rng.integers(0, 10, 10)[:, None] * 3 + np.arange(3)).ravel() for _ in range(len(w))]
    rows, quarter_rows = [], []
    boot_err = np.full((len(w), len(SOURCES) - 1, 19), np.nan)
    for b, yd in enumerate(year_draws):
        a = averages(m, yd)
        e = np.abs((a[:, 1:] - a[:, :1]) / sd_station[:, None])
        ok = np.isfinite(e)
        boot_err[b] = (w[b][:, None, None] * np.where(ok, e, 0)).sum(0) / (w[b][:, None, None] * ok).sum(0)
    for j, p in enumerate(SOURCES[1:], 1):
        for i, name in enumerate(NAMES):
            raw_err = avg[:, j, i] - avg[:, 0, i]
            scaled = raw_err / sd_station[:, i]
            ok = np.isfinite(scaled) & (sd_station[:, i] > 0)
            row = dict(region=c, variable=name, source=p, stations=ok.sum(), blocks=len(np.unique(block[ok])))
            if ok.sum() < 20 or row["blocks"] < 8:
                rows.append(row | dict(label="untested"))
                continue
            yv, ys = yearly[:, j, :, i], yearly[:, 0, :, i]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                r = np.array([np.corrcoef(a[np.isfinite(a) & np.isfinite(o)], o[np.isfinite(a) & np.isfinite(o)])[0, 1] if (np.isfinite(a) & np.isfinite(o)).sum() >= 20 else np.nan
                              for a, o in zip(yv, ys)])
                sd_ratio = np.nanstd(yv, 1, ddof=1) / np.nanstd(ys, 1, ddof=1)
            mae = np.abs(scaled[ok]).mean()
            row |= dict(observed=np.mean(avg[ok, 0, i]), bias=raw_err[ok].mean(), abs_error=np.abs(raw_err[ok]).mean(),
                        mae_scaled=mae, median_abs_scaled=np.median(np.abs(scaled[ok])), low=np.nanquantile(boot_err[:, j - 1, i], 0.025),
                        high=np.nanquantile(boot_err[:, j - 1, i], 0.975), label=core.labelled(mae),
                        yearly_r=np.nanmedian(r[ok]), sd_ratio=np.nanmedian(sd_ratio[ok]),
                        places_rho=spearmanr(avg[ok, 0, i], avg[ok, j, i]).statistic, scored=name not in SELECTED)
            rows.append(row)
        for name, kind in SELECTED.items():
            ps, pp = pick[kind][:, 0], pick[kind][:, j]
            valid = np.isfinite(yearly[:, 0, :, 0]) & np.isfinite(yearly[:, j, :, 0]) & enough[:, None]
            mode = np.array([np.bincount(q[v], minlength=12).argmax() if v.any() else -1 for q, v in zip(ps, valid)])
            quarter_rows.append(dict(region=c, variable=name, quarter=kind, source=p, station_years=valid.sum(),
                                     differs_from_station=(ps != pp)[valid].mean(), station_changes_between_years=(ps != mode[:, None])[valid].mean()))
    # averages against years, at stations
    av = []
    for i, name in enumerate(NAMES):
        between = np.nanstd(avg[enough, 0, i], ddof=1)
        av.append(dict(region=c, variable=name, median_sd_years=np.nanmedian(sd_station[enough, i]), sd_between_places=between,
                       ratio=np.nanmedian(sd_station[enough, i]) / between))
    return rows, quarter_rows, av, dict(avg=avg, yearly=yearly, sd_station=sd_station, enough=enough)


def tas_check(c, m, tas, keep):
    """Sensitivity: temperature variables from tas, CHELSA against stations, as CHELSA does."""
    if tas is None:
        return []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mm, tt = np.nanmean(m[:, :2], -2), np.nanmean(tas, -2)
    rows = []
    for variant, t in (("midpoint", None), ("tas", tt)):
        v = bioclim(mm[:, :, 0], mm[:, :, 1], mm[:, :, 2], t)[0]
        for i in (0, 9, 10):  # BIO1, 10, 11
            e = v[:, 1, i] - v[:, 0, i]
            e = e[keep["enough"] & np.isfinite(e)]
            rows.append(dict(region=c, variable=NAMES[i], variant=variant, bias=e.mean(), abs_error=np.abs(e).mean(),
                             mae_scaled=np.nanmean(np.abs(e) / keep["sd_station"][keep["enough"] & np.isfinite(v[:, 1, i] - v[:, 0, i]), i])))
    return rows


def predictions(t, quarters_t, av, core_scores, b5_result):
    def get(c, v, p, col):
        q = t[(t.region == c) & (t.variable == v) & (t.source == p)]
        return q[col].iloc[0] if len(q) else np.nan

    out = []

    def add(k, text, holds, detail):
        out.append(dict(prediction=k, text=text, holds=holds, detail=detail))

    b1 = {(c, v): get(c, v, "CHELSA", "median_abs_scaled") for c in ("NLD", "DEC") for v in GROUPS["level"]}
    add("B1", "Temperature level reproduced well in flat regions (partly known)", all(v <= 0.5 for v in b1.values()),
        "; ".join(f"{c} {v} {x:.2f}" for (c, v), x in b1.items()))
    rank = lambda v: LABEL_RANK[core.labelled(get("CHE", v, "CHELSA", "median_abs_scaled"))]
    a, b = np.mean([rank(v) for v in ("bio2", "bio7")]), np.mean([rank(v) for v in ("bio1", "bio10", "bio11")])
    add("B2", "Temperature range the weakest temperature group in Switzerland", a > b,
        f"range labels (BIO2, BIO7) mean rank {a:.1f}; level (BIO1, 10, 11) {b:.1f}; values " +
        ", ".join(f"{v} {get('CHE', v, 'CHELSA', 'median_abs_scaled'):.2f}" for v in ("bio2", "bio7", "bio1", "bio10", "bio11")))
    b3 = {}
    for c in ALL:
        daily_err = [core_scores[c][k] for k in ("rx1", "dry")]
        b3[c] = (max(get(c, v, "CHELSA", "median_abs_scaled") for v in GROUPS["amount"]), min(daily_err))
    add("B3", "Monthly rain amounts fare better than daily rain measures (partly known)", all(x < y for x, y in b3.values()),
        "; ".join(f"{c} worst monthly {x:.2f} < best daily {y:.2f}" for c, (x, y) in b3.items()))
    q = quarters_t[(quarters_t.region == "NLD") & (quarters_t.source == "CHELSA") & quarters_t.variable.isin(["bio8", "bio9"])]
    add("B4", "Unstable quarter selection in the Netherlands", (q.differs_from_station >= 0.2).any(),
        "; ".join(f"{r.variable} {r.differs_from_station:.2f}" for r in q.itertuples()))
    add("B5", "CHELSA and TerraClimate agree more with each other than with stations", *b5_result)
    av = pd.DataFrame(av)
    r = lambda c, v: av[(av.region == c) & (av.variable == v)].ratio.iloc[0]
    add("B6", "A single year departs more than places differ, in flat regions", r("NLD", "bio1") > 1 and r("NLD", "bio12") > 1 and r("CHE", "bio1") < 1,
        f"NLD bio1 {r('NLD', 'bio1'):.2f}, NLD bio12 {r('NLD', 'bio12'):.2f}, CHE bio1 {r('CHE', 'bio1'):.2f}")
    b7 = {v: get("CHE", v, "CHELSA", "sd_ratio") for v in ("bio1", "bio10")}
    add("B7", "CHELSA overstates Swiss year-to-year temperature variation (known before the 2016 fault)", all(v > 1 for v in b7.values()),
        "; ".join(f"{v} {x:.2f}" for v, x in b7.items()))
    return out


def b5(keep):
    """For BIO1 and BIO12 averages: median |CHELSA - TerraClimate| against each one's median error, per region."""
    res, detail = [], []
    for c, k in keep.items():
        a, ok = k["avg"], k["enough"]
        for i, v in ((0, "bio1"), (11, "bio12")):
            d = np.nanmedian(np.abs(a[ok, 1, i] - a[ok, 3, i]))
            ec, et = np.nanmedian(np.abs(a[ok, 1, i] - a[ok, 0, i])), np.nanmedian(np.abs(a[ok, 3, i] - a[ok, 0, i]))
            res.append(d < min(ec, et))
            detail.append(f"{c} {v} between {d:.2f} vs CHELSA {ec:.2f}, TerraClimate {et:.2f}")
    return all(res), "; ".join(detail)


def main():
    s = stations()
    rows, quarter_rows, av, tas_rows, keep = [], [], [], [], {}
    t1 = pd.read_csv(f"{OUT}/core-scores.csv")
    core_scores = {c: {m: t1[(t1.region == c) & (t1.metric == m) & (t1.summary == "mean") & (t1.source == "CHELSA")]["median"].abs().iloc[0]
                       for m in ("rx1", "dry")} for c in ALL}
    for c in ALL:
        m, good, tas = monthly(c, s)
        r, q, a, k = score(c, s, m, good)
        rows += r
        quarter_rows += q
        av += a
        keep[c] = k
        tas_rows += tas_check(c, m, tas, k)
        np.savez_compressed(core.KEEP / f"bioclim-{c}.npz", sources=SOURCES, names=NAMES, averages=k["avg"], yearly=k["yearly"])
        print(c, "done", flush=True)
    t, qt = pd.DataFrame(rows), pd.DataFrame(quarter_rows)
    t.to_csv(f"{OUT}/bioclim-scores.csv", index=False, float_format="%.5g")
    qt.to_csv(f"{OUT}/bioclim-quarters.csv", index=False, float_format="%.4g")
    pd.DataFrame(av).to_csv(f"{OUT}/bioclim-averages-vs-years.csv", index=False, float_format="%.4g")
    pd.DataFrame(tas_rows).to_csv(f"{OUT}/bioclim-tas-check.csv", index=False, float_format="%.4g")
    p = pd.DataFrame(predictions(t, qt, av, core_scores, b5(keep)))
    p.to_csv(f"{OUT}/bioclim-predictions.csv", index=False)
    print(p[["prediction", "holds"]].to_string(index=False))


if __name__ == "__main__":
    main()
