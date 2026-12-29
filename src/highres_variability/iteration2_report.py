"""Print docs/iteration-2.md, with its figures, to reports/iteration-2.pdf (A4).

Run from the repository root: python -m src.highres_variability.iteration2_report
"""
import re
import shutil
import tempfile
from pathlib import Path

from . import a4

FIGURES = [("figure-1-metrics.png",
            "Figure 1 · How the measures are made, at Rotterdam Airport (the Dutch station with the median "
            "CHELSA error in frost days). A: daily minima and the 0 °C line. B: the hot-day limit. C: yearly "
            "frost days at the station, with the 30-year mean ± SD, the trend and the two half-periods. "
            "D: the yearly counts from the station, ERA5 and CHELSA."),
           ("figure-1b-environments.png",
            "Figure 1b · The same daily distributions at three stations chosen by rule: Valkenburg (coast, "
            "Netherlands), Piz Corvatsch (3,294 m, Switzerland) and Mandelieu-La Napoule (coast, France). "
            "Columns: daily minima on all days, April–September maxima, rain on wet days (log scale)."),
           ("figure-2-cascade.png",
            "Figure 2 · Where the errors appear: error ÷ station SD for each product, from gridded stations "
            "(E-OBS, all stations and those it does not use) to reanalyses, CHELSA and monthly products.")]


def main():
    body = a4.from_markdown("docs/iteration-2.md")
    with tempfile.TemporaryDirectory() as folder:
        tags = []
        for i, (name, caption) in enumerate(FIGURES):
            target = f"figure-{i}.png"
            shutil.copy(Path("results/iteration-2") / name, Path(folder) / target)
            tags.append(f'<figure><img src="{target}" style="width:100%"><figcaption>{caption}</figcaption></figure>')
        body = re.sub(r"(<h2>Changes after scoring)", "".join(tags) + r"\1", body, count=1)
        a4.write(body, "reports/iteration-2.pdf", "Iteration 2 · Results for discussion", folder)


if __name__ == "__main__":
    main()
