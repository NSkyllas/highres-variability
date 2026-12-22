"""How much do global reanalyses differ from each other and from the stations? Session 17 Part B."""

from itertools import combinations
import sys

import numpy as np
import pandas as pd

from .reanalysis_archive import OUT as FILES
from .seventeen import CI, FAMILY, FAULT, MEASURES, NEEDS_MEAN, NOT_YEARLY, gaps, panel as part_a, save
from .seventeen_archive import CACHE
from .sixteen import ALL, NAMES, complete_years, draws, raw, stations, statistic, values
from .ten import DATES

LIST = [m for m in MEASURES if m not in NEEDS_MEAN]
INTERIM = "interim" in sys.argv  # Compare ERA5 and MERRA-2 before JRA-3Q is complete.
TO_2018 = "to-2018" in sys.argv  # While December 2019 of JRA-3Q is missing, leave out 2019 everywhere.
TAG = "-interim" if INTERIM else "-to-2018" if TO_2018 else ""
BASES = ["ERA5", "MERRA-2"] if INTERIM else ["ERA5", "MERRA-2", "JRA-3Q"]
FILE = {"MERRA-2": "MERRA2", "JRA-3Q": "JRA3Q"}
STATES = ["raw", "same height"]
RATE = 0.0065
COLUMNS = ["Station", *[f"{b}|{k}" for k in STATES for b in BASES]]


def column(base, state):
    return COLUMNS.index(f"{base}|{state}")


def series(c, s):
    """Station, then the reanalyses, raw and at station height. The first input is always the midpoint."""
    x, _ = complete_years(raw(c, s), (FAULT, 29) if TO_2018 else (FAULT,))
    k = (s.country == c).to_numpy()
    out = np.full((len(x), len(COLUMNS), 4, len(DATES)), np.nan, "f4")
    out[:, 0] = x[:, 0]
    usable = np.isfinite(x[:, 0, 1])
    for b in BASES:
        if b == "ERA5":
            q, gap = x[:, 2], gaps(s)[k]
        else:
            q = np.stack([np.load(FILES / f"{FILE[b]}-{v}.npy", mmap_mode="r")[:, k].T for v in ("tasmin", "tasmin", "tasmax", "pr")], 1)
            q = np.where(usable[:, None], q, np.nan)
            gap = np.load(FILES / f"{FILE[b]}-height.npy")[k] - s.height.to_numpy()[k]
        for state in STATES:
            y = q.copy()
            if state == "same height":
                y[:, 1:3] += (RATE * gap)[:, None, None]
            out[:, column(b, state)] = y
    out[:, :, 0] = (out[:, :, 1] + out[:, :, 2]) / 2
    return out


def panel(c, s):
    path = CACHE / f"reanalysis-yearly-{c}{TAG}.npz"
    if not path.exists():
        x = series(c, s)
        z = [values(x[i : i + 40]) for i in range(0, len(x), 40)]
        np.savez_compressed(path, **{k: np.concatenate([q[k] for q in z]) for k in z[0]})
    with np.load(path) as f:
        return {k: f[k].astype(float) for k in f.files}


def owner(errors, half, share=0.5, times=2):
    """Whose error is it? Errors of ERA5 and the two others at the same height."""
    e, others = errors[0], np.array(errors[1:])
    if abs(e) < half:
        return "too small to judge"
    if (np.sign(others) == np.sign(e)).all() and abs(others).min() >= abs(e) * share:
        return "common"
    if abs(e) >= times * abs(others).mean():
        return "specific to ERA5"
    return "mixed"


def yearly_r(z, name, j):
    if name in NOT_YEARLY:
        return np.nan
    v, r = z[name], []
    for q in v:
        ok = np.isfinite(q).all(0)
        if ok.sum() >= 20 and np.ptp(q[0, ok]) > 0 and np.ptp(q[j, ok]) > 0:
            r.append(np.corrcoef(q[0, ok], q[j, ok])[0, 1])
    return np.mean(r) if r else np.nan


def departures(z, name):
    """Yearly departures from each series' own average, on complete years."""
    a = np.where(np.isfinite(z[name]).all(1)[:, None], z[name], np.nan)
    return a - np.nanmean(a, 2, keepdims=True)


def agreement(s):
    """Reanalyses against each other, and how much of their error their differences reveal."""
    pairs, stats = [], []
    for c in ALL:
        z = panel(c, s)
        block = s[s.country == c].block.to_numpy()
        for name in LIST:
            v = statistic(z, name)
            k = np.isfinite(v).all(1)
            j = [column(b, "same height") for b in BASES]
            o, q, w = v[k, 0], v[k][:, j], draws(block[k])
            w = w[w.sum(1) > 0]
            a = None if name in NOT_YEARLY else departures({name: z[name][k]}, name)
            for (i, x), (l, y) in combinations(enumerate(BASES), 2):
                d = q[:, l] - q[:, i]
                lo, hi = np.quantile((w @ d) / w.sum(1), CI)
                row = dict(region=c, measure=name, first=x, second=y, stations=k.sum(), observed=o.mean(), difference=d.mean(), low=lo, high=hi, station_difference=abs(d).mean())
                if a is not None:
                    e, f = a[:, j[i]], a[:, j[l]]
                    with np.errstate(invalid="ignore", divide="ignore"):
                        r = np.nansum(e * f, 1) / np.sqrt(np.nansum(e**2, 1) * np.nansum(f**2, 1))
                    row.update(yearly_r=np.nanmean(r), yearly_difference=np.nanmean(abs(e - f)))
                pairs.append(row)
            error = abs(q - o[:, None]).mean()
            between = np.mean([abs(q[:, x] - q[:, y]).mean() for x, y in combinations(range(len(BASES)), 2)])
            stats.append(dict(region=c, measure=name, stations=k.sum(), observed=o.mean(), range_region=np.ptp(q.mean(0)), range_percent=100 * np.ptp(q.mean(0)) / abs(o.mean()),
                              sampling=np.ptp(np.quantile((w @ o) / w.sum(1), CI)) / 2, between=between, error=error, between_over_error=between / error,
                              inside=((o >= q.min(1)) & (o <= q.max(1))).mean(), same_side=(np.sign(q - o[:, None]) == np.sign(q[:, :1] - o[:, None])).all(1).mean()))
    save(f"reanalysis-pairs{TAG}", pairs)
    save(f"reanalysis-uncertainty{TAG}", stats)
    print(pd.DataFrame(pairs).round(3).to_string())
    print(pd.DataFrame(stats).round(3).to_string())


def compare(s):
    rows, spread = [], []
    for c in ALL:
        z, a = panel(c, s), part_a(c, s)
        block = s[s.country == c].block.to_numpy()
        for name in LIST:
            v, u = statistic(z, name), statistic(a, name)
            k = np.isfinite(v).all(1) & np.isfinite(u).all(1)
            o, w = v[k, 0], draws(block[k])
            w = w[w.sum(1) > 0]
            half = np.ptp(np.quantile((w @ o) / w.sum(1), CI)) / 2
            for state in STATES:
                for b in BASES:
                    j = column(b, state)
                    d = v[k, j] - o
                    e = abs(v[k, column("ERA5", state)] - o)
                    lo, hi = np.quantile((w @ (abs(d) - e)) / w.sum(1), CI)
                    rows.append(dict(region=c, measure=name, state=state, reanalysis=b, stations=k.sum(), observed=o.mean(), bias=d.mean(), error=abs(d).mean(),
                                     minus_era5=(abs(d) - e).mean(), minus_low=lo, minus_high=hi, yearly_r=yearly_r(z, name, j)))
            bias = {q: [v[k, column(b, q)].mean() - o.mean() for b in BASES] for q in STATES}
            f = u[k][:, [NAMES.index(p) for p in FAMILY]].mean(0) - u[k, 0].mean()
            spread.append(dict(region=c, measure=name, stations=k.sum(), observed=o.mean(), sampling=half, **{f"range_{q.replace(' ', '_')}": np.ptp(bias[q]) for q in STATES},
                               range_era5_products=np.ptp(f), shared_error=f.mean(), chelsa_bias=f[0], owner="needs JRA-3Q" if INTERIM else owner(bias["same height"], half)))
        print(c, flush=True)
    save(f"reanalysis-scores{TAG}", rows)
    save(f"reanalysis-spread{TAG}", spread)
    print(pd.DataFrame(spread).round(2).to_string())


def main():
    s = stations()
    compare(s)
    agreement(s)


if __name__ == "__main__":
    main()
