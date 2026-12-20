"""Flagged temperature dates in space and matched omissions across all sources."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .attribution import aggregate, sample
from .earthhub import CACHE
from .frost import last_frost
from .network import OUT
from .precision import year_values
from .process import land, stations
from .temperature_audit import raw
from .validate import paired


def inspect():
    ranges = pd.read_csv("results/session-2/range_check.csv")
    flags = pd.read_csv("results/session-2/flagged_days.csv")
    dates = pd.to_datetime(sorted(set(ranges[ranges.inverted_cells > 0].date) | set(flags.date)))
    mask = land()
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    by_year = {}
    counts = []
    for year, ax in zip(sorted(set(dates.year)), axes):
        local = dates[dates.year == year]
        by_year[year] = local
        total = np.zeros(mask.shape, dtype=int)
        sites = stations(year)
        for day in local:
            lo, mean, hi = [raw(k, day).astype(float) for k in ("tasmin", "tas", "tasmax")]
            inverse = (hi < lo) & mask
            problems = inverse | (((mean > hi) | (mean < lo)) & mask)
            total += problems
            counts.append(
                dict(
                    date=day.date(),
                    inverted=inverse.sum(),
                    outside_or_inverted=problems.sum(),
                    stations_inverted=inverse[sites.r, sites.c].sum(),
                    min_range=((hi - lo)[mask] / 10).min(),
                )
            )
        ax.imshow(np.where(mask, total, np.nan), cmap="YlOrRd", vmin=0, vmax=7, aspect=1.62)
        ax.set_title(f"{year}   /   {len(local)} date" + ("s" if len(local) != 1 else ""))
        ax.set_axis_off()
    fig.subplots_adjust(bottom=0.22, wspace=0.04)
    fig.colorbar(
        axes[0].images[0],
        cax=fig.add_axes([0.28, 0.12, 0.44, 0.035]),
        orientation="horizontal",
        label="Dates with inconsistent extrema or mean",
    )
    fig.savefig(OUT / "flags.png", dpi=170)
    plt.close(fig)
    pd.DataFrame(counts).to_csv(OUT / "flags.csv", index=False)
    return by_year


def run():
    data = pd.read_csv(OUT / "contrasts.csv")
    data = data[data.metric.isin(["frost", "last"])].copy()
    for year, flagged in inspect().items():
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        keep = ~dates.isin(flagged)
        sites = stations(year)
        obs, chelsa = next((a, b) for k, a, b in paired(year) if k == "tasmin")
        daily = aggregate(year_values(CACHE / "windows", "MN2T", year), "tasmin")
        sources = dict(
            knmi=obs,
            chelsa=chelsa,
            linear=sample(daily, sites, "linear"),
            nearest=sample(daily, sites, "nearest"),
        )
        for name, a in sources.items():
            for k, values in [
                ("last", last_frost(a[keep], dates[keep])[0]),
                ("frost", (a[keep] < 0).sum(axis=0)),
            ]:
                selected = (data.year == year) & (data.metric == k)
                v = pd.Series(values, index=sites.station)
                data.loc[selected, name] = data.loc[selected, "a"].map(v) - data.loc[
                    selected, "b"
                ].map(v)
    data[["a", "b", "year", "metric", "knmi", "nearest", "linear", "chelsa"]].to_csv(
        OUT / "flag_sensitivity.csv", index=False, float_format="%.8f"
    )


if __name__ == "__main__":
    run()
