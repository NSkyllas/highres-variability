"""Explore coastal exposure and distinguish temporal from spatial agreement."""
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from shapely.affinity import scale

from .download import ROOT
from .process import stations, land


def coast_distance(stations):
    geometry = shapely.from_geojson((ROOT/"coastline.json").read_text())
    lines = shapely.clip_by_rect(geometry, 0, 48, 11, 57)
    # Local cylindrical approximation centred on 52°N.
    x = 111.32*np.cos(np.deg2rad(52))
    shore = scale(lines, xfact=x, yfact=111.2, origin=(0, 0))
    return shapely.distance(shapely.points(stations.lon*x, stations.lat*111.2), shore)


def compare(folder):
    table = pd.read_csv(folder/"stations.csv")
    sites = stations(2019)
    sites["land"] = land()[sites.r, sites.c]
    sites["km"] = coast_distance(sites)
    sites[["station", "name", "land", "km"]].to_csv(folder/"coast_distance.csv",
                                                    index=False, float_format="%.3f")
    selected = table[table.land].merge(sites[["station", "km"]], on="station")
    records = []
    for metric, group in selected.groupby("metric"):
        for cutoff in (10, 20, 30):
            for coastal, g in group.groupby(group.km <= cutoff):
                records.append(dict(metric=metric, threshold_km=cutoff,
                                    region="coastal" if coastal else "inland", stations=len(g),
                                    bias=g.bias.median(), mae=g.mae.median(),
                                    sd_ratio=g.sd_ratio.median()))
    out = pd.DataFrame(records)
    out.to_csv(folder/"coast.csv", index=False, float_format="%.5f")
    print(out[(out.threshold_km == 20) & out.metric.isin(["tasmin", "frost", "rain", "dry"])])
    spatial = selected.groupby("metric").apply(
        lambda g: g.observed.corr(g.modelled, method="spearman"))
    spatial.rename("spatial_spearman").to_csv(folder/"spatial.csv", float_format="%.5f")
    print(spatial.round(2))


if __name__ == "__main__":
    compare(Path("results/1990-2019"))
