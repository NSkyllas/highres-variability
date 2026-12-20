"""Retrieve DestinE forecast extrema and align interval ends to NCAR-style windows."""
import json
from datetime import date

import numpy as np
import requests

from .era5 import LAT, LON, ROOT, jobs, request_info

BASE = "https://data.earthdatahub.destine.eu/era5/era5-single-levels-atmosphere-v0.zarr/"
FIELDS = {"mn2t": 202, "mx2t": 201}
HOURS = 1080
CACHE = ROOT / "edh"


def first_hour(start):
    # Forecast initialized at 06 UTC, first one-hour interval ends at 07 UTC.
    return (start-date(1940, 1, 1)).days*24+7


def ranges(start, days):
    first = first_hour(start)
    end = first + days*24
    for index in range(first//HOURS, (end-1)//HOURS+1):
        offset = index*HOURS
        yield index, slice(max(0, first-offset), min(HOURS, end-offset))


def fetch(session, key):
    r = session.get(BASE+key, timeout=(15, 90))
    r.raise_for_status()
    return r.content


def validate_store(session):
    import numcodecs

    meta = fetch(session, "zarr.json")
    arrays = json.loads(meta)["consolidated_metadata"]["metadata"]
    for field, code in FIELDS.items():
        a = arrays[field]
        if (a["attributes"]["GRIB_paramId"] != code or a["attributes"]["units"] != "K"
                or a["dimension_names"] != ["valid_time", "latitude", "longitude"]
                or a["chunk_grid"]["configuration"]["chunk_shape"] != [1080, 60, 60]
                or a["data_type"] != "float32"
                or [c["name"] for c in a["codecs"]] != ["numcodecs.bitround", "bytes", "blosc"]):
            raise ValueError(f"Unexpected store layout for {field}")
    if arrays["valid_time"]["attributes"]["units"] != "hours since 1940-01-01 00:00:00":
        raise ValueError("Unexpected time origin")
    for key, dtype, selection, expected in [
        ("latitude", "<f8", slice(145, 159), LAT),
        ("longitude", "<f8", slice(12, 31), LON),
        ("valid_time", "<i8", slice(0, first_hour(date(2020, 1, 1))),
         np.arange(first_hour(date(2020, 1, 1))))]:
        raw = numcodecs.Zstd().decode(fetch(session, key+"/c/0"))
        np.testing.assert_array_equal(np.frombuffer(raw, dtype)[selection], expected)
    (CACHE/"zarr.json").write_bytes(meta)


def chunk(session, field, index):
    import numcodecs

    path = CACHE/f"{field}-{index}.npy"
    if path.exists():
        a = np.load(path)
    else:
        raw = fetch(session, f"{field}/c/{index}/2/0")
        grid = np.frombuffer(numcodecs.blosc.decompress(raw), "<f4").reshape(HOURS, 60, 60)
        a = grid[:, 25:39, 12:31].copy()
    if (a.shape != (HOURS, 14, 19) or a.dtype != np.float32
            or not np.isfinite(a).all() or a.min() < 200 or a.max() > 350):
        raise ValueError(f"Invalid temperature array {path}")
    if not path.exists():
        with path.with_suffix(".tmp").open("wb") as stream:
            np.save(stream, a)
        path.with_suffix(".tmp").replace(path)
    return a


def export(session, field, start, days):
    parts = list(ranges(start, days))
    a = np.concatenate([chunk(session, field, i)[s] for i, s in parts])
    a = a.reshape(days, 24, 14, 19)
    path = CACHE/"windows"/str(start.year)/f"{start}_{field.upper()}.npz"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".tmp").open("wb") as stream:
        np.savez_compressed(stream, hourly=a, source=BASE+field,
                            chunks=[i for i, _ in parts], first_valid_hour=first_hour(start))
    path.with_suffix(".tmp").replace(path)
    with np.load(path) as cached:
        np.testing.assert_array_equal(cached["hourly"], a)


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        validate_store(session)
        for field in FIELDS:
            export(session, field, date(1989, 12, 16), 16)
            for year in range(1990, 2020):
                for job in jobs([year]):
                    if job[-1] == field.upper():
                        start, days, _ = request_info(*job)
                        export(session, field, start, days)
                print(field, year, "verified", flush=True)
