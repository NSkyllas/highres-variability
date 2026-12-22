"""Do the Dutch labels depend on the reference? Stations against the official KNMI maps."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from .exposure import DATA, VARIABLES, YEARS
from .grid_check import geometry
from .scale import xy
from .seventeen import RANK, daily, judge, measures, panel, save, subset
from .seventeen_archive import CACHE
from .sixteen import FLAGGED, stations, steady, values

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
    for (name, use), d in t[t["product"] != "EOBS"].groupby(["measure", "use"], sort=False):
        i, j = d.loc[d.error_station.idxmin()] if d.error_station.notna().any() else None, d.loc[d.error_map.idxmin()] if d.error_map.notna().any() else None
        if i is None or j is None or "untested" in (i.label_station, j.label_map):
            continue
        same = i.label_station == j.label_map
        rows.append(dict(measure=name, use=use, station_label=i.label_station, station_product=i["product"], map_label=j.label_map, map_product=j["product"],
                         label=i.label_station if same else "uncertain", steps=RANK[j.label_map] - RANK[i.label_station]))
    r = pd.DataFrame(rows)
    save("dutch-labels", r)
    print(r.to_string())
    c = t[(t["product"] == "CHELSA") & (t.use == "amount")]
    print(c.round(2).to_string())


if __name__ == "__main__":
    main()
