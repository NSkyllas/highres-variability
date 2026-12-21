"""Exploratory paired-site contrasts and a check without station data in the training window."""

from itertools import combinations
import numpy as np
from .eleven import SITES, NAMES, load, KEEP, VARS, save, supported, window
from .eleven_scores import flag
from .eleven_maps import DAYS, TARGET


def matched():
    data = supported("tasmin")
    rows = []
    for c, g in SITES.groupby("country"):
        for day, centre in zip(DAYS, TARGET):
            a = data[:, window(31)[centre]]
            for i, j in combinations(g.index, 2):
                s, t = SITES.loc[i], SITES.loc[j]
                km = 111.195 * np.hypot(
                    (s.lon - t.lon) * np.cos(np.deg2rad((s.lat + t.lat) / 2)), s.lat - t.lat
                )
                if km < 25:
                    continue
                pair = a[:, :, [i, j]]
                valid = np.isfinite(pair[:, :, :, 0]).all(2)
                years = valid.sum(1) >= 28
                if years.sum() < 20:
                    continue
                x = pair[valid & years[:, None]].astype(float)
                avg = x.mean(0)
                if abs(avg[0, 0] - avg[1, 0]) > 0.3:
                    continue
                frost = 100 * (x < 0).mean(0)
                cold = np.percentile(x, 5, axis=0)
                for k, p in enumerate(NAMES):
                    rows.append(
                        dict(
                            country=c,
                            date=day,
                            first=s.station,
                            second=t.station,
                            km=km,
                            years=years.sum(),
                            days=len(x),
                            product=p,
                            mean_gap=avg[0, k] - avg[1, k],
                            frost_gap=frost[0, k] - frost[1, k],
                            cold_gap=cold[0, k] - cold[1, k],
                            frost_error=abs(frost[0, k] - frost[1, k] - frost[0, 0] + frost[1, 0]),
                            cold_error=abs(cold[0, k] - cold[1, k] - cold[0, 0] + cold[1, 0]),
                        )
                    )
    save("matched-sites", rows)


def blind():
    rows = []
    for v in VARS:
        raw = load(v, True)[KEEP].reshape(30, 365, len(SITES), 6)
        for i, s in SITES.query("fold==0").iterrows():
            # No observation value or observation coverage used in training.
            a = raw[:20, :, i, 1:]
            model = a[:, window(31)]
            valid = np.isfinite(model).all(-1)
            valid[valid.sum(2) < 28] = False
            n = valid.sum((0, 2))
            probs = (flag(model, v) & valid[..., None]).sum((0, 2)) / np.maximum(n[:, None], 1)
            obs = raw[20:, :, i, 0]
            use = np.isfinite(obs) & ((valid.any(2).sum(0) >= 12)[None, :])
            use[use.sum(1) < 292] = False
            if use.any(1).sum() < 7:
                continue
            for k, p in enumerate(NAMES[1:]):
                err = (probs[None, :, k] - flag(obs, v))[use]
                rows.append(
                    dict(
                        country=s.country,
                        station=s.station,
                        variable=v,
                        product=p,
                        days=use.sum(),
                        brier=(err**2).mean(),
                        probability_bias=100 * err.mean(),
                    )
                )
    save("reserved-sites", rows)


if __name__ == "__main__":
    blind()
    matched()
