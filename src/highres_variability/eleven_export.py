"""Portable calendar distributions with explicit day, source, width and site coordinates."""

import netCDF4 as nc
import numpy as np
from .eleven import CACHE, SITES, NAMES, KEYS, WIDTHS, VARS, CAL, save


def units(key, v):
    if key in ["days", "years", "wet_days", "wet_years", "ties50"]:
        return "count"
    if key.startswith(("above", "below", "atleast", "heavy", "trace")) or key in [
        "wet",
        "wet01",
        "wet2",
    ]:
        return "%"
    return "mm" if v == "pr" else "degC"


def build():
    rows = []
    for v in VARS:
        path = CACHE / f"{v}.nc"
        with nc.Dataset(path.with_suffix(".tmp"), "w") as f:
            f.title = "Type I empirical daily weather distributions, 1990–2019"
            f.calendar_rule = "365 days, Feb 29 omitted, centred circular windows. Matched dates, retain years with >=90% window coverage."
            f.support = "Require >=20 years for analysis. Wet conditional summaries require >=30 wet days and >=10 contributing wet years."
            for key, vals in [
                ("station", SITES.station),
                ("width", WIDTHS),
                ("product", NAMES),
                ("month_day", CAL.strftime("%m-%d")),
            ]:
                f.createDimension(key, len(vals))
                a = f.createVariable(key, "i4" if key == "width" else str, (key,))
                a[:] = np.asarray(vals, dtype="i4" if key == "width" else object)
            for key in ["country", "band", "lat", "lon", "height", "fold"]:
                typ = str if key in ["country", "band"] else "f8"
                a = f.createVariable(key, typ, ("station",))
                a[:] = SITES[key].to_numpy(dtype=object if typ == str else float)
            variables = []
            for key in KEYS[v]:
                var = f.createVariable(
                    key,
                    "f4",
                    ("station", "width", "product", "month_day"),
                    fill_value=np.float32(np.nan),
                    zlib=True,
                    complevel=2,
                    chunksizes=(1, 3, 6, 365),
                )
                var.units = units(key, v)
                variables.append(var)
                rows.append(dict(file=path.name, field=key, unit=var.units))
            for i in SITES.index:
                with np.load(CACHE / f"{v}-{i}.npz") as raw:
                    a = raw["full"]
                for j, var in enumerate(variables):
                    var[i] = a[..., j]
        path.with_suffix(".tmp").replace(path)
        with nc.Dataset(path) as f:
            f.set_auto_mask(False)
            for i in [0, 86, 114]:
                with np.load(CACHE / f"{v}-{i}.npz") as raw:
                    a = raw["full"]
                for j, key in enumerate(KEYS[v]):
                    np.testing.assert_equal(f[key][i], a[..., j])
        print(v, flush=True)
    save("catalogue", rows)


if __name__ == "__main__":
    build()
