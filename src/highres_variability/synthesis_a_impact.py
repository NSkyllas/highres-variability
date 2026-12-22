"""How much does the autumn 2016 fault change results already reported?"""

import numpy as np
import pandas as pd

from .download import ROOT
from .fifteen import CACHE, OUT as MAIN, distance, match
from .fifteen_scores import COUNTRY, HEIGHT, XY, assess
from .product_scores import NAMES, SITES
from .synthesis_a import FAULT, GAP, save

LEVEL = {"temp": "Mean temperature", "frost_days": "Frost days", "warm_days": "Days ≥25 °C", "frost_spell": "Longest frost spell",
         "daily_change": "Daily temperature change", "hot_dry": "Hot, dry days", "late_frost": "Frost after warming", "window14": "14-day window"}


def trend(v):
    ok = np.isfinite(v)
    t = np.arange(v.shape[-1], dtype=float)
    out = np.full(v.shape[:-1], np.nan)
    for i in np.ndindex(out.shape):
        if ok[i].sum() >= 19:
            out[i] = 10 * np.polyfit(t[ok[i]], v[i][ok[i]], 1)[0]
    return out


def stations(z):
    groups = {"Netherlands": (SITES.country == "NLD").values, "Switzerland": (SITES.country == "CHE").values,
              "Swiss, below ERA5 surface": (SITES.country == "CHE").values & (GAP >= 300), "Swiss, above ERA5 surface": (SITES.country == "CHE").values & (GAP <= -300),
              "Swiss, 500-999 m": (SITES.country == "CHE").values & (HEIGHT >= 500) & (HEIGHT < 1000)}
    rows = []
    for name in LEVEL:
        full = np.where(np.isfinite(z[name]).all(1)[:, None], z[name], np.nan)
        less = full.copy()
        less[..., FAULT] = np.nan
        for stat in ("mean", "SD", "trend per decade"):
            if stat != "mean" and name not in ("temp", "frost_days", "warm_days"):
                continue
            a, b = [np.nanmean(v, -1) if stat == "mean" else np.nanstd(v, -1, ddof=1) if stat == "SD" else trend(v) for v in (full, less)]
            for g, k in groups.items():
                for j, p in enumerate(NAMES[:3]):
                    r = dict(measure=LEVEL[name], statistic=stat, group=g, product=p, sites=int(np.isfinite(a[k, 0]).sum()))
                    for tag, v in [("all", a), ("without_2016", b)]:
                        r[tag] = np.nanmean(v[k, j])
                        r["error_" + tag] = np.nanmean(abs(v[k, j] - v[k, 0]))
                    rows.append(r)
    save("impact-stations", rows)


def verdicts(z):
    """Repeat the main Session 15 test on the same pairs without 2016."""
    pairs = match(z, COUNTRY, HEIGHT, XY)
    keep = np.ones(30, bool)
    keep[FAULT] = False
    _, new = assess(z, pairs, "without 2016", years=keep)
    old = pd.read_csv(MAIN / "scores.csv")
    cols = ["country", "measure", "product", "label", "rank", "sign", "skill_none", "skill_averages"]
    t = old[cols].merge(pd.DataFrame(new)[cols], on=cols[:3], suffixes=("", "_without_2016"))
    save("impact-session-15", t[t["product"].isin(["CHELSA", "ERA5"])])


def neighbours(z):
    """Do nearby Swiss stations differ from their usual contrast in the same years? Compare with Session 8's extension."""
    v = np.where(np.isfinite(z["temp"]).all(1)[:, None], z["temp"], np.nan)
    ix = np.flatnonzero(SITES.country == "CHE")
    rows = []
    for tag, omit in [("all years", []), ("without 2016", [FAULT])]:
        t = v.copy()
        t[..., omit] = np.nan
        for j, p in enumerate(NAMES[:3]):
            if not j:
                continue
            q = []
            for n, a in enumerate(ix):
                for b in ix[n + 1:]:
                    d = t[a] - t[b]
                    ok = np.isfinite(d[0])
                    if ok.sum() < 20 or distance(XY[a], XY[b]) >= 25:
                        continue
                    o, m = [d[k, ok] - d[k, ok].mean() for k in (0, j)]
                    q.append((1 - ((m - o) ** 2).sum() / (o**2).sum(), np.corrcoef(o, m)[0, 1]))
            q = np.array(q)
            rows.append(dict(years=tag, product=p, pairs=len(q), median_skill=np.median(q[:, 0]), median_r=np.median(q[:, 1])))
    save("impact-neighbours", rows)


def maps():
    """Native-grid temperature and frost statistics with and without 2016."""
    rows = []
    for c in ("NLD", "CHE"):
        temp, frost = [], []
        for y in range(1990, 2020):
            a = np.load(ROOT / f"s10/{c}/tas-{y}.npy", mmap_mode="r")
            b = np.load(ROOT / f"s10/{c}/tasmin-{y}.npy", mmap_mode="r")
            temp.append(np.concatenate([(a[i:i + 5000] / 10 - 273.15).mean(1) for i in range(0, len(a), 5000)]))
            # Values are stored in tenths of a kelvin.
            frost.append(np.concatenate([(b[i:i + 5000] < 2731.5).sum(1) for i in range(0, len(b), 5000)]).astype(float))
        for name, v in [("annual temperature", np.stack(temp, 1)), ("frost days", np.stack(frost, 1))]:
            less = np.delete(v, FAULT, 1)
            t, u = np.arange(30.0), np.delete(np.arange(30.0), FAULT)
            for stat, p, q in [("SD", v.std(1, ddof=1), less.std(1, ddof=1)), ("mean", v.mean(1), less.mean(1)),
                               ("trend per decade", 10 * np.polyfit(t, v.T, 1)[0], 10 * np.polyfit(u, less.T, 1)[0])]:
                rows.append(dict(country=c, measure=name, statistic=stat, pixels=len(v), median=np.median(p), p5=np.quantile(p, 0.05), p95=np.quantile(p, 0.95),
                                 median_without_2016=np.median(q), p5_without_2016=np.quantile(q, 0.05), p95_without_2016=np.quantile(q, 0.95),
                                 rank_correlation=pd.Series(p).corr(pd.Series(q), method="spearman")))
    save("impact-maps", rows)


def main():
    f = np.load(CACHE / "stations.npz")
    z = {k: f[k] for k in f.files if k not in ("station", "products", "years")}
    stations(z)
    neighbours(z)
    verdicts(z)
    maps()


if __name__ == "__main__":
    main()
