"""Read one ZIP member at a time and retain small regional windows."""

import shutil
import tempfile
import zipfile
import numpy as np
import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
from .extension_archive import CACHE, wait_for_ram
from .product_archive import SITES


def crop(p):
    dst = p.with_suffix(".npz")
    if dst.exists():
        return
    values = []
    with zipfile.ZipFile(p) as z, rasterio.Env(GDAL_CACHEMAX=24000000):
        names = sorted(n for n in z.namelist() if n.endswith(".tif"))
        hist = "cruts" in p.name
        if hist:
            y = int(p.stem[-9:-5])
            assert names == [
                p.stem[:-9] + f"{i}-{j:02}.tif" for i in range(y, y + 10) for j in range(1, 13)
            ]
        elif p.name.startswith("Normal"):
            names = [n for n in names if n.endswith(("/MAT.tif", "/MAP.tif"))]
            assert len(names) == 2
        else:
            assert names == [p.stem + f"_{i:02}.tif" for i in range(1, 13)]
        for n in names:
            wait_for_ram(2048)
            with tempfile.NamedTemporaryFile(dir=CACHE) as tmp:
                with z.open(n) as src:
                    shutil.copyfileobj(src, tmp, 1048576)
                tmp.flush()
                with rasterio.open(tmp.name) as f:
                    if hist:
                        assert f.width == 8640 and f.bounds == (-180, -90, 180, 90)
                        a = f.read(1, window=Window(183 * 24, 36 * 24, 8 * 24, 9 * 24), masked=True)
                    else:
                        x, ycoord = transform(4326, f.crs, SITES.lon.values, SITES.lat.values)
                        a = np.ma.vstack(list(f.sample(zip(x, ycoord), masked=True))).ravel()
                    values.append(a.astype("f4").filled(np.nan))
    np.savez(dst, data=np.stack(values), names=names)
    print(dst.name, flush=True)


if __name__ == "__main__":
    for p in sorted(CACHE.glob("*.zip"), key=lambda p: "cruts" not in p.name):
        crop(p)
