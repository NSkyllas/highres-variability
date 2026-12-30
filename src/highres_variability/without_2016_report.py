"""Show Swiss temperature results before and after removing 2016."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

from .ten import FIELDS, grid
from .twelve import read
from .twelve_report import clay, finish, ink, teal
from .without_2016 import OUT
from .without_2016_maps import drop

grey = "#9fb0b8"


def table(session, name, query, index, column):
    old, new = [pd.read_csv(f"{p}/{session}/{name}.csv").query(query).set_index(index)[column] for p in ("results", OUT)]
    return old, new


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    SWISS TEMPERATURE WITHOUT 2016", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def main():
    with PdfPages("reports/highres_report_without-2016_v1_2026-12-22.pdf") as pdf:
        f = page(1, "One faulty autumn changed three conclusions", "Swiss stations. CHELSA before and after removing 2016, beside ERA5 and simpler alternatives.")
        a, b = table("session-8", "exact-scores", 'metric=="annual_temp" and band=="middle"', "product", "sd_error")
        c, d = table("extension-8", "local", 'metric=="mid" and country=="CHE"', "product", "median_skill")
        g, h = table("session-9", "scores", 'metric=="annual_temp" and band=="middle"', "product", "sd_error")
        panels = [("Error in year-to-year SD (°C)\n19 stations, Session 8", [a["CHELSA"], b["CHELSA"], b["ERA5"]], ["CHELSA\nwith 2016", "CHELSA\nwithout", "ERA5\nwithout"]),
                  ("Same error, 2000–2019 (°C)\n19 stations, Session 9", [g["CHELSA"], h["CHELSA"], h["Fixed"]], ["CHELSA\nwith 2016", "CHELSA\nwithout", "Fixed\ncorrection"]),
                  ("Skill between neighbours\nSession 8 extension", [c["CHELSA"], d["CHELSA"], d["ERA5"]], ["CHELSA\nwith 2016", "CHELSA\nwithout", "ERA5\nwithout"])]
        for i, (title, v, names) in enumerate(panels):
            ax = f.add_axes([0.075 + 0.31 * i, 0.25, 0.25, 0.42])
            ax.bar(range(3), v, 0.68, color=[clay, teal, grey])
            for k, z in enumerate(v):
                ax.text(k, z + (0.005 if i < 2 else -0.015), f"{z:.2f}".replace("-", "−"), ha="center", va="bottom" if i < 2 else "top")
            ax.axhline(0, color=ink, lw=0.8)
            ax.set_ylim(*((0, 0.215) if i < 2 else (-0.72, 0.02)))
            ax.set_yticks([])
            ax.spines[["left", "bottom"]].set_visible(False)
            ax.set_xticks(range(3), names)
            ax.set_title(title, loc="left", weight="bold", size=10)
        finish(pdf, f, "CHELSA is now about as good as ERA5 and as a fixed monthly correction. Skill of zero means no better than\nassuming that neighbours depart equally from normal, so it still does not find local differences between years.")

        f = page(2, "Autumn maps change most", "Year-to-year SD of mean September–November temperature in CHELSA (°C).")
        mask, tr = grid("CHE")
        x = read("CHE", FIELDS.index(("son", "temp")))
        for i, (name, v) in enumerate([("With 2016", np.nanstd(x, 1, ddof=1)), ("Without 2016", np.nanstd(drop(x, "son"), 1, ddof=1))]):
            ax = f.add_axes([0.065 + 0.445 * i, 0.27, 0.425, 0.42])
            z = np.full(mask.shape, np.nan)
            z[mask] = v
            rows, cols = np.where(mask)
            im = ax.imshow(z[rows.min():rows.max() + 1, cols.min():cols.max() + 1], cmap="YlOrBr", vmin=0.8, vmax=2.2, aspect=1.45, interpolation="nearest")
            ax.axis("off")
            ax.set_title(f"{name} · highest 5% of land above {np.quantile(v, 0.95):.2f}", loc="left", weight="bold", size=10)
        bar = f.colorbar(im, cax=f.add_axes([0.33, 0.2, 0.34, 0.022]), orientation="horizontal", extend="both")
        bar.outline.set_visible(False)
        finish(pdf, f, "The pattern along valleys and ridges came from the 2016 fault and disappears without it.\nDutch maps and all rain maps keep their original version.")


if __name__ == "__main__":
    main()
