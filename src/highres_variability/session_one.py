"""Build the three-page Session 1 research note from the published figures."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

OUT = Path("reports/highres_report_session1_v1_2026-12-20.pdf")
INK, TEAL, PAPER = "#163341", "#08695f", "#faf9f5"
BASE = "https://github.com/NSkyllas/highres-variability/blob/pilot/docs/"


def page(n, title, lead, image, height):
    fig = plt.figure(figsize=(10, 11), facecolor=PAPER)
    fig.add_artist(Rectangle((.055, .947), .045, .008, color=TEAL))
    fig.text(.115, .945, "HIGHRES VARIABILITY    /    SESSION 1     •     19–20 DECEMBER 2026",
             fontsize=10, weight="bold", color=TEAL)
    fig.text(.055, .886, title, fontsize=24, weight="bold", color=INK)
    fig.text(.055, .855, lead, fontsize=12, va="top", linespacing=1.45, color=INK)
    ax = fig.add_axes([.05, .785-height, .90, height])
    ax.imshow(plt.imread(image))
    ax.set_axis_off()
    fig.text(.055, .018, "NETHERLANDS     /     1990–2019", fontsize=9, color=TEAL, weight="bold")
    fig.text(.94, .018, f"{n:02}   /   03", ha="right", fontsize=9, color=TEAL)
    return fig


def note(fig, top, heading, body):
    fig.text(.055, top, heading, fontsize=14, weight="bold", color=TEAL, va="top")
    fig.text(.055, top-.032, body, fontsize=11, linespacing=1.4, va="top", color=INK)


def finish(pdf, fig, links):
    for x, (label, target) in zip([.055, .37, .68], links):
        fig.text(x, .052, label, fontsize=10, weight="bold", color=TEAL, url=BASE+target)
    pdf.savefig(fig, dpi=220)
    plt.close(fig)


def build():
    OUT.parent.mkdir(exist_ok=True)
    with PdfPages(OUT, metadata={"Title": "Climate variability in the Netherlands | Session 1"}) as pdf:
        fig = page(1, "Similar rainfall, different dry spells",
                   "Can sites with similar long-term averages differ in how predictable their climate is?\n"
                   "We calculated annual exposures at 66,509 Dutch land cells, then compared years within each cell.",
                   "results/1990-2019/atlas.png", .49)
        note(fig, .276, "A comparison at the same annual rainfall",
             "Across 10,252 cells averaging 850 to under 860 mm per year, the interannual standard deviation (SD)\n"
             "of the longest dry spell ranged from 4.68 to 7.86 days for the central 90% of cells. Annual rainfall\n"
             "alone tells us little about how consistently a site experiences long dry periods.")
        note(fig, .171, "What the maps represent",
             "CHELSA daily v2.1 supplied 10,957 days of mean, minimum and maximum air temperature and\n"
             "precipitation on a 30 arc-second grid. A dry day has less than 1 mm of precipitation. A frost day\n"
             "has a minimum below 0 °C. These maps describe exposure. Species responses require separate evidence.")
        finish(pdf, fig, [("Baseline results", "results.md"), ("Guide to all 51 maps", "variables.md"),
                          ("Ecological rationale", "thesis-notes.md")])

        fig = page(2, "Which measures track local weather?",
                   "Against KNMI stations, CHELSA tracked warmer and cooler years closely. It underestimated\n"
                   "the hottest day and recorded too few frost days. Annual rainfall was high even as peak rain was low.",
                   "results/1990-2019/stations.png", .437)
        note(fig, .33, "Station averages above, year-to-year agreement below",
             "Each point above represents one station. The maps show CHELSA minus KNMI. Below, bias is the\n"
             "median station difference and r is the median correlation across years within a station.")
        for i, row in enumerate([
            ("Annual quantity", "Sites", "Bias", "Temporal r", "SD ratio"),
            ("Mean air temperature", "31", "+0.17 °C", "0.99", "0.97"),
            ("Hottest day", "31", "−1.91 °C", "0.90", "0.98"),
            ("Frost days", "31", "−11.93 days", "0.94", "1.05"),
            ("Precipitation total", "29", "+53.57 mm", "0.94", "0.97"),
            ("Longest dry spell", "29", "−2.93 days", "0.75", "0.88"),
            ("Wettest day", "29", "−9.04 mm", "0.49", "0.58")]):
            for x, value in zip([.055, .41, .5, .69, .86], row):
                fig.text(x, .237-i*.0205, value, fontsize=10.6, color=INK if i else TEAL,
                         weight="normal" if i else "bold")
        fig.text(.055, .091, "SD ratio = CHELSA SD / KNMI SD. Wettest-day variability was only 58% of observed variability at the median site.",
                 fontsize=9, color=INK)
        finish(pdf, fig, [("Station methods", "results.md"), ("Observation windows", "decisions.md"),
                          ("Sensitivity checks", "results.md#similar-means-different-exposure")])

        fig = page(3, "A frost count can hide a missed late frost",
                   "Across 30 stations in the Dutch baseline, the median correlation with KNMI was 0.95 for January–June\n"
                   "frost counts and 0.23 for the last frost date. CHELSA placed that date about 16 days too early.",
                   "results/era5/minimum/frost.png", .442)
        note(fig, .326, "Where does the error appear?",
             "In 20 matched springs (1990–2006 and 2017–2019), ERA5 and CHELSA agreed on the last frost date\n"
             "in 229 of 240 station-years. They matched KNMI in 68 and 70, respectively. A single missed night\n"
             "can shift the date by weeks. Validate that date before using it to estimate frost risk after leaf-out.")
        note(fig, .222, "Annual counts tell a similar story",
             "Across 586 complete station-years at 35 sites, ERA5 missed 12.63 frost days per year and CHELSA\n"
             "missed 12.81 on average. Changing the ERA5 day boundary changed which product performed better.\n"
             "The deficit is visible in ERA5, but we cannot isolate the effect of downscaling from these data.")
        note(fig, .130, "Session 2  /  Find faster ERA5 access",
             "Check Copernicus against NCAR on overlapping hours. Other ERA5 fields cover only 2017–2019 here.")
        finish(pdf, fig, [("ERA5 comparison", "era5-results.md"), ("Source and timing", "era5.md"),
                          ("Other products", "downscaled-products.md")])


if __name__ == "__main__":
    build()
