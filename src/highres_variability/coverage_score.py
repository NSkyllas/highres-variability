"""Network support on equal-area land samples, with temporally matched pairs."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from .coverage_sites import OUT, YEARS, CACHE
from .network import cell
from .memory import wait_for_ram


def sphere(lon, lat):
    x, y = np.deg2rad(lon), np.deg2rad(lat)
    return np.column_stack([np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)])


def km(chord):
    return 12742 * np.arcsin(np.minimum(chord / 2, 1))


def networks(d, code):
    s = d[(d.country == code) & (d.years >= 20)]
    auto = s[s.network == "auto"]
    yield "auto", auto
    if code == "AUT":
        yield "stable_auto", auto[auto.segments == 1]
    rain = s[s.network != "auto"]
    if code == "CHE":
        rain = rain.sort_values(["years", "network"], ascending=[False, True]).drop_duplicates(
            "station"
        )
    if code == "NLD":
        yield "manual", rain[rain.network == "manual"]
    yield "rain", rain


def pair_counts(s, active, xyz):
    a, b = np.triu_indices(len(s), 1)
    dist = km(np.linalg.norm(xyz[a] - xyz[b], axis=1))
    cells = cell(s.lat.to_numpy()) * 1000 + cell(s.lon.to_numpy())
    overlap = active.astype(int).T @ active.astype(int)
    use = (overlap[a, b] >= 20) & (dist >= 0.1)
    same = cells[a] == cells[b]
    return dict(
        pairs10=int((use & (dist <= 10)).sum()),
        pairs25=int((use & (dist <= 25)).sum()),
        same_cell=int((use & same).sum()),
        cells_with_pairs=len(np.unique(cells[a[use & same]])),
        colocated=int((dist < 0.1).sum()),
    )


def score(code, network, s, points, elevation):
    active = s[list(map(str, YEARS))].to_numpy(bool).T
    xyz = sphere(s.lon, s.lat)
    land = sphere(points[:, 2], points[:, 3])
    nearest = km(cKDTree(xyz).query(xyz, k=2)[0][:, 1])
    summary = dict(
        country=code,
        network=network,
        sites=len(s),
        full30=int((s.years == 30).sum()),
        area_km2=4 * len(points),
        sites_per_10000=2500 * len(s) / len(points),
        nn50=np.median(nearest),
        nn90=np.percentile(nearest, 90),
        **pair_counts(s, active, xyz),
    )
    distances = []
    mismatches = []
    annual = []
    for y, ok in zip(YEARS, active, strict=True):
        if not ok.any():
            raise ValueError((code, network, y))
        tree = cKDTree(xyz[ok])
        dd, ix = tree.query(land)
        dist = km(dd)
        distances.append(dist)
        delta = abs(elevation - s.height.to_numpy()[ok][ix])
        mismatches.append(delta)
        annual.append(
            dict(
                country=code,
                network=network,
                year=y,
                sites=ok.sum(),
                median=np.median(dist),
                p90=np.percentile(dist, 90),
                p95=np.percentile(dist, 95),
                within10=100 * np.mean(dist <= 10),
            )
        )
    dist = np.array(distances)
    delta = np.array(mismatches)

    def describe(mask):
        z = dist[:, mask]
        dz = delta[:, mask]
        return dict(
            median=np.median(z),
            p90=np.percentile(z, 90),
            p95=np.percentile(z, 95),
            within10=100 * np.mean(z <= 10),
            within25=100 * np.mean(z <= 25),
            height50=np.nanmedian(dz) if np.isfinite(dz).any() else np.nan,
            height90=np.nanpercentile(dz, 90) if np.isfinite(dz).any() else np.nan,
        )

    summary.update(describe(np.ones(len(points), bool)))
    strata = []
    for low, high in [(-1000, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 6000)]:
        mask = (elevation >= low) & (elevation < high)
        if mask.any():
            strata.append(
                dict(
                    country=code,
                    network=network,
                    lower=low,
                    upper=high,
                    area_km2=4 * mask.sum(),
                    sites=((s.height >= low) & (s.height < high)).sum(),
                    **describe(mask),
                )
            )
    np.savez(
        CACHE / f"{code}-{network}.npz",
        median=np.median(dist, 0),
        p90=np.percentile(dist, 90, axis=0),
    )
    return summary, annual, strata


def run():
    d = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    summaries = []
    years = []
    bands = []
    for code in ("NLD", "CHE", "AUT"):
        with np.load(CACHE / f"{code}.npz") as f:
            points, elevation = f["points"], f["elevation"]
        for name, s in networks(d, code):
            wait_for_ram(2048)
            row, annual, strata = score(code, name, s, points, elevation)
            summaries.append(row)
            years.extend(annual)
            bands.extend(strata)
    for name, rows in [("summary", summaries), ("annual", years), ("elevation", bands)]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.5f")


if __name__ == "__main__":
    run()
