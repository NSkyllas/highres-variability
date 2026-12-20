"""Resumable native-grid CHELSA extraction for the European Netherlands."""
import argparse
import concurrent.futures
import datetime as dt
import io
import json
import os
from pathlib import Path
import threading
import time
import xml.etree.ElementTree as ET

import numpy as np
import requests
import tifffile

ROOT = Path(os.getenv("HIGHRES_DATA", Path.home() / "data/highres"))
VARIABLES = ("tas", "tasmin", "tasmax", "pr")
ROW, COL, HEIGHT, WIDTH = 3636, 21984, 384, 504
local = threading.local()


def url(v, day):
    return (f"https://zhc-c.s3.cloud.switch.ch/chelsadaily{v}/chelsa/global/daily/"
            f"{v}/{day.year}/CHELSA_{v}_{day:%d_%m_%Y}_V.2.1.tif")


def read_range(source, start, end, etag=None):
    if not hasattr(local, "client"):
        local.client = requests.Session()
    headers = {"Range": f"bytes={start}-{end}"}
    if etag:
        headers["If-Match"] = etag
    with local.client.get(source, headers=headers, timeout=45, stream=True) as response:
        response.raise_for_status()
        if response.status_code != 206 or not response.headers["Content-Range"].startswith(
                f"bytes {start}-{end}/"):
            raise ValueError("Server did not honor byte range")
        data = response.content
        if len(data) != end - start + 1:
            raise ValueError("Truncated range")
        return data, response.headers["ETag"]


def extract(source, row=ROW, col=COL, height=HEIGHT, width=WIDTH):
    head, etag = read_range(source, 0, 65535)
    with tifffile.TiffFile(io.BytesIO(head)) as tif:
        p = tif.pages[0]
        geo = p.geotiff_tags
        tags = {i.attrib["name"]: i.text for i in ET.fromstring(p.tags[42112].value)}
        if not (p.shape == (20880, 43200) and p.tilewidth == p.tilelength == 512
                and p.nodata == 65535 and p.dtype == np.uint16
                and float(tags["SCALE"]) == 0.1 and float(tags["OFFSET"]) == 0
                and np.allclose(geo["ModelTiepoint"][3:5], [-180.000138889, 83.999860415],
                                rtol=0, atol=1e-7)
                and np.allclose(geo["ModelPixelScale"][:2], 1/120, rtol=1e-8)):
            raise ValueError("Unexpected grid or encoding")
        first = (row // 512) * 85 + col // 512
        start = p.dataoffsets[first]
        end = p.dataoffsets[first+1] + p.databytecounts[first+1]
        if not 0 < end - start < 2_000_000:
            raise ValueError("Unexpected tile order")
        block, _ = read_range(source, start, end-1, etag)
        tiles = []
        for i in (first, first+1):
            offset = p.dataoffsets[i] - start
            tiles.append(p.decode(block[offset:offset+p.databytecounts[i]], i)[0].squeeze())
        r, c = row % 512, col % 512
        a = np.hstack(tiles)[r:r+height, c:c+width]
        return a, etag, len(head) + len(block)


def fetch(job):
    v, day = job
    dest = ROOT / "daily" / v / str(day.year) / f"{day}.npz"
    if dest.exists():
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    source = url(v, day)
    for attempt in range(4):
        try:
            a, etag, size = extract(source)
            tmp = dest.with_suffix(".tmp")
            with tmp.open("wb") as out:
                np.savez_compressed(out, raw=a, etag=etag, source=source, transferred=size)
            tmp.replace(dest)
            return size
        except Exception as exc:
            if attempt == 3:
                print(source, repr(exc), flush=True)
                return -1
            time.sleep(2**attempt)


def run(start, end, workers):
    jobs = [(v, start + dt.timedelta(days=i)) for i in range((end-start).days+1)
            for v in VARIABLES]
    t = time.monotonic()
    size = errors = 0
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for i, n in enumerate(pool.map(fetch, jobs), 1):
            errors += n < 0
            size += max(n, 0)
            if i % 200 == 0 or i == len(jobs):
                print(json.dumps(dict(processed=i, errors=errors, bytes=size,
                                      seconds=round(time.monotonic()-t, 2))), flush=True)
            if errors >= 12:
                pool.shutdown(wait=False, cancel_futures=True)
                break
    return int(errors > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("start", type=dt.date.fromisoformat)
    parser.add_argument("end", type=dt.date.fromisoformat)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    raise SystemExit(run(**vars(args)))
