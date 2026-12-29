"""Bioclim side check (docs/bioclim-protocol.md, not scored): the official CHELSA V2.1 (1981-2010) and
WorldClim 2.1 (1970-2000, 2.5 arc-minutes) bioclimatic layers against our CHELSA averages for 1990-2019
and against the stations, at the station points. Periods differ, so the comparison is descriptive.

Official CHELSA layers are read remotely (cloud-optimised GeoTIFFs, scale and offset from the file).
Both official products store BIO4 as 100 x the SD of monthly means in degC; it is divided by 100 here.
Writes results/iteration-2/bioclim-side-check.csv.

Run from the repository root: python -m src.highres_variability.bioclim_side
"""
import os

import numpy as np
import pandas as pd
import rasterio

from . import core
from .bioclim import NAMES
from .download import ROOT
from .sixteen import ALL, stations

OUT = "results/iteration-2/bioclim-side-check.csv"
CHELSA = "/vsicurl/https://os.zhdk.cloud.switch.ch/chelsav2/GLOBAL/climatologies/1981-2010/bio/CHELSA_{b}_1981-2010_V.2.1.tif"
WORLDCLIM = "/vsizip/" + str(ROOT / "worldclim/wc2.1_2.5m_bio.zip") + "/wc2.1_2.5m_{b}.tif"
RAIN = {"bio12", "bio13", "bio14", "bio16", "bio17", "bio18", "bio19"}
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")


def sample(path, points):
    with rasterio.open(path) as d:
        v = np.array([p[0] for p in d.sample(points)], float)
        if d.nodata is not None:
            v[v == d.nodata] = np.nan
        return v * d.scales[0] + d.offsets[0]


def main():
    s = stations()
    rows = []
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        pts = list(zip(g.lon, g.lat))
        with np.load(core.KEEP / f"bioclim-{c}.npz") as f:
            av = f["averages"]  # site x source x 19, sources Station, CHELSA, ...
        for i, b in enumerate(NAMES):
            off = {"CHELSA V2.1 1981-2010": sample(CHELSA.format(b=b), pts),
                   "WorldClim 2.1 1970-2000": sample(WORLDCLIM.format(b=b.replace("bio", "bio_")), pts)}
            for name in off:
                if b == "bio4":
                    off[name] = off[name] / 100
            st, ours = av[:, 0, i], av[:, 1, i]
            for name, v in off.items():
                ok = np.isfinite(v) & np.isfinite(ours) & np.isfinite(st)
                row = dict(region=c, variable=b, official=name, stations=ok.sum(), official_median=np.median(v[ok]), ours_median=np.median(ours[ok]),
                           station_median=np.median(st[ok]), official_minus_ours=np.median(v[ok] - ours[ok]),
                           official_minus_station=np.median(v[ok] - st[ok]), ours_minus_station=np.median(ours[ok] - st[ok]))
                if b in RAIN:
                    row["official_over_ours"] = np.median(v[ok] / ours[ok])
                rows.append(row)
        print(c, "done", flush=True)
    pd.DataFrame(rows).to_csv(OUT, index=False, float_format="%.4g")


if __name__ == "__main__":
    main()
