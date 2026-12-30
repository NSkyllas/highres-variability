"""Bundle local analysis data with checksums. Distribution requires licence review."""

import hashlib
from pathlib import Path
from zipfile import ZipFile
from .twelve import CACHE, OLD, OUT, save
from .ten import WINDOWS


def main():
    files = {"stations.nc": CACHE / "stations.nc"}
    for c in ["NLD", "CHE"]:
        files[f"{c}/exposure.nc"] = CACHE / c / "exposure.nc"
        for root, key in [(OLD, "session-10"), (CACHE, "session-12")]:
            for w in WINDOWS + (["quality", "core"] if root == OLD else []):
                files[f"{c}/{key}/{w}.tif"] = root / c / "atlas" / f"{w}.tif"
    rows = []
    for name, p in files.items():
        with p.open("rb") as f:
            rows.append(
                dict(
                    member=name,
                    bytes=p.stat().st_size,
                    sha256=hashlib.file_digest(f, "sha256").hexdigest(),
                )
            )
    save("manifest", rows)
    for p in [
        *OUT.glob("*.csv"),
        Path("reports/highres_report_session12_v1_2026-12-21.pdf"),
        Path("docs/session-12.md"),
        *[
            Path(f"results/session-10/{f}.csv")
            for f in ["catalogue", "core", "flagged-dates", "CHE-pairs", "NLD-pairs"]
        ],
    ]:
        files[str(p)] = p
    tmp = CACHE / "session-12.tmp"
    with ZipFile(tmp, "w") as archive:
        for name, p in files.items():
            archive.write(p, name)
    with ZipFile(tmp) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == len(files)
    tmp.replace(CACHE / "session-12.zip")
    print(len(files), "members verified")


if __name__ == "__main__":
    main()
