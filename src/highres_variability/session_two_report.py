"""Generate the Session 2 research report from the matched station tables."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

from .session_two import OUT

INK, GREEN, RUST, PAPER = "#173444", "#007669", "#ba4927", "#fbfaf6"
NAMES = dict(temp="Mean temperature", hot="Hottest day", cold="Coldest night",
             frost="Frost days", summer="Days above 25 °C", rain="Annual precipitation",
             rx1="Wettest day", rx5="Wettest five days", dry="Longest dry spell")
BASE = "https://github.com/NSkyllas/highres-variability/blob/pilot/"


def page(n, title, lead):
    fig = plt.figure(figsize=(10, 11), facecolor=PAPER)
    fig.text(.065, .945, "HIGHRES VARIABILITY    /    SESSION 2     •     NETHERLANDS    1990–2019",
             color=GREEN, weight="bold", size=10)
    fig.text(.065, .88, title, size=23, weight="bold", color=INK)
    fig.text(.065, .845, lead, va="top", fontsize=12, linespacing=1.45, color=INK)
    fig.text(.065, .032, "20 DEC 2026     /     METHODS AND DATA", color=GREEN, size=9, weight="bold",
             url=BASE+"docs/session-2.md")
    fig.text(.935, .032, f"0{n}    /    04", color=GREEN, size=10, ha="right")
    return fig


def note(fig, top, heading, body):
    fig.text(.065, top, heading, va="top", size=14, color=GREEN, weight="bold")
    fig.text(.065, top-.032, body, va="top", size=11, linespacing=1.45, color=INK)


def axis(fig, pos):
    ax = fig.add_axes(pos, facecolor=PAPER)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, labelcolor=INK)
    ax.set_axisbelow(True)
    ax.grid(color="#dce4e1", lw=.8)
    return ax


def export(pdf, fig):
    pdf.savefig(fig)
    plt.close(fig)


def build():
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK})
    s = pd.read_csv(OUT/"summary.csv").set_index("metric").loc[list(NAMES)]
    Path("reports").mkdir(exist_ok=True)
    with PdfPages("reports/highres_report_session2_v1_2026-12-20.pdf", metadata={"Title": "Which climate exposures can we trust? | Session 2"}) as pdf:
        fig = page(1, "Which exposures do the grids capture?",
                   "Annual means tracked Dutch stations closely. The wettest day varied much less in both grids\n"
                   "than at stations. For the coldest night, a handful of suspect values changed the conclusion.")
        for i, (metric, label, limits) in enumerate([
                ("pearson", "Year-to-year correlation", (.2, 1.05)),
                ("sd_ratio", "SD relative to KNMI", (.45, 1.35))]):
            ax = axis(fig, [.31+i*.342, .422, .275, .286])
            y = np.arange(len(s))
            a, b = s["era5_"+metric], s["chelsa_"+metric]
            ax.hlines(y, a, b, color="#839697", lw=1.6)
            ax.scatter(a, y, s=80, facecolors="none", edgecolors=GREEN, linewidth=1.8, label="ERA5", zorder=3)
            ax.scatter(b, y, s=24, marker="D", color=RUST, label="CHELSA", zorder=4)
            ax.set_yticks(y, list(NAMES.values()) if not i else [""]*len(s))
            ax.invert_yaxis()
            ax.set_xlim(limits)
            ax.axvline(1, lw=1, color=INK)
            ax.set_title(label, fontsize=12, weight="bold", pad=12)
        ax.legend(ncol=2, loc="upper right", bbox_to_anchor=(1, 1.36), frameon=False)
        note(fig, .355, "Read the two measures together",
             "The left panel asks whether high and low years coincide. The right compares interannual standard\n"
             "deviations (SD). A ratio of 1 means equal variability. Both grids tracked frost counts well, but each\n"
             "missed about 11–12 frost days per year at the median station.")
        note(fig, .215, "How we compared the records",
             "For each measure, we used identical complete years in KNMI, ERA5 and CHELSA at each station.\n"
             "We calculated statistics within sites, then took the median over 31 temperature or 29 precipitation\n"
             "stations with at least 20 years. ERA5 uses midnight UTC and bilinear sampling after aggregation.\n"
             "The station represents a point. The grids represent areas at different scales.")
        export(pdf, fig)

        fig = page(2, "Rainfall totals hide weaker extremes",
                   "CHELSA improved the year-to-year agreement for precipitation compared with ERA5. Even so,\n"
                   "its median bias was +54 mm for annual totals and −9 mm for the wettest day.")
        sites = pd.read_csv(OUT/"stations.csv")
        for i, (k, title) in enumerate([("rain","Annual total"), ("rx1","Wettest day"), ("rx5","Wettest five days")]):
            g = sites[sites.metric == k]
            ax = axis(fig,[.085+i*.304, .50, .235, .204])
            bound = 1.08*g[["knmi_sd","era5_sd","chelsa_sd"]].max().max()
            ax.plot([0,bound],[0,bound],color="#8a999b",ls="--")
            ax.scatter(g.knmi_sd, g.era5_sd, edgecolor=GREEN, facecolor="none", label="ERA5")
            ax.scatter(g.knmi_sd, g.chelsa_sd, marker="D", s=15, color=RUST, label="CHELSA")
            ax.set(xlim=(0,bound), ylim=(0,bound), xlabel="KNMI SD (mm)")
            ax.set_title(title, fontsize=12, weight="bold", pad=12)
            if i == 0:
                ax.set_ylabel("Grid SD (mm)")
        ax.legend(loc="upper right", bbox_to_anchor=(1,1.52), ncol=2, frameon=False)
        note(fig, .40, "Each point compares one station with its grid estimate",
             "Below the diagonal, the grid underestimates year-to-year variability. For wettest-day totals, the\n"
             "median SD ratio was 0.56 for ERA5 and 0.58 for CHELSA. Longest dry spells also varied too little,\n"
             "with ratios of 0.76 and 0.88. A dry day receives less than 1 mm of precipitation.")
        note(fig, .25, "Does the precipitation source matter?",
             "We compared Copernicus hourly totals with integrated NCAR forecast rates for 2017–2019. Only\n"
             "42 of 291,270 grid cell-days changed dry-day classification. The longest annual dry spell was\n"
             "unchanged in every cell-year. We used Copernicus totals for the full record. This check covers\n"
             "two deliveries of ERA5 and does not establish accuracy against observed storms.")
        export(pdf, fig)

        fig = page(3, "One night distorts 30 years of cold extremes",
                   "On 9 March 2007, the median CHELSA minimum at 35 station locations was −25.1 °C.\n"
                   "The median KNMI observation was +3.6 °C. The discrepancy is visible in the annual series.")
        a = pd.read_csv(OUT/"annual.csv")
        g = a[(a.metric == "cold") & a.station.isin(sites[sites.metric=="cold"].station)].dropna()
        annual = g.groupby("year")[["knmi","era5","chelsa"]].median()
        ax = axis(fig,[.125,.48,.80,.23])
        for k, color, label, style in [("knmi",INK,"KNMI","-"),("era5",GREEN,"ERA5","-"),("chelsa",RUST,"CHELSA","--")]:
            ax.plot(annual.index, annual[k], color=color, label=label, ls=style, lw=1.8)
        ax.scatter(2007, annual.loc[2007,"chelsa"], s=33, color=RUST)
        ax.set_ylabel("Coldest night (°C)")
        ax.set_xlim(1990,2019)
        ax.set_xticks([1990,1995,2000,2005,2010,2015,2019])
        ax.legend(ncol=3, loc="upper right", bbox_to_anchor=(1,1.31), frameon=False)
        note(fig, .413, "Median across stations with a complete year",
             "On six other dates in early 2007, the daily maximum fell below the minimum in every Dutch land cell.\n"
             "All eight suspect 2007 grids matched fresh reads of the published files. We also found smaller\n"
             "inversions on five dates in 2002 and one in 1991. The production cause remains unknown.")
        note(fig, .264, "What changes if we omit only 9 March 2007 from all three records?",
             "For the coldest night, CHELSA’s median temporal correlation rose from 0.51 to 0.88. The median\n"
             "root mean square error fell from 4.30 to 2.92 °C. Its SD ratio fell from 1.27 to 0.87. Omitting all of 2007\n"
             "gave a similar result. We retained the original record and kept both sensitivity runs separate.\n"
             "Check the flagged dates before using any minimum-temperature extreme from this baseline.")
        export(pdf, fig)

        fig = page(4, "When does the climate day begin?",
                   "We compared three ways of grouping hourly ERA5 intervals. The closest match to CHELSA\n"
                   "changes during 2007, even after excluding the flagged variable-days.")
        h = pd.read_csv(OUT/"windows_without_flags.csv")
        for i, (v, label) in enumerate([("tasmin","Minimum"),("tasmax","Maximum")]):
            ax = axis(fig,[.185,.60-i*.155,.735,.108])
            g = h[h.variable==v]
            for k, c, name in [("-1",GREEN,"23 UTC previous day"),("0","#8e8d9c","00 UTC"),("6",RUST,"06 UTC")]:
                ax.plot(range(36),g[k],color=c,label=name,lw=1.7)
            ax.axvspan(11.5,23.5,color="#ece4ce",alpha=.6,zorder=-2)
            ax.set_xlim(-.5,35.5)
            ax.set_ylabel(label+"\nMAE (°C)",rotation=0,ha="right",va="center",labelpad=9)
            ax.set_xticks([0,6,12,15,18,24,30],["Jan 06","Jul","Jan 07","Apr","Jul","Jan 08","Jul"] if i else [""]*7)
            if not i:
                ax.legend(ncol=3,loc="lower center",bbox_to_anchor=(.5,1.02),frameon=False)
        note(fig,.37,"Lower mean absolute error (MAE) means closer agreement with CHELSA",
             "Both extremes favoured the previous-day 23 UTC start in every month of 2006 and 2008. In 2007,\n"
             "06 UTC fit best in 11 months. April resembled the adjacent years. We kept midnight UTC as the\n"
             "common reference. Agreement between products cannot identify the exact production code.")
        note(fig,.222,"What this means for ecology",
             "Across 30 stations, median correlations with KNMI were about 0.95 for January–June frost counts,\n"
             "but only 0.21 for ERA5 and 0.24 for CHELSA for the last frost date. Validate the date itself before\n"
             "using it to describe risk after leaf-out. The next test is whether nearby stations within one ERA5\n"
             "cell show the local differences predicted by CHELSA.")
        export(pdf, fig)


if __name__ == "__main__":
    build()
