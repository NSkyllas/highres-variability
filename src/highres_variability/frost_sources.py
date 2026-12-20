"""Compare frost timing and counts on the same station-years across three sources."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .attribution import files, sample, windows
from .frost import last_frost
from .process import land, stations
from .validate import paired


def station_years(year, mask):
    paths = files(year, "MN2T")[:12]  # Only January through June can determine this date.
    if not all(p.is_file() for p in paths):
        return
    dates = pd.date_range(f"{year}-01-01", f"{year}-06-30")
    sites = stations(year)
    obs, chelsa = next((a, b) for v, a, b in paired(year) if v == "tasmin")
    obs, chelsa = obs[:len(dates)], chelsa[:len(dates)]
    for start, grid in windows(year, "tasmin", paths):
        if len(grid) != len(dates):
            raise ValueError(f"Incomplete January–June coverage in {year}")
        for method in ("nearest", "linear"):
            era = sample(grid, sites, method)
            sources = {"knmi": obs, "era": era, "chelsa": chelsa}
            valid = mask[sites.r, sites.c]
            values = {}
            for k, x in sources.items():
                values[k], ok = last_frost(x, dates)
                valid &= ok
                values[k+"_count"] = (x[dates.month <= 6] < 0).sum(axis=0)
            for i in np.flatnonzero(valid):
                yield dict(station=sites.station.iloc[i], year=year, method=method,
                           start_utc=start, **{k: val[i] for k, val in values.items()})


def summary(table, minimum=20):
    records = []
    for (start, method, site), group in table.groupby(["start_utc", "method", "station"]):
        g = group.dropna(subset=["knmi", "era", "chelsa"])
        if len(g) < minimum:
            continue
        row = dict(start_utc=start, method=method, station=site,
                   complete=len(group), paired_dates=len(g), knmi_sd=g.knmi.std())
        for source in ("era", "chelsa"):
            diff = g[source] - g.knmi
            row.update({source+"_bias": diff.mean(), source+"_sd": g[source].std(),
                        source+"_rmse": np.sqrt((diff**2).mean()),
                        source+"_date_r": g[source].corr(g.knmi),
                        source+"_count_r": g[source+"_count"].corr(g.knmi_count),
                        source+"_missed": (group[source].isna() & group.knmi.notna()).sum()})
        records.append(row)
    return pd.DataFrame(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--complete-panel", type=int, nargs=2, metavar=("START", "END"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--years", type=int, nargs="+")
    args = parser.parse_args()
    years = sorted(set(args.years or range(1990, 2020)))
    minimum = 20
    folder = Path("results/era5/minimum")
    if args.complete_panel:
        start, end = args.complete_panel
        if not 1990 <= start < end <= 2019:
            parser.error("Choose at least two consecutive years in the baseline")
        years = range(start, end+1)
        minimum = len(years)
        folder = Path(f"results/era5/panel-{start}-{end}")
    folder = args.output or folder
    folder.mkdir(exist_ok=True, parents=True)
    mask = land()
    table = pd.DataFrame(r for y in years for r in station_years(y, mask))
    table.to_csv(folder/"frost_years.csv", index=False)
    results = summary(table, minimum)
    if results.empty:
        raise SystemExit(f"No station with {minimum} matched years")
    results.to_csv(folder/"frost_stations.csv", index=False, float_format="%.5f")
    print(results.groupby(["method", "start_utc"]).median().T.round(3))
