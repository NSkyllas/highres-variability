"""Swiss forecast interval extrema at the original 0.25 degree support."""

import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from .era5 import decode, request_info
from .memory import wait_for_ram
from .product_archive import CACHE
from .swiss_panel import era, sites, stencil

DIR = CACHE / "ncar"


def fetch(job):
    start, days, url = request_info(*job)
    url = url.replace("145:1:158", "168:1:179").replace("12:1:30", "22:1:44")
    path = DIR / f"{start}-{job[-1]}.npy"
    if path.exists():
        return
    for attempt in range(24):
        wait_for_ram(2048)
        try:
            r = requests.get(url, timeout=(15, 120))
            r.raise_for_status()
            a = decode(
                r.content, job[-1], start, days, 48 - np.arange(12) / 4, 5.5 + np.arange(23) / 4
            )
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as stream:
                np.save(stream, a[:, :, ::-1])
            tmp.replace(path)
            print(path.name, flush=True)
            return
        except requests.RequestException as exc:
            status = getattr(exc.response, "status_code", 0)
            print(start, status, flush=True)
            time.sleep(min(300, (60 if status == 429 else 5) * (attempt + 1)))
    raise RuntimeError(path)


def jobs(y):
    return [(y - 1, 12, 16)] + [(y, m, d) for m in range(1, 13) for d in (1, 16)]


def build():
    DIR.mkdir(exist_ok=True)
    order = [2007] + [y for y in range(1990, 2020) if y != 2007]
    tasks = list(dict.fromkeys([(*d, k) for y in order for d in jobs(y) for k in ("MN2T", "MX2T")]))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch, tasks))
    reduce_all()


def reduce_all():
    r, c = stencil(sites())
    for k, v, fn in [("MN2T", "tasmin", np.min), ("MX2T", "tasmax", np.max)]:
        out = []
        for y in range(1990, 2020):
            a = [
                np.load(DIR / f"{yr}-{m:02}-{day:02}-{k}.npy", mmap_mode="r").reshape(-1, 12, 23)
                for yr, m, day in jobs(y)
            ]
            a[0] = a[0][-6:]
            daily = fn(np.concatenate(a)[:-6].reshape(-1, 24, 12, 23), axis=1) - 273.15
            out.append(era(daily, r, c)[:, :, 0])
        np.save(CACHE / f"forecast-{v}.npy", np.concatenate(out))


if __name__ == "__main__":
    build()


def crosscheck():
    import pandas as pd

    from .product_archive import OUT
    from .swiss_forecast import hourly

    data = hourly(2007)
    rows = []
    for field, code in [("MN2T", 202), ("MX2T", 201)]:
        path = DIR / f"2007-01-01-{field}.npy"
        a = np.load(path).reshape(-1, 12, 23) - 273.15
        diff = a - data[code][7 : 7 + len(a)]
        if abs(diff).max() > 0.1:
            raise ValueError("Forecast archive mismatch")
        rows.append(
            {
                "field": field,
                "hours": len(a),
                "values": diff.size,
                "mean_abs": np.mean(abs(diff)),
                "max_abs": np.max(abs(diff)),
            }
        )
    pd.DataFrame(rows).to_csv(OUT / "forecast-overlap.csv", index=False, float_format="%.7f")
