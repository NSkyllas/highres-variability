"""Seasonal occurrence, conditional timing, station audit and spatial checks."""

import h5py
import netCDF4 as nc
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from .thirteen import RULES, WINDOW, CACHE, OUT, BOUNDS, save, scan, aggregate
from .thirteen_maps import CHECK
from .product_scores import SITES, NAMES
from .ten import CACHE as OLD, FIELDS


def windows():
    rows = []
    audit = []
    baseline = np.load(OLD / "station-years.npy", mmap_mode="r")
    with nc.Dataset(CACHE / "stations-summary.nc") as ds, h5py.File(CACHE / "stations.h5") as f:
        assert list(ds["station"][:]) == list(np.repeat(SITES.station, 6))
        for k, (v, *_) in RULES.items():
            a = ds[k][:].filled(np.nan)
            data = np.load(CACHE / f"{v}.npy", mmap_mode="r")
            off = f[k]["offset"][:]
            for i in range(0, len(data), 64):
                x = data[i : i + 64]
                e, o = scan(x, k)
                j = i + len(x)
                original = f[k]["events"][off[i] : off[j]]
                np.testing.assert_equal(off[i : j + 1] - off[i], o)
                for field in e.dtype.names:
                    if field != "flags":
                        np.testing.assert_equal(e[field], original[field])
                np.testing.assert_equal(e["flags"], original["flags"] & 3)
                np.testing.assert_equal(a[i:j], aggregate(x, e, o))
            a = a.reshape(len(SITES), 6, len(WINDOW), 30, -1)
            for w, name in enumerate(WINDOW):
                t = a[:, :, w]
                if w < 6 and k in CHECK:
                    prev = baseline[:, :, FIELDS.index((name, CHECK[k]))]
                    mask = np.isfinite(prev)
                    np.testing.assert_equal(t[:, :, :, 9][mask], prev[mask])
                    audit.append(dict(event=k, window=name, checked=mask.sum()))
                for s, site in SITES.iterrows():
                    ok = np.isfinite(t[s, :, :, 2]).all(0)
                    if ok.sum() < 20:
                        continue
                    p = t[s][:, ok]
                    yes = p[:, :, 2] > 0
                    shift = (
                        BOUNDS[0, ok, 0] - BOUNDS[2, ok, 0]
                        if name == "jan_jun"
                        else np.zeros(ok.sum())
                    )
                    for j, product in enumerate(NAMES):
                        both = yes[0] & yes[j]
                        r = dict(
                            country=site.country,
                            station=site.station,
                            window=name,
                            event=k,
                            product=product,
                            years=ok.sum(),
                            occurrence=yes[j].mean(),
                            miss=(yes[0] & ~yes[j]).sum(),
                            false_alarm=(~yes[0] & yes[j]).sum(),
                            observed=yes[0].sum(),
                            joint=both.sum(),
                            starts=p[j, :, 1].mean(),
                            exposed=p[j, :, 2].mean(),
                            sd_exposed=p[j, :, 2].std(ddof=1),
                        )
                        for z, field in [(7, "first"), (8, "last")]:
                            dates = p[j, :, z] + shift
                            if yes[j].any():
                                r[field + "_median"] = np.nanmedian(dates)
                            if both.any():
                                r[field + "_mae"] = abs(p[j, both, z] - p[0, both, z]).mean()
                        if name == "jan_jun" and k == "frost":
                            r["after_apr15"] = np.mean(p[j, :, 8] + shift > 45)
                        rows.append(r)
    save("station-audit", audit)
    frame = pd.DataFrame(rows)
    frame.to_csv(CACHE / "site-windows.csv.gz", index=False, float_format="%.6g")
    g = frame.groupby(["country", "window", "event", "product"])
    t = g.mean(numeric_only=True)
    t["sites"] = g.size()
    for col in ["miss", "false_alarm", "observed", "joint", "years"]:
        t[col] = g[col].sum()
    t["timing_sites"] = g.last_mae.count()
    save("windows", t.reset_index())


def spatial():
    s = pd.read_csv(OUT / "site-scores.csv")
    rows = []
    for (c, k), g in s.query('product=="CHELSA"').groupby(["country", "event"]):
        for feature in ["height", "sd5"]:
            for score in ["detection", "active_mae", "onset_0"]:
                t = g[[feature, score]].dropna()
                if len(t) >= 10 and t.nunique().min() > 1:
                    rows.append(
                        dict(
                            country=c,
                            event=k,
                            variable=feature,
                            score=score,
                            sites=len(t),
                            rho=spearmanr(t[feature], t[score]).statistic,
                        )
                    )
    save("terrain", rows)
    g = s.groupby(["country", "band", "event", "product"])
    save(
        "bands",
        g.agg(
            sites=("station", "size"),
            supported=("detection", "count"),
            detection=("detection", "mean"),
            onset_0=("onset_0", "mean"),
            duration_mae=("active_mae", "mean"),
        ).reset_index(),
    )
    a = pd.read_csv(OUT / "site-distributions.csv")
    rows = []
    for (c, k), t in a.groupby(["country", "event"]):
        for field in [
            "per_year",
            "mean_days",
            "p90_days",
            "p90_gap",
            "p90_severity",
            "pct14_given7",
        ]:
            u = t.pivot(index="station", columns="product", values=field)
            span = u.drop(columns="Station").dropna().apply(np.ptp, axis=1)
            for product in NAMES[1:]:
                d = (u[product] - u.Station).dropna()
                if len(d):
                    rows.append(
                        dict(
                            country=c,
                            event=k,
                            metric=field,
                            product=product,
                            sites=len(d),
                            bias=d.mean(),
                            mae=d.abs().mean(),
                            rmse=np.sqrt((d * d).mean()),
                            spread=span.mean(),
                            spread_sites=len(span),
                        )
                    )
    save("errors", rows)


if __name__ == "__main__":
    windows()
    spatial()
