"""Bundle derived native layers locally without adding climate rasters to Git."""

import hashlib
from pathlib import Path
import zipfile
import pandas as pd
import rasterio
from .ten import CACHE, OUT, WINDOWS

SELECTION = [
    "temp_mean",
    "rain_mean",
    "rain_sd",
    "rain_cv",
    "anomaly_sd_mean",
    "gdd250_mean",
    "gdd250_sd",
    "gdd250_years",
]


def package():
    records = []
    core = []
    for c in ["CHE", "NLD"]:
        folder = CACHE / c / "atlas"
        with rasterio.open(folder / "annual.tif") as src:
            profile = src.profile.copy()
            profile.update(count=len(SELECTION))
            with rasterio.open(folder / "core.tif", "w", **profile) as dst:
                dst.update_tags(**src.tags())
                for j, k in enumerate(SELECTION, 1):
                    name = "annual_" + k
                    i = src.descriptions.index(name) + 1
                    dst.write(src.read(i), j)
                    dst.set_band_description(j, name)
                    dst.update_tags(j, **src.tags(i))
                    if c == "CHE":
                        core.append(dict(band=j, name=name, **src.tags(i)))
        for key in [*WINDOWS, "quality", "core"]:
            p = folder / f"{key}.tif"
            with p.open("rb") as f:
                sha = hashlib.file_digest(f, "sha256").hexdigest()
            with rasterio.open(p) as f:
                records.append(
                    dict(country=c, file=p.name, bytes=p.stat().st_size, bands=f.count, sha256=sha)
                )
    pd.DataFrame(records).to_csv(OUT / "manifest.csv", index=False)
    pd.DataFrame(core).to_csv(OUT / "core.csv", index=False)
    for label in ["core", "atlas"]:
        path = CACHE / f"session-10-{label}.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for row in records:
                if label == "core" and row["file"] not in ["core.tif", "quality.tif"]:
                    continue
                archive.write(
                    CACHE / row["country"] / "atlas" / row["file"],
                    row["country"] + "/" + row["file"],
                )
            for p in [
                Path("docs/session-10.md"),
                Path("reports/highres_report_session10_v1_2026-12-21.pdf"),
                *sorted(OUT.glob("*.csv")),
            ]:
                archive.write(p, p.as_posix(), compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(path) as check:
            if check.testzip() is not None:
                raise ValueError(path)
            print(path, path.stat().st_size)


if __name__ == "__main__":
    package()
