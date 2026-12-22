"""Repeat the station scoring of Sessions 7-15 with 2016 removed from every source.

The original scoring code runs unchanged. Only its input and its output folders are replaced,
so the published tables and caches stay as they are.
"""

import importlib
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from .download import ROOT, VARIABLES
from .product_archive import DATES, SITES

OUT = Path("results/without-2016")
WORK = ROOT / "without-2016"
YEAR = 2016
CHE = SITES[SITES.country == "CHE"]
TEMPERATURE = ("tas", "tasmin", "tasmax")


def mod(name):
    return importlib.import_module(f"{__package__}.{name}")


def mask(x, axis=0):
    """Copy with all days of 2016 missing."""
    x = np.array(x)
    ix = [slice(None)] * x.ndim
    ix[axis] = np.asarray(DATES.year == YEAR)
    x[tuple(ix)] = np.nan
    return x


def folders(module, n, cache=True):
    module.OUT = OUT / f"session-{n}"
    module.OUT.mkdir(exist_ok=True, parents=True)
    if cache:
        module.CACHE = WORK / f"s{n}"
        module.CACHE.mkdir(exist_ok=True, parents=True)


def masked_load():
    original = mod("product_scores").load
    return lambda v, exact: mask(original(v, exact))


def seven():
    s = mod("swiss_scores")
    x = [mask(np.load(s.CACHE / f"combined-{v}.npy", mmap_mode="r")) for v in VARIABLES]
    sites = pd.read_csv(s.OUT / "sites.csv", dtype={"station": str})
    fields = s.measures(x)
    folders(s, 7)
    s.score(sites, fields)
    spread = mod("swiss_spread")
    rows = [dict(metric=m, band=b, **r) for m in s.CORE for b, g in sites.groupby("band")
            if (r := spread.spread(fields[m][:, g.index, :3], g.block.values))]
    pd.DataFrame(rows).to_csv(s.OUT / "spread.csv", index=False, float_format="%.6f")


def eight():
    p = mod("product_scores")
    load = masked_load()
    x = [load(v, True) for v in p.FIELDS.values()]
    parts = [p.measures([z[:, i : i + 24] for z in x], sources=x[0].shape[-1]) for i in range(0, len(SITES), 24)]
    folders(p, 8, False)
    p.evaluate({k: np.concatenate([f[k] for f in parts], 1) for k in parts[0]}, p.NAMES, "exact")


def extension():
    e = mod("extension_scores")
    local = mod("extension_local")
    e.load = masked_load()
    e.OUT = OUT / "extension-8"
    e.build()
    local.build()


def nine():
    n, sync, checks = mod("nine"), mod("nine_sync"), mod("nine_checks")
    load = masked_load()
    folders(n, 9)
    n.load = sync.load = load
    checks.CACHE = n.CACHE
    n.prepare()
    n.score(n.panel())
    checks.sensitivity()
    sync.build()
    (n.OUT / "pairs.csv").unlink()  # 10 MB of single pairs, summarised in synchrony.csv


def ten_twelve():
    t = mod("ten_validate")
    t.load = masked_load()
    folders(t, 10)
    t.build()
    twelve, scores = mod("twelve"), mod("twelve_scores")
    twelve.OUT = OUT / "session-12"
    scores.OLD = t.CACHE
    scores.main()


def eleven():
    e, s, u = mod("eleven"), mod("eleven_scores"), mod("eleven_uncertainty")
    folders(e, 11)
    s.CACHE = e.CACHE
    load = masked_load()
    e.load = lambda v, exact: load(v, exact)[:, CHE.index]
    # Rain is unaffected, and calendar curves are slow, so only Swiss temperature is repeated.
    e.SITES = s.SITES = u.SITES = CHE
    s.VARS = u.VARS = TEMPERATURE
    for v in TEMPERATURE:
        e.build(v)
    s.build()
    u.build()


def thirteen():
    t, s = mod("thirteen"), mod("thirteen_scores")
    t.OUT = OUT / "session-13"
    s.RULES = {k: r for k, r in t.RULES.items() if r[0] in TEMPERATURE}
    s.SITES = CHE
    periods = s.periods
    s.periods = lambda x, omit=False: periods(mask(x, 1), omit)
    s.main()


def masked_panel(module):
    """Remove 2016 after the original step has kept only complete years."""
    original = module.panel

    def panel():
        x, good = original()
        x[..., DATES.year == YEAR] = np.nan
        good[:, YEAR - 1990] = False
        return x, good

    return panel


def fourteen():
    f, s = mod("fourteen"), mod("fourteen_scores")
    f.OUT = OUT / "session-14"
    s.CACHE = WORK / "s14"
    s.CACHE.mkdir(exist_ok=True, parents=True)
    s.reproduce = lambda: None
    s.panel = masked_panel(s)
    s.main()


def fifteen():
    f, s = mod("fifteen"), mod("fifteen_scores")
    f.OUT = OUT / "session-15"
    s.CACHE = WORK / "s15"
    s.panel = masked_panel(s)
    s.main()
    x = mod("fifteen_explore")
    x.CACHE = s.CACHE
    c = mod("fifteen_cross")
    # Seasonal means read the yearly station file written for Session 10.
    c.CACHE = s.CACHE
    c.main()


JOBS = {"7": seven, "8": eight, "8x": extension, "9": nine, "10": ten_twelve, "11": eleven, "13": thirteen, "14": fourteen, "15": fifteen}

if __name__ == "__main__":
    for key in sys.argv[1:]:
        JOBS[key]()
        print("done", key, flush=True)
