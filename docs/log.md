# Research log

## 19 December 2026 · Netherlands benchmark

On four threads the January 2017 trial retrieved all 124 daily subsets in
4.21 s with 15,816,157 bytes of successful HTTP response bodies. The cache
occupied 3.4 MiB. Linear extrapolation suggests about 5.6 GB of transfer
for 30 years, subject to seasonal compression and network variability.
All 193,536 raw cells for 1 January mean temperature matched a Rasterio
window from the full global TIFF. The native grid includes sea cells.
The KNMI service rejected a single all-station 30-year query. A one-year
request succeeded.

## 19 December 2026 · Development subset

The remaining 2017–2019 requests transferred 574,865,473 bytes in 142.72 s.
The complete pilot contains 4,380 variable-days and 66,509 land cells.
All exported grids passed a read-back comparison. The development atlas
shows abrupt boundaries in dry-spell duration. Check sensitivity to the
1 mm cutoff and compare station spell lengths before interpreting these edges.

## 19 December 2026 · Station pilot

The 2017–2019 comparison yielded 30 land stations for temperature and
29 for precipitation. Median station biases were +0.15 °C in daily mean
temperature, +1.44 °C in daily minimum temperature and −17.3 frost days
per year. These are development diagnostics. Check the full baseline and
daily observation windows before interpreting the frost discrepancy.

## 19 December 2026 · Diagnostics

Completed 30 annual KNMI daily files and 30 five-station hourly files.
The KNMI hourly service applies the requested start and end hours to every
day. Requesting through hour 24 and trimming the final day locally retains
both 24-hour windows. Exercised station bias maps, annual time series and
the predictor correlation figure with the development data.

## 20 December 2026 · Baseline

All 43,828 CHELSA variable-days were retrieved. Successful response bodies
totalled 5,873,999,442 bytes across the benchmark, pilot and remaining years.
The compressed cache occupied approximately 1.3 GiB. Processing yielded
30 annual arrays, 51 derived GeoTIFFs, the atlas and station diagnostics.
The 1 mm dry-spell calculations matched on both passes for all years.
Read the [results](results.md) before interpreting temperature minima.

## 20 December 2026 · ERA5 retrieval

The GDEX server signalled a connection limit during testing. The downloader
uses one active request with backoff. A January 2017 smoke test covered all
four fields. The gridded forecast precipitation totals showed larger daily
timing discrepancies than expected. Check alternative UTC windows before
attributing any apparent precipitation improvement to downscaling.

## 20 December 2026 · First matched ERA5 year

For 2017, 30 land stations have complete temperature records and 29 have
complete precipitation. The first comparison revealed that two short-record
stations were being dropped when attaching coastal distances. Recomputed
distances for all 51 station coordinates and made missing matches an error.
This did not affect the 30-year validation, which has a 20-year minimum.

For 2017 alone, midnight-based bilinear ERA5 and CHELSA both averaged 14.27
fewer frost days than KNMI. With the 06 UTC definition ERA5 averaged 11.97
fewer. Mean signed differences can mask offsetting site differences. Extend
across years and compare both sampling methods before interpreting.

## 20 December 2026 · Counts and dates

Following the thesis discussion of phenology, compared the number of frost
days with the date of the final frost using the same January–June windows.
Date agreement was substantially weaker. The station table keeps missing
frost events distinct from missing observations.

## 20 December 2026 · Final coverage

All four CHELSA fields cover 1990–2019. ERA5 forecast minima cover
1990–2006 and 2017–2019 for the [extended comparison](era5-results.md#annual-frost-counts-across-20-years).
The ten intervening years are excluded. The common ERA5 comparison across
temperature and precipitation covers 2017–2019. No values were imputed.

## Session 1 close · 20 December 2026

ERA5 retrieval stopped at 668 of 2,523 files, including the preceding
December boundary files. January 2007 is cached but contributes no complete
year or spring. The [illustrated report](../reports/highres_report_session1_v1_2026-12-20.pdf) uses the
verified periods above. Rebuild it with
`python -m src.highres_variability.session_one` using the committed figures.
[Faster ERA5 access](session-2.md) is the next priority.

## 20 December 2026 · Session 2 close

Published the [four-page report](../reports/highres_report_session2_v1_2026-12-20.pdf) and [full station comparison](session-2.md).
Earth Data Hub supplied all forecast extrema and Copernicus supplied hourly
temperature and precipitation totals throughout the baseline. The project’s
NCAR user service was disabled after verification. Its cache remains available.
The original CHELSA layers are retained with a warning about the flagged
temperature dates. No flagged day has been silently corrected.

## 20 December 2026 · Session 3 close

The [network inventory](session-3.md) established support before scoring.
Manual KNMI precipitation observations provided 375 pairs within 81
ERA5 cells. Temperature pairs covered different cells only. The
[report](../reports/highres_report_session3_v1_2026-12-20.pdf) shows results by measure and distance.
All ten tables reproduced byte-for-byte from cached data. The
[12-site selection](../results/session-3/pilot.csv) precedes distribution
modelling. Check station histories before interpreting local trends.

## 2026-12-20 · Session 3 extension

Completed the [daily grid comparison](session-3-extension.md), checked 120 daily arrays and raster alignment, and inspected a KNMI Tg1 sample. All 35 tests passed.

## 2026-12-20 · Session 4 interim results

[Station, scale and seasonal analysis](session-4.md) completed. The official four-product sample covers 20 dates. Full baseline retrieval continues via the registered KNMI service.

## 2026-12-20 · Session 5

Completed [Dutch daily sequence tests](session-5.md), checked frost-window and hybrid precipitation calculations and documented network prerequisites. No additional study region was selected. Session 4 continues independently.

## 2026-12-20 · Session 6

Completed the [daily network audit](session-6.md) and four-page report with 495 Swiss station files, Austrian combined records and Dutch stations and gauges. Verified 375 same-cell manual Dutch pairs. All 53 tests passed. Session 4 continued independently.

## 2026-12-21 · Alignment review after Session 10

The [official 18-session plan](roadmap.md) supersedes the earlier session numbering for future work. The [Session 10 atlas](session-10.md) provides mapped exposure summaries and station checks. It does not complete the four distribution studies. The work fits the scope of calculating, analysing and validating existing products.

Session 11 starts with daily weather distributions and should check the status of the outstanding Session 4 KNMI grid comparison. Sessions 12–14 retain the annual-series, event-catalogue and joint-window work. Session 15 tests mapped contrasts against observations before geographical expansion.

## 2026-12-21 · Session 11 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [Type I results](session-11.md). The four local NetCDF files preserve 365-day curves at three widths with support counts and separate wet-day intensity. Eight GeoTIFFs cover four example dates. The [manifest](../results/session-11/manifest.csv), paired year intervals, held-out tests, flag audit, station contrasts and [illustrated report](../reports/highres_report_session11_v1_2026-12-21.pdf) cover the planned outputs. All 76 tests passed. Every station export matched its calculation cache and the ZIP passed verification.

The work calculates and validates existing products. Only four Swiss and five Dutch sites qualified for the separate reserved-site test. Broader observational contrasts remain for Session 15. The official KNMI grid comparison from Session 4 stays open because continuous coverage reached only 1 April 2001 at the archive check. Recheck coverage during Session 12 closeout. No dependency on that archive prevents the next step.

Next is Session 12, Type II exposure distributions. Retain the original dates and quality flags when converting daily records into annual and seasonal series. Confirm agreement with Session 10 before interpreting distribution tails.

## 2026-12-21 · Session 12 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [Type II results](session-12.md) and [report](../reports/highres_report_session12_v1_2026-12-21.pdf). Preserved all 207 indicators for 135,917 native CHELSA cells and six series at 115 station locations. Read back the three NetCDF files, reconciled 1,212 baseline bands per country and verified coverage of 1,899 additional bands per country. The [manifest](../results/session-12/manifest.csv) identifies 79 data files. The local ZIP passed integrity checks and all 80 tests passed.

The project still analyses existing products and keeps exposure separate from biological effects. The common-year comparisons distinguish errors in magnitude from agreement on severe years. Product comparisons are limited to station locations. Session 15 retains the paired spatial validation. Continuous coverage across all four KNMI grids reached 18 May 2001 at the check. The download remains active. Recheck during Session 13 and finish the outstanding Session 4 comparison when coverage permits.

Session 13 remains the next objective. The relatively weak agreement on years with exceptional daily precipitation makes checking individual event dates, duration and severity particularly relevant.

## 2026-12-22 · Session 13 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [Type III results](session-13.md) and [report](../reports/highres_report_session13_v1_2026-12-22.pdf). The catalogues retain onset, end, duration, severity, waiting time, interruptions, cross-year spells and open boundaries for 586 million native CHELSA events and 3.1 million station-series events. Missing records are separate from event absence. Distributions, date agreement and seasonal summaries are all covered. Frost, warm, dry and wet runs reconcile with Session 12. The [manifest](../results/session-13/manifest.csv) lists checksums and all 86 tests passed.

The work remains within analysis and validation of existing products. Two limits stay visible. Product comparisons other than CHELSA are at station locations only, and detection has no chance baseline. Session 15 should add one before event types are ranked. The mapped contrasts between cells with similar climates are smaller than station errors and also await Session 15.

The KNMI grid download is active, with all four variables continuous through 26 April 2017 at the check. The Session 4 comparison starts automatically when it completes and needs review before that session closes.

Session 14 remains the next objective and its plan still fits. CHELSA places the last Dutch frost about two weeks early on average, so frost after warming needs observed comparisons from the start. Moisture windows should use thresholds of at least 1 mm.

## 2026-12-22 · Session 14 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [Type IV results](session-14.md) and [report](../reports/highres_report_session14_v1_2026-12-22.pdf). Paired dates and daily order are preserved throughout. Frost after warming, rain after drought, hot and dry conditions, and uninterrupted 7-, 14- and 21-day windows are covered, with fixed and moving starts, interruptions, overlapping starts, distinct spells and threshold sensitivity. Native CHELSA fields cover both countries. Session 5 window counts reproduced exactly and all 90 tests passed.

The work stays within analysis and validation of existing products. Input swaps and shuffled years diagnose errors without correcting any product. Limits remain visible. Other products are at station locations only, thresholds have no species calibration, Swiss cue results cover mainly lower elevations, and E-OBS is not independent of the stations.

Joint detection now has a chance expectation. Session 13 single-event detection still lacks one and stays with Session 15. The KNMI grid download is active, with all four variables continuous through 20 June 2017. The Session 4 comparison needs review when it completes.

Sessions 11–14 complete the distribution framework. Session 15 remains the next objective and its plan fits the evidence. It should test local contrasts from observed station pairs, where hot and dry days look recoverable and 14-day windows do not.

## 2026-12-22 · Session 15 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [results](session-15.md) and [report](../reports/highres_report_session15_v1_2026-12-22.pdf). Stations were matched on observed means over common years. Differences in variability, extremes, persistence and sequence were quantified, and products were tested on size, sign, rank and timing. Uncertainty, matching sensitivity and the limits of station density are reported. The [protocol](session-15-protocol.md) was committed before scoring and lists later additions. All 96 tests passed.

The central claim needs narrower wording. Similar averages hide lasting differences in both countries. CHELSA convincingly recovers two of six in the Netherlands, where ERA5 does equally well, and none of eight in Switzerland. The Session 13 chance baseline is now complete.

The work stays within analysis and validation. Two limits remain visible. Few pairs share no station or lie within 50 km, and repeatable differences may include instrument or exposure effects.

The KNMI grid download is active, with all four variables continuous to late August 2017 at the check. The Session 4 comparison still needs review when it completes.

Session 16 remains the next objective. Its screening should favour dense networks with many nearby stations at similar averages, since that limited this session more than the number of stations. Review storage before downloading anything for a new region.

## 2026-12-22 · Session 15 extension, pairs across countries

At the user's request, added Dutch–Swiss pairs with rules committed before counting or scoring them. The main results are unchanged. Only 17 pairs with three Swiss stations qualify, so no measure can be judged under the protocol. The looser rule with 76 pairs shows that CHELSA recovers the contrast in warm days, misses the one in hot, dry days and exaggerates the one in frost. All 97 tests passed.

For Session 16, screen regions by how many stations match existing ones on annual averages. Test map transfer between regions separately from contrasts within them, since the hot, dry-day map worked within the Netherlands but not between the two countries.

## 2026-12-22 · Synthesis A closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [results](synthesis-a.md), [method guide](chelsa-method.md) and [report](../reports/highres_report_synthesis-a_v1_2026-12-22.pdf). The papers and code were read and saved outside Git. Predictions were committed before testing. Three of five checks missed a limit set in advance, two narrowly, so explanations that need them are labelled consistent and not confirmed. Every session has an explanation and a label. One planned split in the rain test was not done.

The work found a fault in the published CHELSA temperatures from 3 September to 22 December 2016. It affects Swiss temperature variability in Sessions 7–15 and little else we checked. Earlier numbers are unchanged and carry a warning. Whether to exclude 2016 and recalculate them awaits the maintainer's decision.

The work stays within analysis and validation of existing products. The Session 4 comparison still waits for the KNMI download, which is active.

Session 16 remains the next objective and its scope fits. Screen any new mountain region for the 2016 fault first, and check the height correction by day before using a new CHELSA variable or region.

## 2026-12-22 · Swiss temperature without 2016

At the maintainer's request, recalculated the affected station results of Sessions 7–15 and the Swiss temperature maps of Sessions 10 and 12 without 2016. Three conclusions change, all on year-to-year variability. Averages, frost, events and joint conditions hold. On the original pairs, Session 15 now shows 7 instead of 8 lasting Swiss differences. See the [comparison](without-2016.md).

A daily check of the published files found the same 107 affected days in five mountain regions, and the same fault on eight days in 2002. A [note to the CHELSA authors](note-to-chelsa-authors.md) is drafted and has not been sent.

The maps of Sessions 11, 13 and 14 were not rebuilt. Session 16 remains next, and Session 17 should use the version without 2016 for Swiss temperature.

## 2026-12-22 · Session 16 closeout and alignment review

Reviewed the [official plan](roadmap.md) against the [results](session-16.md) and [report](../reports/highres_report_session16_v1_2026-12-22.pdf). Eligibility was fixed before the audit and predictions before scoring. Germany qualified with four variables. France failed that standard and entered only through minimum, maximum and rain, a test agreed beforehand. Variability, extremes, spells, joint conditions, events and similar-average pairs were repeated where the data allow.

Of 17 method predictions in the new regions, 15 held. The two failures, both in France, mostly disappear with ERA5's own surface height, a check added after scoring. The expectation that German pairs behave like Dutch ones was wrong. Rules from averages failed in 18 of 20 cases.

Open items stay visible in the roadmap: dense-gauge analyses, Mediterranean daily means, regions outside Europe, and new maps. The work stays within analysis and validation. The Session 4 comparison still waits for the KNMI download, which is active.

Session 17 is next and its scope fits. It should separate ERA5 errors from those CHELSA adds using ERA5's surface height, and consider event thresholds relative to local climate.

## 2026-12-22 · Session 4 closeout and alignment review

The official KNMI archive finished downloading, with all 43,828 daily files. Checked it against the raw files and without 2016, and completed the [results](session-4.md) and [report](../reports/highres_report_session4_v1_2026-12-22.pdf). An independent reader checked the PDF. Its main points were unanswered titles, unexplained terms and choices, and too strong wording on gridding. These were fixed. The automatic tables and maps had been committed before this review by mistake, and passed it unchanged.

The maintainer decided that stations are the main reference in every country. The Dutch labels of Session 17 therefore stand and are no longer provisional. The maps give the same label in 39 of 48 cases. The largest difference is the amount of rain. (With the later rule for amounts, the size of the error gets the same label for 16 of 17 measures.)

Session 17 remains in progress and its scope fits. JRA-3Q is still downloading. The maintainer cancelled the ERA5 ensemble. The effect of gridding joins the Session 17 report.

## 2026-12-22 · Session 17 draft

The three-way comparison of reanalyses was completed with 2019. The maintainer discussed the results on monthly data, heat, failed predictions and reanalyses, agreed with the main message and outline, and asked for the full draft. The [report](../reports/highres_report_session17_v1_2026-12-22.pdf) has 13 pages, with a [guide](session-17.md), a [parameter register](parameters.md) and a [dataset list](datasets.md). An independent reader checked the PDF, and [its points](feedback/session-17-reader.md) were handled. Other readings are marked as proposed. The session stays open until the maintainer has read the report. Eleven licences still need checking before anything derived from those datasets is shared.

The maintainer found the report too much like slides. The same text is now an A4 report of 10 pages, and the guide is an A4 PDF too. No result or sentence changed; references to pages became references to sections.

## 2026-12-29 · Design day, no calculations

Agreed a [core set](core-set.md) of four variables, seven annual metrics, two local limits and four summaries, linked to the maintainer's earlier papers. Wrote and checked the [bioclim protocol](bioclim-protocol.md) against CHELSA's page, code and papers; it is paused until GeeseWind is finished and the data cache moves here from the maintainer's ThinkPad. Planned iteration 2 in the [roadmap](roadmap.md): the core in full, bioclim in less detail, and daily distributions with their order beneath the core. The science skills now come from the maintainer's fork through a daily update PR. All 131 tests pass on this machine.

Sketched both iteration-2 summary figures in `results/iteration-2/`. The cascade grid, from the Session 17 tables, now has its rows grouped by variable. The distributions figure uses invented data until the daily cache is here.

Matched our reference stations to the official E-OBS v33.0e station lists. E-OBS contains almost all Dutch and German reference stations, so its small errors there are circular; in Switzerland and France about 110 of ours are not in E-OBS, which allows a fair test of gridding in iteration 2. The cascade caption says so.

Found the 150 GB data cache on the ThinkPad. The maintainer moved the iteration-2 calculations ahead of GeeseWind and Session 18. Wrote the protocols for layers 1 and 3, and started copying the station data here.

Layer 1 of iteration 2 calculated at stations (`core`): seven metrics, two limits and four summaries for ten daily and two monthly products in four regions. A second route against Session 17 matches. The first run exposed the known early-2007 CHELSA grids again; temperature now leaves out 2007, and 2002 and 2016 in Switzerland (post hoc, in the protocol). Four of eight predictions hold. Layer 3 calculated (`weather`): daily departures, rain frequency and amount, order, and links to the core. Three of seven predictions hold. Layer 2 calculated (`bioclim`): the 19 bioclimatic variables at stations for CHELSA, ERA5, TerraClimate and WorldClim, averages and yearly values. Four of seven predictions hold.

## 29 December 2026 · Figure 1b and the map code

- Figure 1b ([figure-1b-environments.png](../results/iteration-2/figure-1b-environments.png)): Figure 1's daily distributions at three stations, one per environment, chosen by the rule committed in the [weather protocol](weather-protocol.md) before drawing: Valkenburg (Netherlands), Piz Corvatsch (3,294 m, Switzerland), Mandelieu-La Napoule (Mediterranean coast). Columns: minimum and the frost line, April–September maximum and the hot-day limit, wet-day rain and the heavy-rain limit. Shown without interpretation yet.
- `core_maps.py` now works one variable at a time, so that Swiss daily files can be copied, processed and deleted in batches; its percentile limits are computed by blocks of cells. Re-run for the Netherlands: all 76 layers match the first run (largest change: BIO8 median 16.40 → 16.38 °C). Dutch maps in `results/iteration-2/maps-NLD/`. Swiss tasmin and tasmax are processed; rain and mean temperature follow.
- Swiss maps done (`results/iteration-2/maps-CHE/`, 76 layers, `summary.csv`, two atlases), from the Session 10 land-pixel files copied from the ThinkPad in two batches of about 3 GB; each batch was deleted from the VPS after processing. Temperature and bioclim leave out 2002, 2007 and 2016. No maps for Germany or France: there are no CHELSA grids for them in the cache.
- Checked iteration 2 against every iteration-1 method. The maintainer chose thirteen to repeat as explanations of CHELSA, without new variables; merged into five analyses with a [protocol](explaining-protocol.md) committed before calculating.
- Explaining analyses calculated (`explaining.py`, `results/iteration-2/explaining-*.csv`): 8 of 17 predictions hold. Side check of our bioclim definitions against the official CHELSA V2.1 and WorldClim 2.1 layers (`bioclim_side.py`): they agree once CHELSA's BIO4 is divided by 100.

## 30 December 2026 · Iteration 2 report

- Calculations of iteration 2 complete. [Report for discussion](iteration-2.md) ([PDF](../reports/highres_report_iteration2_v1_2026-12-30.pdf)): 19 of 39 predictions held. An independent reader checked the rendered pages; its points (wrong BIO2 summary, undefined summaries, unlabelled numbers, the KNMI maps' circularity, captions) are applied in this version.
- Full VPS data cache backed up to the ThinkPad (`~/data/highres-vps-2026-12-30/`) before deleting WorldClim and daily files from the VPS.
- Stopped for the night. Open: discuss the report; the duplicate check of the ThinkPad backup folder (running; deletes only byte-identical copies of `~/data/highres`); papers to download by hand (roadmap list, now including Fortini 2023 and Shin 2025 from Springer); the note to the CHELSA authors, unsent; checking the list of other products that publish bioclim variables (about ten), offered.
- Report figures: six result figures, one per results section (`iteration2_results.py`, `results/iteration-2/figure-r*.png`), and Figures 1, 1b and 2 now sit in the Markdown itself, so GitHub and the PDF show the same pages. The PDF renderer takes figures and captions from the Markdown. The new figures have not yet been through the independent reader.
- ThinkPad duplicates: 46,349 byte-identical files (2.5 GB) removed from the backup folder; 25 files kept there (unique or different). Nothing in `~/data/highres` changed; it holds about 193 MB of internal duplicates, listed, not deleted.

## 30 December 2026 · Feedback round on the iteration 2 report

- The maintainer is reading version 1 ([feedback log](feedback/highres_report_iteration2_v1.md)). Nineteen points agreed so far: predictions only for the explanations; a strict core of six measures, with frost days and the local limits moved to layer 3 (exposure metrics); the change between halves as the measure of change, with the trend as a sensitivity check; both local limits at the 95th percentile within April–September; a table of the evaluated products; two map regions; a stated reason for every methodological choice, including the four regions. Recorded in core-set, the protocols, parameters and decisions.
- Points 8 and 9: the error measure (mean absolute error ÷ the SD between years) keeps its form, now with written reasons; physical units beside every scaled error; for the mean, the error also against the spread between places; the correlation of annual values added back; no RMSE. Every statistical measure is described where it first appears, with formula and motivation; the skill rule waits in [skill-changes-pending](feedback/skill-changes-pending.md) until the round closes.
- Point 10: each section and explaining analysis opens with an interpretive paragraph (the finding, what it means for a user, tested and untested explanations labelled), at the depth of the layer 1 draft; more words, not more numbers. Skill rule held with point 9.
- Point 11: the product table also shows spatial resolution, time step (daily, monthly, 30-year climatology), period, and what each product is used for here, with its reason.
- Point 12: each kind of product (30-year climatology, monthly, daily) is introduced with how ecologists use it and why it is in the study; the three summaries map onto the three uses. Skill rule held.
- Point 13 (the agent's pushback on length): measures and products are explained once, in a short "How to read this report" section near the start; the long interpretation stays in the section openings; the "most used layers" claim needs a source.
- Point 14: Figures R1 and R4 get a linear axis (0–3, off-scale values as labelled arrows); R3 keeps its log axis for ratios.
- Point 15: the wet-day ratios were checked and are right; version 2 gives them in days per year (about 30–55 more wet days) with a small table.
- Point 16: Figure R4 gets a rain row; CHELSA's daily rain behaves like ERA5's days scaled to CHELSA's monthly totals, so its rain gains and losses sit in the monthly totals.
- Points 17 and 18: "precipitation" throughout (CHELSA and the gauges give rain and snow together; CHELSA has no snowfall); a small check of whether CHELSA's wet bias is larger in winter and at height, as a gauge-loss allowance would make it.
- Point 19: the explaining analyses stay a separate section after the layers, renamed "Why CHELSA's errors look as they do", with forward links from each layer; robustness moves out of it.
- Shared skills changed in the maintainer's fork and merged into both science repos: reports and manuscripts built and named one way, every skill change shared, separate feedback rounds for reports and manuscripts, predictions only for explanations, push back in feedback rounds, every choice has a reason.
- Reports renamed to `<project>_<kind>_<scope>_v<N>_<date>.pdf` in both repos.
- Next: when the round closes, recalculate the local limits, then write version 2 of the report.

## 31 December 2026 · Iteration 2 report, version 2

- Version 2 written from `docs/iteration-2.md`: one opening section on how to read it (regions with reasons, products by time step with the product table, measures and statistics with formulas), interpretive openings for every section and explanation, the six-measure core with the correlation and the spread scale, layer 3 in two parts, the explanations with their verdicts and close calls, what changed, limits and discussion questions.
- Independent reader: 23 pages; its points checked and applied, eight kept or left with reasons ([findings](feedback/iteration2-v2-reader.md)). Figure 2's note and Figure 1's title corrected; numbers unchanged.
- Found while writing: the R18 note "CHELSA's surplus smaller than ERA5's everywhere" holds for the year, not every season and band; corrected in the v1 log.
- The reason for the period 1990–2019 was never recorded; asked of the maintainer.
- ThinkPad: an upload-only key added (decisions, 31 December).
- Reading of version 2 started. Point 1 agreed: no full SDM in this study; add the rank agreement of 30-year values across stations ("does CHELSA rank places correctly?") and a Discussion paragraph on why constant biases cancel in a fitted SDM; a virtual-species test in Switzerland stays an option after the manuscript outline ([log](feedback/highres_report_iteration2_v2.md)).
- Library: twelve papers on how climate data change SDMs now in `~/library` (theme 07; Bazzato et al. 2025 in theme 03); seven still to download by hand ([roadmap](roadmap.md)). Publishers block scripted downloads from both the server and the ThinkPad. All papers are embedded except four files without usable text (NUCOM is a scan; Kosaka et al. 2024 has only 8 passages); OCR offered.
- Open: PR #13 in the shared skills (checks queued at GitHub); the PDFs the maintainer downloaded are still untracked in the root of the ThinkPad's repo folder.

## 31 December 2026 · Iteration 2 report, version 3

- Reading of version 2 closed with five points: CHELSA's formulas and a method figure (2), which errors matter and the delta method (3), CHELSA's future layers (4, explained now, an ISIMIP3b test as an option later), baseline error against future change and the five ESMs against all CMIP6 models (5). Evaluation J1–J12 logged and decided ([log](feedback/highres_report_iteration2_v2.md)).
- Version check: the V2.1 specification PDF was not found; papers (Brun et al. 2022; Karger et al. 2021, 2023) and CHELSA's S3 listing agree; our data confirm the structure (same shift for maximum and minimum; precipitation multiplied, a factor nudged ±13–16% a day by the wind).
- New module `uses.py`: order of places (rank correlation 0.85–0.95 for means), the +2 °C example (CHELSA 0.53–0.69 of the station's new hot days with the station's limit, 1.08–1.18 with its own), CHELSA's future layers read at the stations from S3, and the IPCC AR6 atlas ensemble. For precipitation CHELSA's present error (6–17% at a typical station) is as large as the projected change; for mean temperature it is small. The five ESMs' mean is 0.4 °C above the CMIP6 median in WCE, and they lean dry in the Mediterranean.
- Version 3 written (31 pages): how CHELSA is built in X-A with Figure R4, order of places in layer 1, BIO2 by construction, and a new section "What the errors mean for users". Independent reader: 26 points applied or noted ([list](feedback/iteration2-v3-reader.md)); one left for the maintainer: rerun X-A's height step with a fixed 6.5 °C per km.
- X-A's height step rerun with a fixed 6.5 °C per km (maintainer's request, after the reader of version 3): 79–104% of CHELSA's gain against 81–103% with Session 17's fitted rates; German mean temperature 0.79 would fail X-A2's 80%. X-A2 kept as scored, dependence stated in version 3. The fixed step matches CHELSA's coldest night at Swiss valley stations exactly (−3.5 °C).
- Skill changes from the reading of version 2 applied to the shared skills (NSkyllas/agent-baseline#14): weigh every proposal, the maintainer's or the agent's, with a verdict and a written case against; search to test, not to confirm; an explanation matched after the fact is a hypothesis until tested; speculative discussion allowed in reports and, shorter and cited, in manuscripts. Rolled out here (#8) and to arctic-geese-wind (#9); the pending list is empty.
- Reading of version 3 started. Point 1: Wood et al. (2025, HESS), the closest published comparison (CHELSA V2.1 daily, ERA5, ERA5-Land, CERRA in Swiss catchments), added to the library and to be cited ([log](feedback/highres_report_iteration2_v3.md)).
- Outside reading by ChatGPT weighed: points 2–5 logged (the organism sentence, representativeness and a correlogram by distance, compressed gradients, intervals for X-C's station pairs); the rest already in version 3 or declined with reasons; distribution-based downscaling added to the roadmap as an idea for later.
- Outside reading by Claude weighed: points 6–11 logged. X-D's spread of the SD is within sampling noise (checked by simulation: 44% normal, 62–106% for annual maxima, against 49–94% reported); X-C's real differences may count noise; the Dutch wet bias likely reflects the automatic gauges (Session 17: the KNMI map from the manual network is 53 mm a year wetter, as much as CHELSA); X-C needs height-corrected ERA5; the owners count needs an undecided class; BIO2's warning needs its order of places. Split-half reliability (odd against even years) chosen as the noise test. No manuscript outline before points 6–8.
- Two AI literature reports on CHELSA validation weighed: point 12 logged (VALUE, Dobson et al. 2026, Malle et al. 2026, CHELSA-W5E5's own limits, CHclim25, LLNL's credible-resolution finding, context papers). Library: Dobson, Malle, Davy & Kusch, Manvailer & Hamann added; six to download by hand. Note added to point 4 of version 2: a 1 km bias-adjusted test is feasible with public code (Dobson et al.).
- What the literature gives the exploration now: points 13–15 logged (VALUE's temporal and multivariable gaps in layer 3, the change between halves read as a test of a stationary bias, station height against terrain and distance to the coast); phenology (PEP725) added to the roadmap as an option; effective resolution by box size and the inversion-night check proposed, not yet decided.
- Consensus report on full-distribution downscaling weighed (1 January 2027): point 16 logged. Test of fixed against percentile thresholds with a prediction written before scoring (CHELSA's advantage over ERA5 larger on fixed thresholds, within 0.02 on percentiles); VALUE's finding on stochastic methods cited in X-C and X-D; the roadmap idea narrowed (methods exist, no gridded archive anchored to observations). Library: seven papers added (two as preprints); Rampal et al. 2025 and Cannon 2017 to download by hand.
- Gemini answer on the same question weighed: point 17 logged, CHELSAcerra-daily (CHELSA's algorithm on the CERRA reanalysis, temperature, 1985–2015) as a natural experiment for "ERA5's weather at the right height", with a prediction written before scoring; first step done the same day from the answer's references: CHELSAcerra is on S3 as daily tiled GeoTIFFs readable at points, daily mean only (so the test covers mean temperature, not the coldest night); still to check our CERRA files at the stations. The LLNL report's date corrected to December 2024 (v2). Library: 14 papers from the answer's references added at the maintainer's request (global quantile-preserving archives, CHIRTS and MoCHAT, MSWEP and a 24-product precipitation benchmark, EURO-SUPREME, multivariate bias correction, generative downscaling); MSWX and AWE-GEN-2d to download by hand.
- How full distributions are downscaled, discussed: all methods need a fine-scale reference for the distribution, which at 1 km exists only at stations (bias adjustment to CHELSA gives ERA5's distribution). A Swiss pilot added to the roadmap's distribution-based downscaling idea (stations' quantile corrections carried to held-out stations, prediction and bound from point 3's correlogram); not planned, decided after the manuscript. Which of the six families we could do noted as future steps outside this project (maintainer: the current project is validation): score what exists, then quantile mapping with MBCn, then distributional regression; analogues and weather generators not worth doing. Scope then set by the maintainer: evaluating such products belongs to this project (CHELSAcerra and CERRA in the current manuscript, the rest in a later iteration); building one is a new project. The rest repeats points 12 and 16 or is declined; no references to add.
- Data moved to the Hetzner Storage Box by the maintainer (`hetzner:projects/highres-climate/data`, 2 GB); reading through the mount is too slow for analysis, so a local copy only during an analysis (project skill, "Data"). Downloads for the next steps (maintainer's go-ahead, after a plan): Copernicus DEM GLO-90 for Switzerland (point 15a; `datasets/dem/copernicus-glo90-che/`, 89 MB, catalogued) and CHELSAcerra at the 334 stations (point 17; `point17/`, 7 MB), both by the new module `point17_archive.py`. CHELSAcerra has only days 1–17 of each month on S3 (205–206 days a year), so point 17 scores every product on those days. CERRA at the stations blocked: no CDS API key.
- Storage Box as central storage (maintainer, 1 January 2027: "We cannot rely on laptops anymore"). CERRA at the stations (point 17) downloading since 1 January with the CDS key: one request per year, because CDS allows one queued request per dataset; stopped once when the VPS disk filled (1–2 January night), resumed. Iteration 1's whole cache from the ThinkPad (156,007 files, 149 GiB) archived at `hetzner:projects/highres-climate/archive/thinkpad-cache-2027-01-01`, MD5 identical on both sides (2 January; `archive/README.md`). The library's Storage Box copy moved to `literature/library`; `inbox/` made for uploads from laptops; Storage Box snapshots daily (04:00 UTC, 10 kept).
- Next: points 6–7 (split-half tests), 8 (manual gauges), 9, 10, 11, then 2–5 and 13–17; point 12's citations go into version 4; the round stays open until the maintainer has finished reading version 3 (their decision, 1 January 2027); at closing, three decisions (recommended: the inversion-night check yes; effective resolution by box size postponed; CERRA precipitation, point 1(d), declined with a Limits sentence citing Wood et al. 2025), then the evaluation pass, approval, and code; version 4 to keep its main text from growing, new analyses in appendices unless a conclusion changes; point 17 waits for the CERRA download (iteration 1's ThinkPad files hold only six months at 115 stations). Scope: this project is validation; building a full-distribution product is a new project (roadmap). Still open: the reason for 1990–2019, seven SDM papers, six validation papers and four downscaling papers to download by hand, OCR for NUCOM and Kosaka et al. 2024, the PDFs in the root of the ThinkPad's repo folder, a note to the CHELSA authors on CHELSAcerra's missing days (18–31 of each month).
