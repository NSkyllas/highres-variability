"""Measure terrain representation by active stations in horizontal and vertical space."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from .coverage_score import sphere, networks
from .coverage_sites import OUT, CACHE, YEARS
from .memory import wait_for_ram


def supported(points, elev, sites, radius=25):
    xyz = sphere(points[:, 2], points[:, 3])
    stations = sphere(sites.lon, sites.lat)
    pairs = cKDTree(xyz).sparse_distance_matrix(
        cKDTree(stations), 2 * np.sin(radius / 12742), output_type="coo_matrix"
    )
    dz = abs(elev[pairs.row] - sites.height.to_numpy()[pairs.col])
    active = sites[list(map(str, YEARS))].to_numpy(bool).T
    nearest = np.full((30, len(points)), np.inf, dtype="f4")
    for year, ok in enumerate(active):
        use = ok[pairs.col] & np.isfinite(dz)
        np.minimum.at(nearest[year], pairs.row[use], dz[use])
    return nearest


def run():
    data = pd.read_csv(OUT / "sites.csv", dtype={"station": str})
    rows = []
    for code in ("NLD", "CHE", "AUT"):
        wait_for_ram(2048)
        with np.load(CACHE / f"{code}.npz") as f:
            points, elev = f["points"], f["elevation"]
        for label, s in networks(data, code):
            if label not in ("auto", "stable_auto"):
                continue
            for radius in (10, 25):
                z = supported(points, elev, s, radius)
                for limit in (100, 250, 500):
                    cover = z <= limit
                    if radius == 25 and limit == 250:
                        np.save(CACHE / f"{code}-{label}-joint.npy", cover.mean(0))
                    for band, mask in [
                        ("all", np.isfinite(elev)),
                        ("below500", elev < 500),
                        ("500to1000", (elev >= 500) & (elev < 1000)),
                        ("1000to1500", (elev >= 1000) & (elev < 1500)),
                        ("500to1500", (elev >= 500) & (elev < 1500)),
                        ("above1500", elev >= 1500),
                    ]:
                        if not mask.any():
                            continue
                        annual = cover[:, mask].mean(1)
                        rows.append(
                            dict(
                                country=code,
                                network=label,
                                band=band,
                                km=radius,
                                metres=limit,
                                land_km2=4 * mask.sum(),
                                pct=100 * annual.mean(),
                                worst=100 * annual.min(),
                                best=100 * annual.max(),
                                supported20=100 * (cover[:, mask].sum(0) >= 20).mean(),
                            )
                        )
    pd.DataFrame(rows).to_csv(OUT / "terrain.csv", index=False, float_format="%.5f")


if __name__ == "__main__":
    run()
