"""What does a 1 km grid change by itself? Dutch stations, the main reference, beside the official KNMI maps."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from .exposure import DATA, VARIABLES, YEARS
from .grid_check import geometry
from .scale import xy
from .seventeen import CI, RANK, amount_rows, daily, judge, measures, panel, save, subset
from .seventeen_archive import CACHE
from .sixteen import FLAGGED, draws, stations, statistic, steady, values

C = "NLD"
ORDER = ["tas", "tasmin", "tasmax", "pr"]


def at_stations(g):
    """Daily map values at the CHELSA cell nearest to each station: station x variable x day."""
    assert list(VARIABLES) == ORDER
    distance, cell = cKDTree(geometry()[1]).query(np.asarray(xy(g.lon, g.lat)))
    x = np.stack([np.concatenate([np.load(DATA / f"knmi-{v}-{y}.npy", mmap_mode="r")[:, cell] for y in YEARS]).T for v in ORDER], 1)
    x[distance > 3] = np.nan
    return x


def map_panel(s):
    """The Session 17 panel with the map in place of the station, on the same days."""
    path = CACHE / "yearly-NLD-map.npz"
    if not path.exists():
        x, m = daily(C, s), at_stations(s[s.country == C])
        x[:, 0] = np.where(np.isfinite(x[:, 0]), m, np.nan)
        np.savez_compressed(path, **values(x))
    with np.load(path) as f:
        return {k: f[k].astype(float) for k in f.files}


def scored(z, s):
    """Labels with the same two sensitivity checks as Part A."""
    g, rows = s[s.country == C].reset_index(drop=True), []
    keep = g.station.isin(steady(s)[C]).to_numpy()
    for name in measures(C):
        t = [pd.DataFrame(judge(q, name, g, C)) for q in (z, subset(z, FLAGGED), subset(z, keep=keep))]
        m = t[0]
        for q in t[1:]:
            m.loc[(t[0].label == "use") & ~q.label.isin(["use", "untested"]), "label"] = "use with care"
        rows.append(m)
    return pd.concat(rows)


def main():
    s = stations()
    a, b = panel(C, s), map_panel(s)
    key = ["measure", "use", "product"]
    p, q = [scored(z, s).set_index(key) for z in (a, b)]
    old = pd.read_csv("results/session-17/scores.csv").query("region==@C and use!='similar places'").set_index(key)
    assert (p.label == old.label.reindex(p.index)).all(), "station labels must reproduce Part A"
    f = ["label", "observed", "bias", "error", "alternative", "skill", "r"]
    t = p[["stations", *f]].join(q[["stations", *f]], lsuffix="_station", rsuffix="_map").reset_index()
    save("dutch-references", t)
    rows = []
    for (name, use), d in t[(t["product"] != "EOBS") & (t.use != "amount")].groupby(["measure", "use"], sort=False):
        i, j = d.loc[d.error_station.idxmin()] if d.error_station.notna().any() else None, d.loc[d.error_map.idxmin()] if d.error_map.notna().any() else None
        if i is None or j is None or "untested" in (i.label_station, j.label_map):
            continue
        rows.append(dict(measure=name, use=use, station_label=i.label_station, station_product=i["product"], map_label=j.label_map, map_product=j["product"],
                         steps=RANK[j.label_map] - RANK[i.label_station]))
    r = pd.DataFrame(rows)
    save("dutch-labels", r)
    g, rows = s[s.country == C].reset_index(drop=True), []
    for name in measures(C):
        u, v = [pd.DataFrame(amount_rows(z, name, g, C)).query("product!='EOBS'") for z in (a, b)]
        u, v = u.loc[u.error.idxmin()], v.loc[v.error.idxmin()]
        rows.append({"measure": name, **{f"{k}_{label}": q.get(k, np.nan) for label, q in (("station", u), ("map", v)) for k in ("product", "error", "ratio", "size", "guess_error", "better")}})
    m = pd.DataFrame(rows)
    save("dutch-amount", m)
    print(m.round(2).to_string())
    print("same size", (m.size_station == m.size_map).sum(), "same answer to the guess", (m.better_station == m.better_map).sum(), "of", len(m), "| pattern and years", (r.steps == 0).sum(), "of", len(r))
    print(r.to_string())
    save("dutch-gridding", gridding(a, b, s))
    print(pd.read_csv("results/session-17/dutch-gridding.csv").round(2).to_string())


def gridding(a, b, s):
    """Map minus station beside CHELSA and ERA5 minus station, at the same stations and years."""
    block, rows = s[s.country == C].block.to_numpy(), []
    for name in measures(C):
        u, v = statistic(a, name), statistic(b, name)
        k = np.isfinite(u).all(1) & np.isfinite(v).all(1)
        o, w = u[k, 0], draws(block[k])
        w = w[w.sum(1) > 0]
        g, c, e = v[k, 0] - o, u[k, 1] - o, u[k, 2] - o
        lo, hi = np.quantile((w @ g) / w.sum(1), CI)
        half = np.ptp(np.quantile((w @ o) / w.sum(1), CI)) / 2
        judged = abs(c.mean()) > half and np.sign(g.mean()) == np.sign(c.mean())
        rows.append(dict(measure=name, stations=k.sum(), station=o.mean(), map_minus_station=g.mean(), low=lo, high=hi, chelsa_minus_station=c.mean(), era5_minus_station=e.mean(), sampling=half,
                         share_percent=100 * g.mean() / c.mean() if judged else np.nan))
    return rows


if __name__ == "__main__":
    main()
