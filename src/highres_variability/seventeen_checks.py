"""Score the written predictions of both parts and recalculate key numbers by another route."""

import sys

import numpy as np
import pandas as pd

from .reanalysis_archive import OUT as FILES
from .seventeen import FAMILY, OUT, YM, daily, save
from .seventeen_archive import CACHE
from .seventeen_reanalysis import BASES, FILE, LIST, TAG
from .sixteen import ALL, NAMES, raw, stations
from .ten import DATES


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def part_a():
    rows = []

    def add(test, region, what, value, holds):
        rows.append(dict(test=test, region=region, quantity=what, value=value, holds=bool(holds)))

    for r in read("era5-land-rain").itertuples():
        add("P1", r.region, "wet-day agreement of ERA5-Land and ERA5", r.agreement, r.agreement >= 0.95)
    u = read("uncertainty")
    for c, q in u.groupby("region", sort=False):
        n = (q.outside_family >= 0.6).mean()
        add("P2", c, "share of measures with stations outside the ERA5-based range in at least 60% of cases", n, n > 0.5)
    e = read("chelsa-steps").set_index(["region", "measure"])
    for c in ALL:
        r = e.loc[(c, "dry14")]
        add("P3", c, "error in 14-day dry spells, ERA5 over CHELSA", r.ERA5_error / r.CHELSA_error, r.ERA5_error >= 0.8 * r.CHELSA_error)
    for c in ("CHE", "FRM"):
        r = e.loc[(c, "midpoint")]
        v = (r.ERA5_error - r.Step_error) / (r.ERA5_error - r.CHELSA_error)
        add("P4", c, "share of CHELSA's gain reached by a fixed height correction", v, v >= 0.8)
    h = read("heat").set_index(["region", "product", "rule"]).detected
    for c in ALL:
        d = [h[c, p, "own local"] - h[c, p, "25 °C"] for p in FAMILY]
        add("P5", c, "smallest gain in hot-day detection from own local thresholds", min(d), min(d) >= 0.1)
    m = read("monthly-enough").set_index(["region", "measure"]).years_months
    for name, low in [("frost_days", False), ("warm_days", False), ("wettest_day", True), ("dry_spell", True), ("late_frost", True)]:
        for c in ALL:
            if (c, name) in m.index:
                add("P6", c, f"explained by monthly data, {name}", m[c, name], m[c, name] < 0.5 if low else m[c, name] > 0.8)
    q = read("monthly-products").query("quantity=='temperature'").set_index(["region", "product"]).r_era5
    for c in ALL:
        add("P7", c, "correlation of yearly temperature with ERA5, TerraClimate", q[c, "TerraClimate"], q[c, "TerraClimate"] > 0.98 and q[c, "WorldClim"] < q[c, "TerraClimate"])
    for r in u[u.measure == "wettest_day"].itertuples():
        add("P8", r.region, "wettest-day error, E-OBS over ERA5 family", r.eobs_error / r.shared_error, r.eobs_error < 0 and abs(r.eobs_error) < abs(r.shared_error))
    save("predictions", rows)
    print(pd.DataFrame(rows).round(3).to_string())


def part_b():
    rows = []

    def add(test, region, what, value, holds):
        rows.append(dict(test=test, region=region, quantity=what, value=value, holds=bool(holds)))

    t, sp = read(f"reanalysis-scores{TAG}"), read(f"reanalysis-spread{TAG}")
    raw_ = t[t.state == "raw"].set_index(["region", "measure", "reanalysis"])
    same = t[t.state == "same height"].set_index(["region", "measure", "reanalysis"])
    for c in ALL:
        a, b = [[raw_.bias[c, m, p] for p in BASES] for m in ("wet_days", "dry14")]
        add("R1", c, "smallest excess of wet days", min(a), min(a) > 0)
        add("R1", c, "smallest shortfall of 14-day dry spells", max(b), max(b) < 0)
    for c in ALL:
        r = [same.yearly_r[c, "midpoint", p] for p in BASES]
        add("R2", c, "yearly temperature correlation, ERA5 minus the best other", r[0] - max(r[1:]), r[0] > max(r[1:]))
    big = 0
    for c in ALL:
        d = [raw_.bias[c, "wettest_day", p] for p in BASES]
        big += min(d) == d[1]
        add("R3", c, "wettest-day error, largest value among the three", max(d), max(d) < 0)
    add("R3", "all", "regions where MERRA-2 weakens it most", big, big >= 3)
    n = (sp.range_same_height > sp.range_era5_products).mean()
    add("R4", "all", "cases where reanalyses differ more than the four ERA5-based products", n, n >= 2 / 3)
    save(f"reanalysis-predictions{TAG}", rows)
    print(pd.DataFrame(rows).round(3).to_string())


def alignment(s):
    """Best day and month shifts, which should be zero."""
    rows = []
    for c in ALL:
        k = np.flatnonzero(s.country == c)
        x = raw(c, s)
        o, e = x[:, 0], x[:, 2]
        for b, f in FILE.items():
            if not (FILES / f"{f}-pr.npy").exists():
                continue
            for i, v in ((2, "tasmax"), (3, "pr")):
                p = np.load(FILES / f"{f}-{v}.npy", mmap_mode="r")[:, k].T
                r = {}
                for lag in (-1, 0, 1):
                    q = np.roll(p, lag, 1)[:, 2:-2]
                    for label, ref in (("station", o[:, i, 2:-2]), ("ERA5", e[:, i, 2:-2])):
                        ok = np.isfinite(q) & np.isfinite(ref)
                        r[label, lag] = np.corrcoef(q[ok], ref[ok])[0, 1]
                for label in ("station", "ERA5"):
                    best = max((-1, 0, 1), key=lambda g: r[label, g])
                    rows.append(dict(region=c, data=b, variable=v, against=label, best_shift=best, r=r[label, 0], r_before=r[label, -1], r_after=r[label, 1]))
        months = pd.Series(DATES.month)
        for p in ("WorldClim", "TerraClimate"):
            q = np.load(CACHE / f"{p}-tmax.npy")[:, k].T
            m = np.add.reduceat(np.nan_to_num(o[:, 2], nan=-1e6), np.flatnonzero(DATES.day == 1), axis=1) / np.bincount(YM)
            m = np.where(m < -100, np.nan, m)
            cyc = lambda a: a - np.nanmean(a.reshape(len(a), 30, 12), 1).repeat(1, 0)[:, np.tile(np.arange(12), 30)]
            r = {}
            for lag in (-1, 0, 1):
                a, b_ = cyc(np.roll(q, lag, 1)), cyc(m)
                ok = np.isfinite(a) & np.isfinite(b_)
                r[lag] = np.corrcoef(a[ok], b_[ok])[0, 1]
            rows.append(dict(region=c, data=p, variable="tmax", against="station", best_shift=max(r, key=r.get), r=r[0], r_before=r[-1], r_after=r[1]))
    save("alignment", rows)
    print(pd.DataFrame(rows).round(3).to_string())


def limits():
    """How many answers change when a limit chosen by judgement moves? Added for the parameter register."""
    from .seventeen_reanalysis import owner

    rows = []

    def add(name, used, tried, a, b):
        a, b = np.asarray(a, str), np.asarray(b, str)
        rows.append(dict(limit=name, used=used, tried=tried, changed=(a != b).sum(), of=len(a)))

    r = read("amount").query("best").ratio.dropna()
    size = lambda s, m: np.digitize(r, [s, m], right=True)
    for s, m in ((0.4, 1), (0.6, 1), (0.5, 0.8), (0.5, 1.2)):
        add("error size, small and moderate", "0.5 and 1", f"{s} and {m}", size(0.5, 1), size(s, m))
    y = read("scores").query("use=='years' and product!='EOBS' and label!='untested'")
    use = lambda r: (y.low > 0) & (y.r >= r)
    for q in (0.6, 0.8):
        add("yearly correlation for use", "0.7", q, use(0.7), use(q))
    m = read("monthly-enough")
    x = pd.concat([m.places_monthly, m.years_months]).dropna()
    need = lambda a, b: np.where(x > b, 2, np.where(x >= a, 1, 0))
    for a, b in ((0.4, 0.8), (0.6, 0.8), (0.5, 0.7), (0.5, 0.9)):
        add("monthly data, necessary and sufficient", "50% and 80%", f"{a:.0%} and {b:.0%}", need(0.5, 0.8), need(a, b))
    t, half = read(f"reanalysis-scores{TAG}"), read(f"reanalysis-spread{TAG}").set_index(["region", "measure"]).sampling
    b = t.pivot_table(index=["region", "measure", "state"], columns="reanalysis", values="bias")[BASES]
    whose = lambda state, **k: [owner(b.loc[(*i, state)].to_list(), h, **k) for i, h in half.items()]
    base = whose("same height")
    for k in (dict(share=0.4), dict(share=0.6), dict(times=1.5), dict(times=3)):
        add("shared error among reanalyses", "half and twice", str(k), base, whose("same height", **k))
    add("height correction of reanalyses", "6.5 degC per km", "none", base, whose("raw"))
    save("limits", rows)
    print(pd.DataFrame(rows).to_string())


def by_hand(s):
    """Regional means and errors with plain pandas from the daily series."""
    rows = []
    t = read("scores").query("use=='amount'").set_index(["region", "measure", "product"])
    for c in ALL:
        x = daily(c, s)[:, :6]
        got = {m: [] for m in ("wet_days", "frost_days", "warm_days", "wettest_day", "rain", "hot_dry", "midpoint")}
        for site in x:
            f = {m: [] for m in got}
            for j in range(6):
                d = pd.DataFrame(site[j].T, columns=["t", "n", "x", "p"], index=DATES)[["n", "x", "p"]].dropna()
                y = d.index.year
                n = y.nunique()
                f["wet_days"].append((d.p >= 1).sum() / n if n else np.nan)
                f["frost_days"].append((d.n < 0).sum() / n if n else np.nan)
                f["warm_days"].append((d.x >= 25).sum() / n if n else np.nan)
                # Days of April-September at or above 25 inside dry spells of at least seven days.
                full = d.reindex(DATES)
                dry = full.p < 1
                length = dry.groupby((dry != dry.shift()).cumsum()).transform("size")
                warm = full.index.month.isin(range(4, 10))
                f["hot_dry"].append(((full.x >= 25) & dry & (length >= 7) & warm).sum() / n if n else np.nan)
                f["wettest_day"].append(d.p.groupby(y).max().mean())
                f["rain"].append(d.p.astype(float).groupby(y).sum().mean())
                f["midpoint"].append(d[["n", "x"]].astype(float).mean(axis=1).groupby(y).mean().mean())
            for m in got:
                got[m].append(f[m])
        for m, v in got.items():
            v = np.array(v)
            v = v[np.isfinite(v).all(1)]
            for j, p in enumerate(NAMES[1:], 1):
                e, ref = abs(v[:, j] - v[:, 0]).mean(), t.loc[(c, m, p)]
                rows.append(dict(region=c, measure=m, product=p, by_hand=e, scored=ref.error, same=np.isclose(e, ref.error, rtol=1e-3)))
    save("recalculated", rows)
    q = pd.DataFrame(rows)
    print("recalculated", q.same.sum(), "of", len(q))
    print(q[~q.same].to_string())


if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a not in ("interim", "to-2018")] or ["part_a", "by_hand", "part_b", "alignment", "limits"]:
        globals()[name](*([stations()] if name in ("alignment", "by_hand") else []))
