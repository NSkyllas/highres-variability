"""Swiss ERA5 hourly snapshots and precipitation, bounded annual reductions."""

import time
from pathlib import Path

import numcodecs
import numpy as np
import requests

from .arco import BASE, CACHE, SIZE, hour
from .swiss_archive import CACHE as OUT


def read(field, j, a, b):
    path = CACHE / f"{field}-{j}.{a}.{b}"
    return np.frombuffer(numcodecs.blosc.decompress(path.read_bytes()), "<f4").reshape(SIZE, 4, 4)


def build():
    key = next(
        x.split(":", 1)[1].strip()
        for x in (Path.home() / ".cdsapirc").read_text().splitlines()
        if x.startswith("key:")
    )
    s = requests.Session()
    s.headers.update({"Authorization": "Bearer " + key})
    for name, i, n, start in [("latitude", 541, 12, 45.25), ("longitude", 742, 23, 5.5)]:
        r = s.get(BASE + name + "/0", timeout=60)
        r.raise_for_status()
        np.testing.assert_array_equal(
            np.frombuffer(numcodecs.blosc.decompress(r.content), "<f8")[i : i + n],
            start + np.arange(n) / 4,
        )
    for y in range(1990, 2020):
        dest = OUT / f"era{y}.npz"
        if dest.exists():
            continue
        lo, hi = hour(y), hour(y + 1)
        daily = {}
        for field in ("t2m", "tp"):
            x = np.empty((hi - lo + 7, 16, 28), "f4")
            for j in range(lo // SIZE, (hi + 6) // SIZE + 1):
                l, h = max(lo, j * SIZE), min(hi + 7, (j + 1) * SIZE)
                for a in range(135, 139):
                    for b in range(185, 192):
                        path = CACHE / f"{field}-{j}.{a}.{b}"
                        for attempt in range(5):
                            try:
                                if not path.exists():
                                    r = s.get(BASE + f"{field}/{j}.{a}.{b}", timeout=60)
                                    r.raise_for_status()
                                    tmp = path.with_suffix(".partial")
                                    tmp.write_bytes(r.content)
                                    tmp.replace(path)
                                chunk = read(field, j, a, b)
                                break
                            except Exception:
                                if attempt == 4:
                                    raise
                                time.sleep(2**attempt)
                        i, k = (a - 135) * 4, (b - 185) * 4
                        x[l - lo : h - lo, i : i + 4, k : k + 4] = chunk[
                            l - j * SIZE : h - j * SIZE
                        ]

            def days(offset, x=x, hi=hi, lo=lo):
                return x[offset : offset + hi - lo, 1:13, 2:25].reshape(-1, 24, 12, 23)

            if field == "tp":
                daily.update(pr=days(1).sum(1) * 1000, pr06=days(7).sum(1) * 1000)
            else:
                daily.update(
                    tas=days(0).mean(1) - 273.15,
                    tasmin=days(0).min(1) - 273.15,
                    tasmax=days(0).max(1) - 273.15,
                )
        assert all(np.isfinite(v).all() for v in daily.values())
        np.savez(dest, **daily)
        print(y, flush=True)


if __name__ == "__main__":
    build()
