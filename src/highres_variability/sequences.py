"""Chronological climate diagnostics at Dutch station locations."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from .grid_daily import WORK, YEARS
from .process import land, stations
from .validate import paired
from .download import VARIABLES

OUT = Path("results/session-5")
SOURCES = ("knmi", "chelsa", "era")
PERIODS = {
    "mam": (3, 4, 5),
    "jja": (6, 7, 8),
    "son": (9, 10, 11),
    "djf": (12, 1, 2),
    "apr_sep": tuple(range(4, 10)),
}


def load():
    mask = land()
    sites = stations(2019)
    keep = mask[sites.r, sites.c]
    sites = sites[keep]
    idx = np.full(mask.shape, -1, int)
    idx[mask] = np.arange(mask.sum())
    cols = idx[sites.r, sites.c]
    data = {v: [] for v in VARIABLES}
    for year in YEARS:
        for v, o, c in paired(year):
            e = np.load(WORK / f"{v}-{year}.npy", mmap_mode="r")[:, cols]
            data[v].append(np.stack([o[:, keep], c[:, keep], e], axis=-1))
    return (
        sites,
        pd.date_range("1990-01-01", "2019-12-31"),
        {v: np.concatenate(a) for v, a in data.items()},
    )


def anomalies(x, dates, width):
    # Fit the daily baseline on other years, with identical support across products.
    day = dates.day_of_year.to_numpy() - 1 - (dates.is_leap_year & (dates.month > 2)).astype(int)
    leap = (dates.month == 2) & (dates.day == 29)
    y = dates.year.to_numpy() - dates.year.min()
    z = np.full((y.max() + 1, 365, *x.shape[1:]), np.nan)
    z[y[~leap], day[~leap]] = np.where(np.isfinite(x).all(-1, keepdims=True), x, np.nan)[~leap]

    def smooth(a):
        return uniform_filter1d(a.sum(0) - a, width, axis=1, mode="wrap")

    n = smooth(np.isfinite(z).astype(float))
    avg = smooth(np.nan_to_num(z)) / np.where(n >= 9.99, n, np.nan)
    base = avg[y, day]
    base[leap] = (avg[y[leap], 58] + avg[y[leap], 59]) / 2
    return x - base


def runs(flag, hot=None):
    n = np.zeros(flag.shape[1:], int)
    longest = n.copy()
    count = n.copy()
    tropical = n.copy()
    heat = n.copy()
    for i, yes in enumerate(flag):
        count += (n == 0) & yes
        n = (n + 1) * yes
        longest = np.maximum(longest, n)
        if hot is not None:
            tropical = (tropical + hot[i]) * yes
            heat = np.maximum(heat, np.where((n >= 5) & (tropical >= 3), n, 0))
    return longest, count, heat


def season(a, t, lo, hi, p):
    z = a - a.mean(0)
    left = z[:-1] - z[:-1].mean(0)
    right = z[1:] - z[1:].mean(0)
    den = np.sqrt((left**2).sum(0) * (right**2).sum(0))
    warm, _, heat = runs(hi >= 25, hi >= 30)
    total = p.sum(0)
    top = np.sort(p, axis=0)[-int(np.ceil(len(p) * 0.1)) :].sum(0)
    groups = [
        (
            a,
            dict(
                anomaly_sd=a.std(0, ddof=1),
                lag1=np.divide(
                    (left * right).sum(0), den, out=np.full_like(den, np.nan), where=den > 0
                ),
                anomaly_change=abs(np.diff(a, axis=0)).mean(0),
            ),
        ),
        (t, dict(daily_change=abs(np.diff(t, axis=0)).mean(0))),
        (lo, dict(frost_run=runs(lo < 0)[0])),
        (hi, dict(warm_run=warm, heatwave=heat)),
        (
            p,
            dict(
                wet_pct=100 * (p >= 1).mean(0),
                top10_pct=np.divide(
                    100 * top, total, out=np.full_like(total, np.nan), where=total > 0
                ),
                wet_run=runs(p >= 1)[0],
                dry_run=runs(p < 1)[0],
            ),
        ),
    ]
    return {k: np.where(np.isfinite(x).all(0), v, np.nan) for x, g in groups for k, v in g.items()}


def first(flag, n=1):
    lengths = np.zeros(flag.shape[1:], int)
    result = np.full(flag.shape[1:], np.nan)
    for i, a in enumerate(flag):
        lengths = (lengths + 1) * a
        result = np.where((lengths == n) & np.isnan(result), i - n + 1, result)
    return result


def timing(t, dates):
    march = dates.get_loc(pd.Timestamp(dates[0].year, 3, 1))
    july = dates.get_loc(pd.Timestamp(dates[0].year, 7, 1))
    g = np.maximum(0, t - 5).cumsum(0)
    start = first(t[:july] > 5, 6) - march
    end = first(t[july:] < 5, 6) + july - march
    fields = dict(spring=first(t[march:july] > 10, 6), onset=start, end=end, length=end - start)
    for threshold in (100, 250, 500):
        fields[f"gdd{threshold}"] = first(g >= threshold) - march
    return {k: np.where(np.isfinite(t).all(0), x, np.nan) for k, x in fields.items()}


def opportunity(lo, t, p):
    flag = (lo >= 0) & (t > 5) & (p < 1)
    longest, count, _ = runs(flag)
    fields = dict(
        days=flag.sum(0),
        spells=count,
        longest=longest,
        mean_length=flag.sum(0) / np.maximum(1, count),
        fits7=(longest >= 7).astype(float),
    )
    return {k: np.where(np.isfinite(lo + t + p).all(0), x, np.nan) for k, x in fields.items()}


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    sites, dates, x = load()
    t, lo, hi, p = [x[k] for k in VARIABLES]
    a = {w: anomalies(t, dates, w) for w in (15, 31, 61)}
    frames = []

    def add(year, period, fields):
        for metric, values in fields.items():
            f = pd.DataFrame(values, columns=SOURCES)
            f["station"] = sites.station.to_numpy()
            frames.append(f.assign(year=year, period=period, metric=metric))

    for year in YEARS:
        current = dates.year == year
        add(year, "annual", timing(t[current], dates[current]))
        for name, months in PERIODS.items():
            if name == "djf":
                if year == 1990:
                    continue
                ix = ((dates.year == year - 1) & (dates.month == 12)) | (
                    current & (dates.month <= 2)
                )
            else:
                ix = current & dates.month.isin(months)
            fields = season(a[31][ix], t[ix], lo[ix], hi[ix], p[ix])
            for w in (15, 61):
                for k, v in season(a[w][ix], t[ix], lo[ix], hi[ix], p[ix]).items():
                    if k in ("anomaly_sd", "lag1", "anomaly_change"):
                        fields[f"{k}_{w}"] = v
            add(year, name, fields)
            if name in ("mam", "apr_sep"):
                add(year, name, opportunity(lo[ix], t[ix], p[ix]))
    pd.concat(frames).to_csv(OUT / "years.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    build()
