"""Resumable single-worker NCAR download of both ERA5 forecast extremes."""
from collections import deque
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import fcntl
import os
import time
from zipfile import BadZipFile

import numpy as np
import requests

from .era5 import ROOT, decode, jobs, request_info
from .era5_audit import verify


def targets():
    annual = jobs(range(1990, 2020))
    for field in ("MN2T", "MX2T"):
        yield (1989, 12, 16, field)
        yield from (j for j in annual if j[-1] == field)


def retry_seconds(value):
    if not value:
        return 0
    if value.isdigit():
        return int(value)
    try:
        return max(0, (parsedate_to_datetime(value)-datetime.now(timezone.utc)).total_seconds())
    except (ValueError, TypeError, OverflowError):
        return 0


def missing(batch, root):
    for job in batch:
        try:
            verify(job, root)
        except FileNotFoundError:
            yield job
        except (ValueError, KeyError, BadZipFile, EOFError) as exc:
            print("Replacing invalid cache entry", job, exc)
            yield job


def download(job, root, session):
    start, days, url = request_info(*job)
    response = session.get(url, timeout=(15, 150))
    response.raise_for_status()
    values = decode(response.content, job[-1], start, days)
    dest = root / f"era5/{start.year}/{start}_{job[-1]}.npz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, hourly=values, source=url)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(dest)
    verify(job, root)


def run(batch, root, session, sleep=time.sleep):
    pending = deque(missing(batch, root))
    print("Verified", len(batch)-len(pending), "of", len(batch), "files.")
    delay, failures = 10, 0
    while pending:
        job = pending.popleft()
        try:
            download(job, root, session)
        except (requests.RequestException, ValueError, AssertionError, BadZipFile) as exc:
            failures += 1
            response = getattr(exc, "response", None)
            header = response.headers.get("Retry-After") if response is not None else None
            delay = min(90, delay*2)
            pause = max(retry_seconds(header), min(900, 60*2**min(4, failures-1)))
            pending.insert(min(4, len(pending)), job)
            print("Retry", job, str(exc)[:100], "waiting", pause, "seconds")
            sleep(pause)
        else:
            failures = 0
            print("Verified", job, "remaining", len(pending))
            if pending:
                sleep(delay)
                delay = max(10, delay-5)
    if list(missing(batch, root)):
        raise RuntimeError("Cache changed during final audit")
    print("Complete. Verified all", len(batch), "files.")


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    with (ROOT / "extremes.lock").open("a") as lock, requests.Session() as session:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(list(targets()), ROOT, session)
