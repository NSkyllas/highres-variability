"""Publish station support before calculating paired climate scores."""

from itertools import combinations
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rasterio.transform import array_bounds

from .coast import coast_distance
from .gauges import DATES, locations, observed, quarters
from .process import TRANSFORM, land, stations

OUT = Path("results/session-3")
YEARS = range(1990, 2020)


def distance(a, b):
    x, y = np.radians([a.lat, b.lat])
    h = (
        np.sin((x - y) / 2) ** 2
        + np.cos(x) * np.cos(y) * np.sin(np.radians(a.lon - b.lon) / 2) ** 2
    )
    return 12742 * np.arcsin(np.sqrt(h))


def cell(x):
    # Nearest quarter degree. Exact ties go to the smaller coordinate.
    return np.ceil(4 * x - 0.5) / 4


def metadata(sites):
    s = sites.copy()
    s["coast_km"] = coast_distance(s)
    s["cell"] = [f"{x:.2f}_{y:.2f}" for x, y in zip(cell(s.lon), cell(s.lat))]
    s["edge_km"] = np.minimum(
        (0.125 - abs(s.lon - cell(s.lon))) * 111 * np.cos(np.radians(s.lat)),
        (0.125 - abs(s.lat - cell(s.lat))) * 111,
    )
    return s


def gauge_days(rd, offset=1):
    return rd.reindex(DATES + pd.Timedelta(days=offset)).set_axis(DATES)


def support(table, sites, network, metric):
    counts = table.notna().sum()
    eligible = sites.loc[counts.index[counts >= 20]]
    rows = []
    for a, b in combinations(eligible.itertuples(), 2):
        same = a.cell == b.cell
        km = distance(a, b)
        if not same and (network == "gauge" or km > 50):
            continue
        years = table.index[table[a.Index].notna() & table[b.Index].notna()]
        if len(years) < 20:
            continue
        rows.append(
            dict(
                network=network,
                metric=metric,
                a=a.Index,
                b=b.Index,
                cell_a=a.cell,
                cell_b=b.cell,
                same=same,
                km=km,
                coastal_sites=int(a.coast_km <= 20) + int(b.coast_km <= 20),
                edge_km=min(a.edge_km, b.edge_km),
                n=len(years),
                years=" ".join(map(str, years)),
            )
        )
    return rows


def inventory():
    rd = observed()
    coords = locations()
    missing = rd.columns.difference(coords.index)
    print("Gauges without coordinates", list(missing))
    gauges = metadata(coords.loc[coords.index.intersection(rd.columns)])
    days = gauge_days(rd[gauges.index])
    counts = days.groupby(days.index.year).count()
    full = counts.eq(pd.Series(DATES.year).value_counts().sort_index(), axis=0)
    names = {}
    for _, path in quarters():
        with path.open() as stream:
            for line in stream:
                if not line.startswith("#"):
                    break
                m = re.match(r"#\s+(\d+)\s+(.+)", line)
                if m:
                    names.setdefault(int(m[1]), set()).add(m[2].strip())
    gauges["header_names"] = [" | ".join(sorted(names[i])) for i in gauges.index]
    gauges["complete"] = full.sum()
    gauges["first_obs"] = days.apply(pd.Series.first_valid_index)
    gauges["last_obs"] = days.apply(pd.Series.last_valid_index)
    gauges.to_csv(OUT / "gauges.csv", float_format="%.7f")
    keep = gauges.index[gauges.land]
    pairs = support(full[keep].where(full[keep]), gauges, "gauge", "rain_dry")
    auto = metadata(stations(2019).set_index("station"))
    history = pd.concat([stations(y).assign(year=y) for y in YEARS])
    auto["locations_in_headers"] = (
        history.drop_duplicates(["station", "lon", "lat"]).groupby("station").size()
    )
    auto["land"] = land()[auto.r, auto.c]
    auto = auto.loc[auto.land].copy()
    a = pd.read_csv("results/session-2/annual.csv")
    f = (
        pd.read_csv("results/era5/earthhub/frost_years.csv")
        .query("method=='linear' and start_utc==0")
        .copy()
    )
    f["metric"] = "last"
    f["knmi"] = f.knmi.where(f.chelsa.notna() & f.era.notna())
    climate = []
    for k in ("temp", "frost", "last", "rain", "dry"):
        v = (
            (f if k == "last" else a)
            .query("metric==@k")
            .pivot(index="year", columns="station", values="knmi")
        )
        auto[k] = v.count()
        for attr, fun in [
            ("first", pd.Series.first_valid_index),
            ("last", pd.Series.last_valid_index),
        ]:
            auto[k + "_" + attr] = v.apply(fun)
        pairs.extend(support(v, auto, "auto", k))
        if k in ("temp", "rain"):
            climate.append(v.mean().rename(k + "_mean"))
    auto = auto.join(pd.concat(climate, axis=1))
    # Select before spatial scoring. Balance coast and inland, then maximise
    # coverage of geography and observed climate within each stratum.
    selected = []
    pool = auto[auto[["frost", "temp", "rain", "dry", "last"]].min(axis=1) >= 20]
    traits = pool[["lon", "lat", "temp_mean", "rain_mean"]]
    scaled = (traits - traits.mean()) / traits.std()
    for coast in (True, False):
        group = scaled[(pool.coast_km <= 20) == coast]
        chosen = [group.pow(2).sum(axis=1).idxmin()]
        while len(chosen) < min(6, len(group)):
            gaps = [group.sub(group.loc[i]).pow(2).sum(axis=1) for i in chosen]
            chosen.append(pd.concat(gaps, axis=1).min(axis=1).idxmax())
        selected.extend(chosen)
    pool.loc[selected].to_csv(OUT / "pilot.csv", float_format="%.6f")
    auto.to_csv(OUT / "automatic.csv", float_format="%.6f")
    p = pd.DataFrame(pairs)
    p.to_csv(OUT / "pairs.csv", index=False, float_format="%.6f")
    rows = []
    for (net, metric), g in p.groupby(["network", "metric"]):
        for label, h in [("same", g[g.same])] + [
            (str(d), g[g.km <= d]) for d in (5, 10, 15, 20, 25, 30, 40, 50)
        ]:
            rows.append(
                dict(
                    network=net,
                    metric=metric,
                    limit=label,
                    pairs=len(h),
                    stations=len(set(h.a) | set(h.b)),
                    cells=len(set(h.cell_a) | set(h.cell_b)),
                )
            )
    pd.DataFrame(rows).to_csv(OUT / "support.csv", index=False)
    return auto, gauges.loc[keep], p


def plot(auto, gauges, pairs):
    fig, axes = plt.subplots(1, 2, figsize=(11, 6), facecolor="white")
    mask = land()
    w, s, e, n = array_bounds(*mask.shape, TRANSFORM)
    for ax, sites, net, title in zip(
        axes,
        [auto[auto.frost >= 20], gauges[gauges.complete >= 20]],
        ["auto", "gauge"],
        ["Frost counts", "Manual precipitation"],
    ):
        ax.imshow(
            np.where(mask, 1, np.nan),
            extent=(w, e, s, n),
            cmap="Greys",
            vmin=0,
            vmax=6,
            interpolation="nearest",
        )
        ax.set_aspect(1 / np.cos(np.radians(52)))
        ax.set_xticks(np.arange(3.125, 7.6, 0.25), labels=[])
        ax.set_yticks(np.arange(50.625, 54, 0.25), labels=[])
        ax.set(xlim=(3.2, 7.35), ylim=(50.7, 53.62))
        ax.grid(color="#ccd7d7", lw=0.55)
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
        g = pairs[(pairs.network == net) & pairs.same]
        for r in g.itertuples():
            z = sites.loc[[r.a, r.b]]
            ax.plot(z.lon, z.lat, color="#c35229", lw=0.85, zorder=3)
        ax.scatter(sites.lon, sites.lat, s=12 if net == "gauge" else 28, color="#08645f", zorder=4)
        ax.set_title(
            f"{title}\n{len(sites)} sites   /   {len(g)} same-cell pairs",
            weight="bold",
            color="#193645",
        )
    fig.text(
        0.5,
        0.015,
        "Nearest ERA5 cells  •  At least 20 complete years  •  Lines connect eligible sites within a cell",
        ha="center",
        color="#193645",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "network.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    plot(*inventory())
