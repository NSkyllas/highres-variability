"""How much would the answers change with another reanalysis underneath? Session 17 Part B."""

import sys

import numpy as np
import pandas as pd

from .fifteen import MEASURES as RULES, summarise
from .reanalysis_archive import MEMBER_YEARS, OUT as FILES, bilinear
from .seventeen import CI, FAMILY, FAULT, MEASURES, MONTH, NEEDS_MEAN, NOT_YEARLY, YEAR, YM, gaps, month_sums, panel as part_a, save, slopes
from .seventeen_archive import CACHE
from .sixteen import ALL, NAMES, complete_years, draws, raw, stations, statistic, values
from .ten import DATES

LIST = [m for m in MEASURES if m not in NEEDS_MEAN]
INTERIM = "interim" in sys.argv  # Compare ERA5 and MERRA-2 before JRA-3Q is complete.
TAG = "-interim" if INTERIM else ""
BASES = ["ERA5", "MERRA-2"] if INTERIM else ["ERA5", "MERRA-2", "JRA-3Q"]
FILE = {"MERRA-2": "MERRA2", "JRA-3Q": "JRA3Q"}
STATES = ["raw", "same height", "foundation"]
RATE = 0.0065
COLUMNS = ["Station", *[f"{b}|{k}" for k in STATES for b in BASES]]


def column(base, state):
    return COLUMNS.index(f"{base}|{state}")


def rescale(rain, target):
    """Keep the days of one series and the monthly totals of another."""
    a, b = month_sums(rain.astype(float)), month_sums(target.astype(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        f = np.where(a > 0, b / a, np.where(np.isfinite(a), 1.0, np.nan))
    return rain * f[:, YM]


def series(c, s):
    """Station, then three reanalyses in three states. The first input is always the midpoint."""
    x, _ = complete_years(raw(c, s), (FAULT,))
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
            if state == "foundation":
                y[:, 1:3] += (gap[:, None] * slopes(s)[MONTH][None])[:, None]
                y[:, 3] = rescale(q[:, 3], x[:, 1, 3])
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


def owner(errors, half):
    """Whose error is it? Errors of ERA5 and the two others at the same height."""
    e, others = errors[0], np.array(errors[1:])
    if abs(e) < half:
        return "too small to judge"
    if (np.sign(others) == np.sign(e)).all() and abs(others).min() >= abs(e) / 2:
        return "common"
    if abs(e) >= 2 * abs(others).mean():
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


def member_days():
    """Daily minimum, maximum and rain of ten members at the stations, on days ending at 24 UTC."""
    path = CACHE / "eda-daily.npy"
    if path.exists():
        return np.load(path, mmap_mode="r")
    import eccodes

    s, keys = stations(), {"mn2t": 0, "mx2t": 1, "tp": 2}
    n = 24 * sum(366 if y % 4 == 0 else 365 for y in MEMBER_YEARS) // 3
    day0 = {y: pd.Timestamp(f"{y}-01-01") for y in MEMBER_YEARS}
    first, total = {}, 0
    for y in MEMBER_YEARS:
        first[y] = total
        total += (366 if y % 4 == 0 else 365) * 8
    assert total == n
    a, lat, lon = np.full((10, 3, n, len(s)), np.nan, "f4"), None, None
    for f in sorted((FILES / "eda").glob("*.grib")):
        with f.open("rb") as h:
            while (g := eccodes.codes_grib_new_from_file(h)) is not None:
                get = lambda k: eccodes.codes_get(g, k)
                shape = get("Nj"), get("Ni")
                if lat is None:
                    lat = np.linspace(get("latitudeOfLastGridPointInDegrees"), get("latitudeOfFirstGridPointInDegrees"), shape[0])
                    lon = np.linspace(get("longitudeOfFirstGridPointInDegrees"), get("longitudeOfLastGridPointInDegrees"), shape[1])
                t = pd.Timestamp(str(get("validityDate"))) + pd.Timedelta(hours=get("validityTime") // 100)
                # An interval ending at 00 UTC belongs to the day before.
                e = t - pd.Timedelta(hours=3)
                if e.year in day0:
                    i = first[e.year] + int((e - day0[e.year]) / pd.Timedelta(hours=3))
                    a[get("number"), keys[get("shortName")], i] = bilinear(eccodes.codes_get_values(g).reshape(shape)[::-1], lat, lon, s)
                eccodes.codes_release(g)
        print(f.name, flush=True)
    a = a.reshape(10, 3, -1, 8, len(s))
    # The last interval of each year is not in the request. The first interval holds the year before.
    d = np.stack([np.nanmin(a[:, 0], 2) - 273.15, np.nanmax(a[:, 1], 2) - 273.15, np.nansum(a[:, 2], 2) * 1000], 1)
    missing = np.isnan(a).sum((1, 3)).max((0, 2))
    print("days with a missing interval", (missing > 0).sum(), "worst", missing.max())
    np.save(path, d)
    return d


def nine(z, name):
    """Station statistic over the ensemble's years only."""
    ok = np.isfinite(z[name]).all(1)
    v = summarise(z[name], RULES[name][3] if name in RULES else "mean", ok[:, None].astype(float), z["dry7"])
    v[ok.sum(1) < 7] = np.nan
    return v


def ensemble(s):
    d, rows = member_days(), []
    use = np.isin(DATES.year, MEMBER_YEARS)
    for c in ALL:
        k = (s.country == c).to_numpy()
        x, _ = complete_years(raw(c, s), (FAULT,))
        y = np.full((k.sum(), 12, 4, len(DATES)), np.nan, "f4")
        y[:, :2] = x[:, [0, 2]]
        good = np.isfinite(x[:, 0, 1])
        for m in range(10):
            q = np.full((k.sum(), 3, len(DATES)), np.nan, "f4")
            q[..., use] = np.asarray(d[m])[..., k].transpose(2, 0, 1)
            y[:, m + 2, 1:] = np.where(good[:, None], q, np.nan)
        y[:, :, 0] = (y[:, :, 1] + y[:, :, 2]) / 2
        y[..., ~use] = np.nan
        z = [values(y[i : i + 40]) for i in range(0, len(y), 40)]
        z = {key: np.concatenate([q[key] for q in z]) for key in z[0]}
        for name in LIST:
            v = nine(z, name)
            ok = np.isfinite(v).all(1)
            v = v[ok]
            rows.append(dict(region=c, measure=name, stations=ok.sum(), observed=v[:, 0].mean(), era5_bias=v[:, 1].mean() - v[:, 0].mean(), era5_error=abs(v[:, 1] - v[:, 0]).mean(),
                             member_sd_region=v[:, 2:].mean(0).std(ddof=1), member_sd_station=v[:, 2:].std(1, ddof=1).mean(), member_mean=v[:, 2:].mean()))
        print(c, flush=True)
    save("era5-ensemble", rows)
    print(pd.DataFrame(rows).round(3).to_string())


def main():
    s = stations()
    compare(s)
    if not INTERIM:
        ensemble(s)


if __name__ == "__main__":
    main()
