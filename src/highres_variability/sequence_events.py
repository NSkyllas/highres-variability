"""Event classification and exposure diagnostics on common site-years."""

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from .sequences import OUT, SOURCES, YEARS, runs
from .download import ROOT
from .scale import interval, blocks, xy
from .process import stations


def run():
    with np.load(ROOT / "session5/panel.npz") as f:
        ids = f["station"]
        lo, t, p = [f[k] for k in ("tasmin", "tas", "pr")]
    sites = stations(2019).set_index("station").loc[ids]
    group = blocks(xy(sites.lon, sites.lat), 50)
    dates = pd.date_range("1990-01-01", "2019-12-31")
    counts = []

    def record(label, x):
        valid = np.isfinite(x).all(-1)
        valid &= valid.sum(0) >= 20
        events = x > 0
        o = events[:, :, 0]
        for j, source in enumerate(SOURCES):
            a = events[:, :, j]
            n = valid.sum(0)
            use = n >= 20
            obs = (valid & o).sum(0)[use] / n[use]
            pred = (valid & a).sum(0)[use] / n[use]
            rho = spearmanr(obs, pred).statistic if np.ptp(obs) * np.ptp(pred) > 0 else np.nan
            bias, _, _, low, high = interval(np.where(valid, a.astype(int) - o, np.nan), group)
            counts.append(
                dict(
                    test=label,
                    source=source,
                    sites=use.sum(),
                    years=valid.sum(),
                    observed=(valid & o).sum(),
                    predicted=(valid & a).sum(),
                    miss=(valid & o & ~a).sum(),
                    false_alarm=(valid & ~o & a).sum(),
                    rank_rho=rho,
                    bias=bias,
                    low=low,
                    high=high,
                )
            )

    for threshold in (0.1, 1, 5):
        seq = []
        for year in YEARS:
            ix = (dates.year == year) & (dates.month >= 4) & (dates.month <= 9)
            ok = np.isfinite(lo[ix] + t[ix] + p[ix]).all(0)
            longest = runs((lo[ix] >= 0) & (t[ix] > 5) & (p[ix] < threshold))[0]
            seq.append(np.where(ok, longest, np.nan))
        x = np.array(seq)
        for days in (7, 14, 21):
            record(f"run_{threshold}mm_{days}d", np.where(np.isfinite(x), x >= days, np.nan))
    for label in ("station_rain", "station_temperature"):
        seq = []
        for year in YEARS:
            ix = (dates.year == year) & (dates.month >= 4) & (dates.month <= 9)
            ok = np.isfinite(lo[ix] + t[ix] + p[ix]).all(0)
            thermal = (lo[ix] >= 0) & (t[ix] > 5)
            dry = p[ix] < 1
            if label == "station_rain":
                dry = dry[:, :, :1]
            else:
                thermal = thermal[:, :, :1]
            seq.append(np.where(ok, runs(thermal & dry)[0] >= 14, np.nan))
        record(label, np.array(seq))
    df = pd.read_csv(OUT / "years.csv")
    heat = df.query("metric=='heatwave' and period=='jja'").pivot(
        index="year", columns="station", values=list(SOURCES)
    )
    record("summer_heatwave", np.stack([heat[k].reindex(columns=ids) for k in SOURCES], axis=-1))
    with np.load(OUT / "spring.npz") as f:
        for days in (7, 14, 21):
            a = f[f"minimum{days}"][:, 45]
            record(f"april15_frost_{days}d", np.where(np.isfinite(a), a < 0, np.nan))
    pd.DataFrame(counts).to_csv(OUT / "events.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    run()
