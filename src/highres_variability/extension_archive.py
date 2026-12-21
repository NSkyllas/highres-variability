"""Resumable downloads of WorldClim 2.1 monthly weather and 30-second normals."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
import zipfile
import requests
from .download import ROOT
from .memory import wait_for_ram

CACHE = ROOT / "ext8"
OUT = Path("results/extension-8")
BASE = "https://geodata.ucdavis.edu/climate/worldclim/2_1/"


def download(url):
    path = CACHE / url.split("/")[-1]
    if path.exists():
        return
    tmp = path.with_suffix(path.suffix + ".part")
    for attempt in range(8):
        wait_for_ram(2048)
        start = tmp.stat().st_size if tmp.exists() else 0
        try:
            with requests.get(
                url, headers={"Range": f"bytes={start}-"}, timeout=100, stream=True
            ) as r:
                r.raise_for_status()
                if not r.headers.get("Content-Range", "").startswith(f"bytes {start}-"):
                    raise ValueError(path)
                with tmp.open("ab") as f:
                    for part in r.iter_content(524288):
                        f.write(part)
                if tmp.stat().st_size != int(r.headers["Content-Range"].split("/")[-1]):
                    raise ValueError(path)
            if path.suffix == ".zip":
                with zipfile.ZipFile(tmp) as z:
                    if not z.namelist():
                        raise ValueError(path)
            tmp.replace(path)
            print(path.name, path.stat().st_size, flush=True)
            return
        except requests.RequestException:
            if attempt == 7:
                raise
            time.sleep(2**attempt)


def build():
    CACHE.mkdir(exist_ok=True)
    jobs = [
        BASE + f"hist/cts4.09/wc2.1_cruts4.09_2.5m_{v}_{y}-{y + 9}.zip"
        for y in [1990, 2000, 2010]
        for v in ["tmin", "tmax", "prec"]
    ]
    jobs[1:1] = [BASE + f"base/wc2.1_30s_{v}.zip" for v in ["prec", "tavg"]]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, jobs))


def terra(job):
    import h5py
    import numpy as np
    from .product_ranges import Remote

    v, y = job
    path = CACHE / f"TerraClimate_{v}_{y}.npz"
    if path.exists():
        return
    url = (
        "https://thredds.northwestknowledge.net/thredds/fileServer/TERRACLIMATE_ALL/data/"
        + path.with_suffix(".nc").name
    )
    wait_for_ram(2048)
    with Remote(url) as r, h5py.File(r) as f:
        assert f.attrs["version"] == b"v1.1"
        x = f["lon"][:]
        ycoord = f["lat"][:]
        i = np.where((x > 2.9) & (x < 11))[0]
        j = np.where((ycoord > 45) & (ycoord < 54))[0]
        a = f[v]
        data = a[:, j[0] : j[-1] + 1, i[0] : i[-1] + 1].astype("f4")
        data[data == a.attrs["_FillValue"]] = np.nan
        data = data * a.attrs["scale_factor"] + a.attrs["add_offset"]
        assert data.shape[0] == 12
        np.savez(path, x=x[i], y=ycoord[j], data=data, time=f["time"][:])
        print(path.name, a.attrs["units"], np.nanmin(data), np.nanmax(data), r.total, flush=True)


def get_terra():
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(terra, [(v, y) for y in range(1990, 2020) for v in ["tmin", "tmax", "ppt"]]))


if __name__ == "__main__":
    build()
    download(
        "https://climateeu.s3.us-west-2.amazonaws.com/cmip6/Normal_1971-2000_bioclim_tif_1km.zip"
    )
    get_terra()
