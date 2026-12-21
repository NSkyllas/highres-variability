"""Swiss forecast interval extrema using the same DestinE archive as the Netherlands."""

import time
from concurrent.futures import ThreadPoolExecutor

import numcodecs
import numpy as np
import pandas as pd
import requests

from .arco import hour
from .earthhub import HOURS, fetch, validate_store
from .memory import wait_for_ram
from .product_archive import CACHE, OUT
from .swiss_forecast import hourly
from .swiss_panel import era, sites, stencil

DIR = CACHE / "edh"


def chunk(job):
    field, i = job
    path = DIR / f"{field}-{i}.npy"
    if path.exists():
        return
    wait_for_ram(2048)
    for attempt in range(6):
        try:
            with requests.Session() as s:
                raw = fetch(s, f"{field}/c/{i}/2/0")
            break
        except requests.RequestException:
            if attempt == 5:
                raise
            time.sleep(2**attempt)
    x = (
        np.frombuffer(numcodecs.blosc.decompress(raw), "<f4")
        .reshape(HOURS, 60, 60)[:, 48:60, 22:45][:, ::-1]
        .copy()
    )
    if not (x.min() > 200 and x.max() < 350):
        raise ValueError(path)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.save(f, x)
    tmp.replace(path)


def window(field, start, stop):
    parts = []
    for i in range(start // HOURS, (stop - 1) // HOURS + 1):
        a = np.load(DIR / f"{field}-{i}.npy", mmap_mode="r")
        parts.append(a[max(0, start - i * HOURS) : stop - i * HOURS])
    return np.concatenate(parts) - 273.15


def build():
    DIR.mkdir(exist_ok=True)
    with requests.Session() as s:
        validate_store(s)
        for k, sl, expected in [
            ("latitude", slice(168, 180), 48 - np.arange(12) / 4),
            ("longitude", slice(22, 45), 5.5 + np.arange(23) / 4),
        ]:
            np.testing.assert_array_equal(
                np.frombuffer(numcodecs.Zstd().decode(fetch(s, k + "/c/0")), "<f8")[sl], expected
            )
    start = time.monotonic()
    fields = ["mn2t", "mx2t"]
    with ThreadPoolExecutor(4) as pool:
        for y in [2007] + [v for v in range(1990, 2020) if v != 2007]:
            list(
                pool.map(
                    chunk,
                    [
                        (k, i)
                        for i in range(hour(y) // HOURS, hour(y + 1) // HOURS + 1)
                        for k in fields
                    ],
                )
            )
            print(y, round(time.monotonic() - start, 1), flush=True)
            if y == 2007:
                cds = hourly(y)
                rows = []
                for name, code in zip(fields, [202, 201]):
                    diff = abs(window(name, hour(y), hour(y + 1)) - cds[code])
                    print(name, diff.mean(), diff.max(), flush=True)
                    # Allow half the observed 0.25 K spacing and CDS packing tolerance.
                    if (
                        diff.max() > 0.126
                        or abs((window(name, hour(y), hour(y + 1)) - cds[code]).mean()) > 0.002
                    ):
                        raise ValueError("Archive mismatch")
                    rows.append([name, len(diff), diff.size, diff.mean(), diff.max()])
                pd.DataFrame(
                    rows, columns=["field", "hours", "values", "mean_abs", "max_abs"]
                ).to_csv(OUT / "edh-overlap.csv", index=False)
                del cds, diff
    r, c = stencil(sites())
    for k, v, fn in [("mn2t", "tasmin", np.min), ("mx2t", "tasmax", np.max)]:
        out = []
        for y in range(1990, 2020):
            x = window(k, hour(y) + 1, hour(y + 1) + 1).reshape(-1, 24, 12, 23)
            out.append(era(fn(x, 1), r, c)[:, :, 0])
        a = np.concatenate(out)
        assert a.shape == (10957, 86) and np.isfinite(a).all()
        np.save(CACHE / f"forecast-{v}.npy", a)


def precision():
    """Assess near-zero threshold changes on common 2007 native cells."""
    cds = hourly(2007)
    rows = []
    for field, code, fn, threshold in [("mn2t", 202, np.min, 0), ("mx2t", 201, np.max, 25)]:
        a = window(field, hour(2007), hour(2008))
        b = cds[code]
        assert np.max(abs(a - b)) < 0.126
        left, right = [fn(x[1:-23].reshape(-1, 24, 12, 23), axis=1) for x in (a, b)]
        compare = np.less if code == 202 else np.greater
        edh = compare(left, threshold)
        ref = compare(right, threshold)
        rows.append(
            [
                field,
                left.size,
                (edh != ref).sum(),
                edh.sum() - ref.sum(),
                (a - b).mean(),
                np.mean(abs(a - b)),
            ]
        )
    pd.DataFrame(
        rows, columns=["field", "cell_days", "changed", "net_change", "hourly_bias", "hourly_mae"]
    ).to_csv(OUT / "edh-thresholds.csv", index=False)


if __name__ == "__main__":
    build()
    precision()
