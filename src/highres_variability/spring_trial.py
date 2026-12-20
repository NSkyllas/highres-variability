"""Sliding spring weather windows and exposure with shifted starts."""

import numpy as np
import pandas as pd
from .sequences import OUT, YEARS, SOURCES, load, runs, first
from .download import ROOT
from .scale import interval, blocks, xy
from .process import stations


def window(x, n):
    w = np.lib.stride_tricks.sliding_window_view(x, n, axis=0)
    cold = w.min(-1)
    return cold, np.where(np.isfinite(cold), runs(np.moveaxis(w, -1, 0) >= 0)[0], -1)


def trial():
    cache = ROOT / "session5/panel.npz"
    if not cache.exists():
        sites, _, x = load()
        cache.parent.mkdir(exist_ok=True, parents=True)
        np.savez(cache, station=sites.station, **x)
    with np.load(cache) as f:
        ids = f["station"]
        lo = f["tasmin"]
        t = f["tas"]
    dates = pd.date_range("1990-01-01", "2019-12-31")
    sites = stations(2019).set_index("station").loc[ids]
    group = blocks(xy(sites.lon, sites.lat), 50)
    records = []
    scores = []
    curves = []
    packed = dict(station=ids, years=np.array(list(YEARS)), sources=np.array(SOURCES))
    for n in (7, 14, 21):
        cold = []
        longest = []
        cue = []
        for year in YEARS:
            march = dates.get_loc(pd.Timestamp(year, 3, 1))
            s = slice(march, march + 92 + n - 1)
            a, b = window(lo[s], n)
            cold.append(a)
            longest.append(b)
            jan = dates.get_loc(pd.Timestamp(year, 1, 1))
            g = t[jan : march + 92]
            cue.append(first(np.maximum(0, g - 5).cumsum(0) >= 250) - (march - jan))
        cold = np.array(cold)
        packed[f"minimum{n}"] = cold.astype("f4")
        packed[f"run{n}"] = np.array(longest, dtype="i1")
        cue = np.array(cue)
        for day in range(92):
            obs = cold[:, day]
            ok = np.isfinite(obs).all(-1)
            ok &= ok.sum(0) >= 20
            for j, name in enumerate(SOURCES):
                curves.append(
                    dict(
                        days=n,
                        start=day,
                        source=name,
                        years=ok.sum(),
                        frost=(obs[:, :, j][ok] < 0).mean(),
                    )
                )
        for rule in ("fixed", "station_cue", "own_cue"):
            start = (
                np.full_like(cue, 45)
                if rule == "fixed"
                else (np.broadcast_to(cue[:, :, :1], cue.shape) if rule == "station_cue" else cue)
            )
            selected = []
            for shift in (-10, 0, 10):
                index = start + shift
                valid = (index >= 0) & (index < 92)
                x = np.take_along_axis(
                    cold, np.where(valid, index, 0).astype(int)[:, None], axis=1
                )[:, 0]
                selected.append(np.where(valid, x, np.nan))
            common = np.isfinite(selected).all(axis=(0, 3))
            common &= common.sum(0) >= 20
            for shift, x in zip((-10, 0, 10), selected, strict=True):
                frost = x < 0
                for i, j in zip(*np.where(common), strict=True):
                    records.append(
                        (ids[j], 1990 + i, n, rule, shift, *start[i, j] + shift, *x[i, j])
                    )
                for case in ("all", "omit_flags"):
                    use = common.copy()
                    if case == "omit_flags":
                        use[[1, 12, 17]] = False
                    use &= use.sum(0) >= 20
                    o = frost[:, :, 0]
                    for j, name in enumerate(SOURCES):
                        pred = frost[:, :, j]
                        diff = pred.astype(int) - (selected[1][:, :, j] < 0)
                        change, _, _, lower, upper = interval(np.where(use, diff, np.nan), group)
                        scores.append(
                            dict(
                                days=n,
                                rule=rule,
                                shift=shift,
                                case=case,
                                source=name,
                                sites=use.any(0).sum(),
                                years=use.sum(),
                                exposed=pred[use].sum(),
                                false_safe=(o & ~pred & use).sum(),
                                false_alarm=(~o & pred & use).sum(),
                                observed=o[use].sum(),
                                change=change,
                                low=lower,
                                high=upper,
                            )
                        )
    np.savez_compressed(OUT / "spring.npz", **packed)
    names = [
        "station",
        "year",
        "days",
        "rule",
        "shift",
        *[m + "_start" for m in SOURCES],
        *[m + "_min" for m in SOURCES],
    ]
    pd.DataFrame(records, columns=names).to_csv(
        OUT / "spring_years.csv", index=False, float_format="%.4f"
    )
    pd.DataFrame(scores).to_csv(OUT / "spring_scores.csv", index=False, float_format="%.7f")
    pd.DataFrame(curves).to_csv(OUT / "spring_curve.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    trial()
