"""Re-read exceptional Dutch temperature grids with GDAL and screen the full record."""
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

from .download import ROOT, COL, ROW, WIDTH, HEIGHT, url
from .process import land
from .validate import paired

OUT = Path("results/session-2")


def raw(v, d):
    with np.load(ROOT/f"daily/{v}/{d.year}/{d.date()}.npz") as f:
        return f["raw"]


def check_remote(v, d):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="3",
                      GDAL_HTTP_TIMEOUT="45"):
        with rasterio.open("/vsicurl/"+url(v, d)) as src:
            other = src.read(1, window=Window(COL, ROW, WIDTH, HEIGHT))
    np.testing.assert_array_equal(raw(v, d), other)


def run():
    mask = land()
    rows = []
    for year in range(1990, 2020):
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        for v, obs, c in paired(year):
            if v not in ("tasmin", "tasmax"):
                continue
            delta = np.nanmedian(c-obs, axis=1)
            for i in np.flatnonzero(abs(delta) > 10):
                day = dates[i]
                check_remote(v, day)
                lo, avg, hi = [raw(k, day)[mask] for k in ("tasmin", "tas", "tasmax")]
                rows.append(dict(date=day.date(), variable=v, stations=np.isfinite(obs[i]).sum(),
                                 knmi_median=np.nanmedian(obs[i]), chelsa_median=np.nanmedian(c[i, np.isfinite(obs[i])]),
                                 median_bias=delta[i], max_below_min=(hi < lo).sum(),
                                 mean_outside=((avg < lo) | (avg > hi)).sum(),
                                 gdal_matches=True, source=url(v, day)))
                print(day, v, delta[i], flush=True)
    pd.DataFrame(rows).to_csv(OUT/"flagged_days.csv", index=False, float_format="%.4f")




def consistency():
    mask = land()
    rows = []
    for day in pd.date_range("1990-01-01", "2019-12-31"):
        lo, hi = [raw(k, day)[mask] for k in ("tasmin", "tasmax")]
        rows.append(dict(date=day.date(), inverted_cells=(hi < lo).sum(),
                         minimum_range_c=(hi.astype(float)-lo).min()/10))
    pd.DataFrame(rows).to_csv(OUT/"range_check.csv", index=False)


def sensitivity():
    from .session_two import summarise

    annual = pd.read_csv(OUT/"annual.csv")
    sites = pd.read_csv(OUT/"stations.csv")[["metric", "station"]]
    eligible = annual.merge(sites, on=["metric", "station"], validate="many_to_one")
    # Diagnostic only. Apply the same one-day omission to all three sources.
    from .attribution import aggregate, sample
    from .earthhub import CACHE
    from .precision import year_values
    from .process import stations

    frame = eligible[eligible.metric == "cold"].copy()
    year = 2007
    locations = stations(year)
    obs, c = next((a, b) for v, a, b in paired(year) if v == "tasmin")
    era = sample(aggregate(year_values(CACHE/"windows", "MN2T", year), "tasmin"),
                 locations, "linear")
    keep = pd.date_range("2007-01-01", "2007-12-31") != pd.Timestamp("2007-03-09")
    selected = (frame.year == year) & frame[["knmi", "era5", "chelsa"]].notna().all(axis=1)
    for name, x in zip(["knmi", "era5", "chelsa"], [obs, era, c]):
        values = pd.Series(x[keep].min(axis=0), index=locations.station)
        frame.loc[selected, name] = frame.loc[selected, "station"].map(values)
    _, single = summarise(frame)
    single.to_csv(OUT/"without_march9.csv", index=False, float_format="%.8f")
    _, alternate = summarise(eligible[eligible.year != 2007], minimum=19)
    alternate.to_csv(OUT/"without_2007.csv", index=False, float_format="%.8f")
    flagged = pd.read_csv(OUT/"flagged_days.csv")[["date", "variable"]]
    errors = pd.read_csv(OUT/"daily_windows.csv")
    clean = errors.merge(flagged, on=["date", "variable"], how="left", indicator=True)
    clean = clean[clean._merge == "left_only"].copy()
    clean["month"] = clean.date.str[:7]
    summary = clean.groupby(["month", "variable", "start"]).mae.mean().unstack()
    summary["best"] = summary.idxmin(axis=1)
    summary.to_csv(OUT/"windows_without_flags.csv", float_format="%.8f")


if __name__ == "__main__":
    run()
    sensitivity()
    consistency()
