from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

import requests

from src.highres_variability import extremes


def test_targets():
    jobs = list(extremes.targets())
    assert len(set(jobs)) == len(jobs) == 1442
    assert jobs[0] == (1989, 12, 16, "MN2T")
    assert jobs[721] == (1989, 12, 16, "MX2T")
    assert jobs[-1] == (2019, 12, 16, "MX2T")


def test_retry_and_resume(monkeypatch, tmp_path):
    done = {0}
    calls, pauses = [], []

    def verify(job, root):
        if job not in done:
            raise FileNotFoundError

    def download(job, root, session):
        calls.append(job)
        if len(calls) == 1:
            response = requests.Response()
            response.status_code = 429
            response.headers["Retry-After"] = "190"
            raise requests.HTTPError(response=response)
        done.add(job)

    monkeypatch.setattr(extremes, "verify", verify)
    monkeypatch.setattr(extremes, "download", download)
    for _ in range(2):
        extremes.run([0, 1, 2], tmp_path, None, pauses.append)
    assert calls == [1, 2, 1]
    assert pauses == [190, 20]


def test_retry_date():
    later = datetime.now(timezone.utc) + timedelta(seconds=300)
    assert 295 < extremes.retry_seconds(format_datetime(later)) <= 300
    assert extremes.retry_seconds("unavailable") == 0
