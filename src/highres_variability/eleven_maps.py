"""Calendar-day probability and percentile rasters from the unmodified CHELSA cache."""

import numpy as np
from .eleven import CACHE, CAL, DATES, KEEP, window, percentiles, save, wait_for_ram
from .ten_cache import CACHE as OLD, YEARS, grid
from .ten_export import write

DAYS = ["01-15", "04-15", "07-15", "10-15"]
TARGET = [CAL.get_loc("2001-" + k) for k in DAYS]
BANDS = [
    ("frost", "%", "Minimum temperature below 0 degC"),
    ("cold05", "degC", "5th percentile of minimum temperature"),
    ("wet", "%", "Precipitation at least 1 mm"),
    ("wet95", "mm", "95th percentile of wet-day amount"),
    ("wet_days", "days", "Wet-day sample size"),
]


def fields(x, v):
    # Source units are tenths of kelvins and tenths of millimetres.
    if v == "tasmin":
        return [
            (x < 2731.5).mean(-1) * 100,
            percentiles(x, np.full(x.shape[:-1], x.shape[-1]), [5])[..., 0] / 10 - 273.15,
        ]
    wet = x >= 10
    n = wet.sum(-1)
    q = percentiles(np.where(wet, x.astype("f4"), np.nan), n, [95])[..., 0] / 10
    return [wet.mean(-1) * 100, np.where(n >= 30, q, np.nan), n]


def build(c):
    wait_for_ram(2048)
    mask, tr = grid(c)
    n = int(mask.sum())
    layers = []
    for v in ["tasmin", "pr"]:
        files = [np.load(OLD / c / f"{v}-{y}.npy", mmap_mode="r") for y in YEARS]
        indices = [np.flatnonzero(KEEP[DATES.year == y])[window(31)[TARGET]] for y in YEARS]
        out = []
        for i in range(0, n, 512):
            x = np.stack([a[i : i + 512][:, ix] for a, ix in zip(files, indices)], axis=2).reshape(
                -1, 4, 930
            )
            if np.any(x == 65535):
                raise ValueError("incomplete daily map support")
            out.append(np.stack(fields(x, v)))
        layers.extend(np.concatenate(out, axis=1))
        print(c, v, flush=True)
    records = []
    for j, d in enumerate(DAYS):
        items = [
            dict(name=k, unit=u, definition=f"{desc}, {d}, 31-day centred window")
            for k, u, desc in BANDS
        ]
        path = CACHE / f"{c}-{d}.tif"
        write(path, mask, tr, items, [a[:, j] for a in layers])
        import rasterio

        with rasterio.open(path, "r+") as dst:
            dst.update_tags(
                minimum_years="30",
                days_per_cell=930,
                excluded="February 29",
                wet95_minimum_wet_days=30,
                window=d + " +/-15 days",
            )
            for k, (b, a) in enumerate(zip(BANDS, layers), 1):
                z = dst.read(k)
                assert np.all(z[~mask] == -9999)
                expected = a[:, j]
                np.testing.assert_allclose(
                    z[mask], np.where(np.isfinite(expected), expected, -9999), rtol=1e-6
                )
                records.append(
                    dict(
                        country=c,
                        date=d,
                        band=k,
                        metric=b[0],
                        unit=b[1],
                        cells=np.isfinite(expected).sum(),
                        **dict(
                            zip(["p05", "median", "p95"], np.nanpercentile(expected, [5, 50, 95]))
                        ),
                    )
                )
    save(c + "-maps", records)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    for c in ["CHE", "NLD"]:
        build(c)
