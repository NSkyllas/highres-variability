"""Preserve Session 10 per-pixel exposure series before across-year reduction."""

from pathlib import Path
import numpy as np
import pandas as pd
from .ten import (
    CACHE as OLD,
    YEARS,
    FIELDS as FIELDS,
    BOUNDS,
    VARIABLES,
    DATES,
    grid,
    calculate,
    wait_for_ram,
)
from .download import ROOT

CACHE = ROOT / "s12"
OUT = Path("results/session-12")
# Existing thresholds plus transparent climate diagnostics, fixed before scoring.
THRESHOLDS = {
    "dry": 14,
    "wet_run": 7,
    "frost": 1,
    "frost_run": 5,
    "warm_run": 5,
    "summer": 1,
    "rx1": 20,
    "rx5": 50,
    "gdd5": 250,
}


def save(key, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{key}.csv", index=False, float_format="%.7f")


def build(c):
    folder = CACHE / c
    folder.mkdir(exist_ok=True, parents=True)
    n = int(grid(c)[0].sum())
    files = [[np.load(OLD / c / f"{v}-{y}.npy", mmap_mode="r") for y in YEARS] for v in VARIABLES]
    for i in range(0, n, 512):
        done = folder / f"{i}.ok"
        if done.exists():
            continue
        wait_for_ram(2048)
        m = min(512, n - i)
        a = np.empty((m, 4, len(DATES)), dtype="f4")
        for k, seq in enumerate(files):
            for j, f in enumerate(seq):
                x = f[i : i + m]
                if (x == 65535).any():
                    raise ValueError("Session 10 complete coverage required")
                a[:, k, BOUNDS[12 * j] : BOUNDS[12 * j + 12]] = x
            a[:, k] /= 10
            if k != 3:
                a[:, k] -= 273.15
        values = calculate(a, False)
        for key, z in enumerate(values.transpose(1, 0, 2)):
            with (folder / f"{key}.bin").open("r+b" if i else "wb") as f:
                f.seek(i * 30 * 4)
                f.write(z.tobytes())
        flags = np.stack(
            [
                np.add.reduceat(z, BOUNDS[:-1], axis=1, dtype="u1")
                for z in [a[:, 1] > a[:, 2], (a[:, 0] < a[:, 1]) | (a[:, 0] > a[:, 2])]
            ],
            axis=-1,
        )
        with (folder / "flags.bin").open("r+b" if i else "wb") as f:
            f.seek(i * 360 * 2)
            f.write(flags.tobytes())
        done.touch()
        if i % 5120 == 0:
            print(c, i, n, flush=True)


def read(c, index):
    return np.fromfile(CACHE / c / f"{index}.bin", dtype="f4").reshape(-1, 30)


if __name__ == "__main__":
    import sys

    build(sys.argv[1])
