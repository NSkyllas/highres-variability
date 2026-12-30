"""Verify every station curve and package local weather distributions and maps."""

import hashlib
from pathlib import Path
import zipfile
import netCDF4 as nc
import numpy as np
from .eleven import CACHE, OUT, SITES, KEYS, VARS, save
from .eleven_maps import DAYS


def build():
    files = []
    for v in VARS:
        path = CACHE / f"{v}.nc"
        with nc.Dataset(path) as f:
            f.set_auto_mask(False)
            assert list(f["station"][:]) == list(SITES.station)
            for i in SITES.index:
                with np.load(CACHE / f"{v}-{i}.npz") as raw:
                    a = raw["full"]
                z = np.stack([f[k][i] for k in KEYS[v]], -1)
                np.testing.assert_equal(a, z)
                assert np.all(z[..., 0] <= np.array([450, 930, 1830])[:, None, None])
                assert np.all(z[..., 1] <= 30)
                assert np.all((np.diff(z[..., 5:12], axis=-1) >= 0) | np.isnan(z[..., 5:11]))
        files.append(path)
    files.extend(CACHE / f"{c}-{d}.tif" for c in ["NLD", "CHE"] for d in DAYS)
    rows = []
    for path in files:
        with path.open("rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        rows.append(dict(file=path.name, bytes=path.stat().st_size, sha256=sha))
    save("manifest", rows)
    dest = CACHE / "session-11.zip"
    with zipfile.ZipFile(dest.with_suffix(".tmp"), "w") as archive:
        for path in files:
            archive.write(path, "weather/" + path.name)
        for path in [
            Path("reports/highres_report_session11_v1_2026-12-21.pdf"),
            Path("docs/session-11.md"),
            *sorted(OUT.glob("*.csv")),
        ]:
            archive.write(path, path.as_posix(), compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(dest.with_suffix(".tmp")) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP verification failed")
    dest.with_suffix(".tmp").replace(dest)
    print(dest, dest.stat().st_size)


if __name__ == "__main__":
    build()
