# Analysis decisions

## 19 December 2026

- Use the CHELSA grid without resampling. Select pixel centres inside the Natural Earth 1:10m Netherlands polygon and outside mapped lakes. Retain islands within the European window. Small waterways and coastal cells remain uncertain at this scale.
- Cache raw unsigned integers with source URL and ETag. Convert tenths of kelvin to °C and tenths of mm to mm after masking 65535. Use bias-corrected precipitation only.
- Require complete daily records per annual metric and complete annual series for maps. Restrict station comparisons to common observations and compute annual metrics on complete paired years.
- Split spells and five-day precipitation windows at year boundaries. Dry means below 1 mm and frost means below 0 °C. Calculate sample SD with one degree of freedom lost and linear residual SD with two. Report precipitation CV only for positive means.
- Use annual NumPy arrays for the pilot. One variable and one year of land cells fit into memory, avoiding a distributed processing dependency. Store raw and intermediate arrays outside Git.

## Station comparisons

Treat KNMI trace precipitation (−1 in tenths of a millimetre) as zero.
Use the grid cell containing each reported station location. Keep stations
outside the land mask in the diagnostic table and exclude them from medians.
For the full baseline require at least 20 complete paired years per annual
metric or 7,300 paired days per daily metric. For the pilot require three
complete years or 1,095 days. These filters can select different stations.
Report medians across stations. Bias and quantile differences are CHELSA
minus KNMI, and SD ratios are CHELSA divided by KNMI.

## Observation windows

[KNMI daily summaries](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/daggegevens-van-het-weer)
use 00–24 UTC and temperature at 1.5 m. [CHELSA](https://www.chelsa-climate.org/datasets/chelsa_daily)
describes 06–06 UTC extrema at approximately 2 m. Compare minima of hourly
KNMI readings at 01–24 UTC and 07–06 UTC the next day for De Kooy,
De Bilt, Eelde, Vlissingen and Maastricht. Require all 24 readings in
each window and at least 350 paired days per station-year. Hourly point
samples can miss a minimum between readings. This sensitivity check
cannot reconstruct continuously measured extrema.

## Seasonal and threshold sensitivity

Use March–May, June–August and September–November for spring, summer
and autumn. Winter combines the preceding December with January and
February, giving 29 complete winters ending in 1991–2019. April through
September is a fixed warm-season proxy. Growing degree days accumulate
daily mean temperature above 5 °C across the calendar year, without an
upper cap. Neither convention represents a universal biological season.

Compare annual maximum consecutive dry days at thresholds of 0.5, 1
and 2 mm/day. File suffixes 5, 10 and 20 denote tenths of a millimetre.
Recompute the middle threshold and check exact equality with the core layers.

## Spatial comparison, 20 December 2026

Use the [paired comparison protocol](session-3.md) with at least 20
shared years, equal weights across occupied ERA5 cells for manual gauge
pairs, and equal weights per pair for the separate automatic network.
The primary manual gauge analysis assigns 08 UTC totals to the start
date and matches the ERA5 window. Keep published CHELSA labels. Show
both a zero contrast and bilinear ERA5 for same-cell comparisons. Do
not infer a minimum reliable distance from six pairs within 5 km.

## Session 4 · Separate observed and interpolated evidence

Use direct station comparisons as primary evidence. Keep exploratory IDW and official KNMI outputs separate. Hold station-years fixed in spatial scale curves. See [methods](session-4.md).

## Session 5 · Timing and observation support

Use retrospective thermal cues and calendar shifts as weather diagnostics. Keep fixed and moving starts separate. Require [Dutch-equivalent station support](network-screen.md) before selecting any additional region, including a separate gauge assessment for precipitation.

## Memory on the research laptop

The December 2026 system-wide out-of-memory event killed a separate Python workload after the KNMI service had stopped. For future high-memory work on this 7 GiB machine, check available RAM and active jobs first, run heavy stages serially, use bounded batches and apply a per-job memory limit. Preserve checkpoints when deferring work. Avoid increasing limits automatically after memory failures.

## Session 6 · Geographic eligibility

[Station coverage](session-6.md) supports a closer review of the Swiss foothills. Retain the Netherlands as the benchmark. Do not infer high-elevation coverage from national station density.

## Session 10 · Preserve existing climate products

Limit the project to analysis, calculation and validation. No new or improved downscaling method is an objective. Preserve the source data and report flagged dates and sensitivity separately. Hold the full atlas outside Git. Treat the core set as a starting point for regional screening. The comparison of empirical summaries with climate means is descriptive.

## Session 11 · Calendar support and validation

Retain 31 days as the reference window and compare 15 and 61 days. Keep temporal holdout scores separate from same-day agreement and the fold 0 station check. Use the same variable-specific dates for matched distributions, with wet-day conditioning specific to each source. Preserve raw estimates and counts, flag inadequate support and show year-block uncertainty separately from historical weather percentiles. See [Session 11](session-11.md).

## 2026-12-21 · Type II exposure distributions

Retain Session 10 values and observation windows unchanged. Store annual or seasonal series on the native CHELSA grid and for each comparison product at existing station locations. Compare all six series on common years by indicator, preserving incomplete records separately. Summarise empirical distributions and year rankings separately. Use fractional ties at decile boundaries and show denominator sensitivity. Fixed exceedance levels in the catalogue describe climate exposure without implying biological thresholds. The station-pair exploration uses broader mean tolerances than the mapped pairs and supports no direct claim of spatial validation. See [Session 12](session-12.md).

## 2026-12-22 · Type III event distributions

Keep spells intact across New Year, assign them to the season of onset and count exposed days separately by window. Exclude spells with an open boundary from duration and persistence. Report detection by overlap alongside onset agreement, since frequent dry and wet spells overlap partly by chance. Use 1 mm as the lowest dry-day threshold for CHELSA because agreement collapses at 0.1 mm. See [Session 13](session-13.md).

## 2026-12-22 · Local storage

Delete the ZIP bundles of Sessions 10–13 (9 GB) after matching every member to a file on disk. Keep the raw WorldClim, ClimateEU and CERRA downloads, because some were extracted only at station points and later sessions may need maps. Rebuild bundles for the Session 18 release. Review storage again before Session 16.

## 2026-12-22 · Type IV joint conditions

Use one kernel for stations, grids, swapped inputs and shuffled years so that rules cannot drift between them. Start follow-up on the day after a cue. Separate years without the cue from years with a cue and no frost. Report detection beside its chance expectation. Attribute errors with input swaps, and compare co-occurrence counts by their ratio to the shuffled value because additive differences shrink with the base rate. See [Session 14](session-14.md).

## 2026-12-22 · Validation beyond averages

Fix the pair rule, measures, tests and labels in a [protocol](session-15-protocol.md) before scoring. Call a difference lasting only when it repeats between odd and even years. Credit a product only when it beats both no difference and a prediction from observed averages at left-out blocks. Resample stations, because pairs share them, and adjust for twelve measures. Keep checks added afterwards labelled exploratory. State the central claim in its narrower form: averages hide relevant differences, and products recover some of them. See [Session 15](session-15.md).

Keep cross-country pairs as a separate extension. They compare two regions and two station networks, so they do not count as independent evidence on contrasts between nearby places.

## 2026-12-22 · Explaining CHELSA from its method

Call an explanation confirmed only when a check written beforehand supports it, and report checks that narrowly fail as failed. Keep the original session results unchanged. Report the 2016 fault as a separate sensitivity beside the planned analysis. The maintainer decides whether 2016 joins the flagged years. See [Synthesis A](synthesis-a.md).

## 2026-12-22 · Swiss temperature without 2016

Approved by the maintainer. Keep the original results of Sessions 7–15 and add a version without 2016. Use that version for Swiss temperature, also in the paper. Keep the originals for the Netherlands and for rain. Remove the whole year from all sources, so that every product is compared on the same complete years. Run the original scoring code without changes. See [Swiss temperature without 2016](without-2016.md).

## 2026-12-22 · Regions beyond the Netherlands and Switzerland

The maintainer approved Mediterranean France and central-eastern Germany, stations only, and a separate French test with minimum, maximum and rain. Admit a region only when its network matches the Dutch density and distance within 10%. Keep France out of the four-variable analyses, because its stations with daily means are too unevenly spread. Leave out 2016 in all regions, so that every comparison uses the same years. Keep predictions that failed as written recorded as failed, even where a later check explains them. See [Session 16](session-16.md).

## 2026-12-22 · Session 18 becomes a reading report

The maintainer changed Session 18 from a manuscript to one long, comprehensive report, to be read slowly and understood in full. The manuscript follows in a later session. Preparing the public dataset moves with it, because the final advice should be understood before release.

Adopt the safeguards agreed in the arctic-geese-wind project as the [science-review skill](../.agents/skills/science-review/SKILL.md): a parameter register, methods compared with code, an independent reader, and a feedback log. They apply from Session 17 onward.

## 2026-12-22 · Science skills

Group the research rules in three skills without climate details: `science-session`, `science-analysis` and `science-review` (first named fresh-eyes). Project-specific rules stay in `project`. Try them on Sessions 17 and 18 before copying them to other repositories.

Added a fourth skill, `science-climate-ecology`, for what the maintainer's climate and ecology projects share. It is a draft until they have corrected it. The general parts of `research-practice.md` moved there and to `science-analysis`.

## 2026-12-22 · The maintainer's philosophy and the right to interpret

Added `science-philosophy`, a one-page draft in the maintainer's voice, from an interview and the thesis. Its central limit applies to all work: an agent does not decide or interpret results before the maintainer understands them. Session 18 therefore includes a slow read, several feedback rounds, and a list of earlier choices that still need the maintainer's judgement. Existing results do not change.

## 2026-12-22 · Two more science skills

Added drafts of `science-data` (sources, traceable steps, storage and sharing) and `science-story` (message, layers, readers and figures). The rules for large files moved from `science-climate-ecology` to `science-data`. Short parts on starting a project and literature joined `science-session`, and prediction models joined `science-analysis`. `science-session` is the entry point, so that an agent loads the others only when needed. No further science skills are planned until these have been used in a second project.

## 2026-12-22 · Science skills frozen

The maintainer froze the seven science skills to try them in Session 17. Problems are collected in [the trial notes](feedback/skills.md), and the skills stay as they are until the maintainer decides to revise them.

## 2026-12-22 · Stations are the main reference

All countries have stations, so stations are the main reference for validation everywhere. The Dutch 1 km KNMI maps are a second check. They show what changes when observations are turned into a grid, which may explain part of the CHELSA errors. Labels do not change because of the maps.

## 2026-12-22 · Keep the reanalysis comparison simple

The maintainer asked to compare the reanalyses, quantify the uncertainty, assign each error to CHELSA or to ERA5 where that is fair. How each reanalysis works is not studied further. A test of CHELSA on another reanalysis was tried on MERRA-2 and then dropped at their request. A hypothetical product is only discussed. Rules are in the [Part B protocol](session-17-reanalysis-protocol.md).

## 2026-12-22 · What counts as a small error

The maintainer questioned the 10% limit, which had no reason behind it. Errors in amounts are now compared with the normal variation between years at the station: small up to half of it, moderate up to once, large above. A second question asks whether the product beats the average of the region's other stations. Both answers are shown, and the change was made after seeing the results. See the end of the [Session 17 protocol](session-17-protocol.md).

## 2026-12-22 · Monthly or daily data

After the [fairer yearly test](session-17-protocol.md), the maintainer agreed with this guide for the report. Monthly data may be enough to map where frost or heat is common. Seasonal totals may be enough for years with many days of at least 20 mm. For years with more frost or warm days, monthly data are useful and daily data usually better. Daily data are needed for years with long dry spells, more rainy days or an extreme wettest day. The report states that both models use straight-line links, so a better monthly method might do more.

## 2026-12-22 · Timing and size of heat

The maintainer agreed with this guide for the report. CHELSA shows well when it was unusually hot at a place, when judged against its own local limit, and which places in a region have more warm days. It should not be used without station checks to count days above a fixed temperature, or to compare two places with similar averages.

## 2026-12-22 · Showing failed predictions

The maintainer agreed that the Session 17 report shows all eight predictions, with failures as visible as successes. The French failure of P5 counts as a failure, although it comes mostly from a test that did not suit a hot climate. The TerraClimate result in Switzerland stays unexplained.

## 2026-12-22 · What the three reanalyses show

After the first [three-way comparison](session-17-reanalysis-protocol.md), without 2019, the maintainer agreed with two conclusions. A CHELSA built on another reanalysis would probably still have too many rainy days and too few dry spells, though perhaps somewhat fewer errors. This was not tested. And differences between reanalyses understate the real uncertainty, so stations remain necessary. Repeating it with 2019 later that day changed neither.

## 2026-12-22 · The independent reader comes first

The maintainer trusts the independent reader as the first layer of feedback, and always wants the version with its points applied. The main message of Session 17 therefore changed from "where and when conditions were unusual" to which years and days were unusual, and which places in a region are warmer or wetter.

## 2026-12-29 · A core set

The maintainer asked for a simple core of variables, metrics and methods that connects to their earlier papers, while keeping all work done so far. They agreed the [core set](core-set.md): four CHELSA variables, seven annual metrics, two local limits (hottest 10% of April–September days, wettest 5% of wet days) and four summaries across years. The growing season stays outside the core. Earlier results are unchanged and become extensions.

## 2026-12-29 · Bioclimatic variables as a supplement

The maintainer asked to add the 19 bioclimatic variables outside the core, with an evaluation. They are a supplement between Sessions 17 and 18, like Synthesis A. The [protocol](bioclim-protocol.md) fixes definitions, scoring and predictions before any calculation. Monthly mean temperature is the average of minimum and maximum, so all products and regions use the same inputs. The four variables that pick a quarter by another variable are reported but not scored.

## 2026-12-29 · Bioclimatic definitions checked

The definitions were checked against the CHELSA V2.1 dataset page, CHELSA's bioclim code, Karger et al. (2017) and O'Donnell and Ignizio (2012). They disagree on the SD formula and the factor 100 in BIO4 and BIO15, on quarter sums or averages, and on which temperature picks the warmest quarter. The [protocol](bioclim-protocol.md) now follows the CHELSA code, except that monthly mean temperature stays the average of minimum and maximum and the warmest quarter of BIO18 is chosen by mean temperature. Nothing had been calculated.

## 2026-12-29 · Iteration 2 in three layers

The maintainer works in iterations. Sessions 1–18 are iteration 1. Iteration 2, after the Session 18 reading, builds the manuscript and its analysis in three layers: the core set in full, the bioclimatic variables in less detail, and a selection of the earlier measures in the least. After discussion, layers 2 and 3 each build on layer 1, Session 18 stays chronological, and layer 2 centres on what 30-year averages hide. See the [roadmap](roadmap.md).

## 2026-12-29 · Layer 3 as daily distributions and order

The maintainer proposed replacing the selection of earlier measures in layer 3 with distributions of the daily variables, compared with stations. Agreed, with three changes after discussion: daily minimum and maximum rather than only the daily mean, since extremes sit there and French stations have no mean; departures from the seasonal cycle, so that width measures weather and not the seasons; and rain split into frequency and wet-day amount. Distributions cannot show the order of days, so two persistence numbers and frost after warming are added. Layer 3 now explains layer 1 rather than following from it. See the [roadmap](roadmap.md).

## 2026-12-29 · Two summary figures for iteration 2

The maintainer asked for a figure that shows how the metrics are derived from one distribution, and one that shows the cascade of uncertainty from stations to complex products. Agreed after discussion: the first gets a second panel for variation between years and a station chosen by rule; the second is a grid of products against metric complexity rather than a chain, since CHELSA repairs some errors as well as adding others. See the [roadmap](roadmap.md).

## 2026-12-29 · Cascade rows by variable

A first sketch of the cascade grid, from the Session 17 tables, showed that errors do not grow with the complexity of a measure. They depend on the region and on whether a measure counts rainy days: wet days, a simple count, was the worst row almost everywhere. The maintainer agreed to order the rows by variable instead: temperature, rain amount, rain frequency, then joint conditions. This order follows from the physics, not from the result. See the [roadmap](roadmap.md).

## 2026-12-29 · Iteration-2 calculations first

The maintainer changed priorities: complete all planned calculations of iteration 2 (the core set, the bioclimatic variables, the daily distributions and the two summary figures) before GeeseWind and before Session 18. Agreed after discussion: station data, about 2–7 GB, are copied to this server; the large gridded inputs stay on the ThinkPad and the map calculations run there. Layers 1 and 3 get their own protocols before scoring ([core](core-protocol.md), [weather](weather-protocol.md)); the request for all calculations approves the [bioclim protocol](bioclim-protocol.md). The ThinkPad's key may only upload into the data cache on this server.

## Explaining analyses in iteration 2 (29 December 2026)

The maintainer keeps the three layers and their variables, and adds analyses from iteration 1 that explain CHELSA's errors, on the iteration-2 basis. Thirteen iteration-1 methods are merged into five analyses: whose error it is (ERA5, height step, the rest, including the method's fingerprints), what any grid does to a point (KNMI maps, E-OBS near and away), whether 1 km adds local information (station pairs, synchrony, local signal), what averages hide, and robustness as a supplement. No new variables; "count right, date wrong" becomes the timing of existing extremes. They sit inside layer 1. [Protocol](explaining-protocol.md), with predictions, committed before calculating. Not repeated, and cited from their sessions: event catalogues, the combined and window measures of Sessions 5 and 14, and the network audit of Session 6.

## 2026-12-30 · Predictions only for the explanations

After reading the iteration 2 report (version 1), the maintainer asked why the predictions matter, and agreed: predictions are kept only for the explaining analyses (X-A to X-D), where a claim about why CHELSA errs must be able to fail. Layers 1–3 describe errors, so they report estimates with intervals and no Held/Failed verdicts. Their predictions were written before scoring and stay in the protocols as a record. The count of predictions held is dropped. Decided after seeing results; it changes how results are judged and presented, not any calculation. [Feedback log](feedback/highres_report_iteration2_v1.md), point 1.

## 2026-12-30 · A strict core of six measures; exposure metrics in layer 3

After reading the iteration 2 report, the maintainer asked what a strict core should be. Agreed: layer 1 keeps six annual measures, the typical value and both extremes of each variable (mean temperature, hottest day, coldest night; annual rain, wettest day, longest dry spell). Frost days and the hot-day and heavy-rain limits move to layer 3, which holds the exposure metrics, since they are points on the daily distributions. Frost days' CHELSA error followed the coldest night's in every region, so it added little to the core; its large Swiss error (1.65) stays visible in layer 3. Decided after seeing results; nothing is recalculated. [feedback point 2](feedback/highres_report_iteration2_v1.md).

## 2026-12-30 · Change between halves; trend as a sensitivity check

The trend per decade and the change between halves both measured change over 1990–2019 and gave the same picture: CHELSA's change is ERA5's (mean-temperature errors within 0.02 of ERA5's in every region). Agreed: the core keeps the change between halves, in physical units and ÷ SD (the maintainer's signal-to-noise); the trend per decade is reported as a sensitivity check. The message for change becomes that CHELSA's change is ERA5's. Decided after seeing results; nothing is recalculated. [feedback point 3](feedback/highres_report_iteration2_v1.md).

## 2026-12-30 · One rule for the local limits

The hot-day limit (90th percentile, April–September) and the heavy-rain limit (95th percentile of wet days, whole year) followed two different index conventions. The maintainer's Arctic paper (IJB 2026) used the 99th percentile of daily rainfall per month and region, possible with 400 model years but not with 30 station years. Agreed: the 95th percentile for both, within April–September; the 90th and 99th percentiles and the whole year as sensitivity tests. Decided after seeing results. It needs recalculation, which follows the feedback round. [feedback point 4](feedback/highres_report_iteration2_v1.md).

## 2026-12-30 · Why these four regions

Every reported choice now carries its reason (science-review). The regions' reasons, for the report and the manuscript:

- **The Netherlands** (the maintainer, 30 December 2026): a small, flat and therefore easy first test, with a well-maintained, dense weather-station network and an official gridded product (the KNMI daily grids).
- **Switzerland** (Session 6): a dense Alpine network (21 four-variable stations per 10,000 km² against 8.3 in the Netherlands) and official MeteoSwiss grids, to test CHELSA where its main method, the height correction, matters most.
- **Central-eastern Germany and Mediterranean France** (Session 16, question: do the findings hold in other climates and terrain?). The original reason for these two candidates was not recorded and the maintainer does not remember it. **Reconstructed on 30 December 2026 from the iteration-1 records, and labelled so:** the Netherlands and Switzerland cover a maritime lowland and the Alps; the two new regions add a more continental climate with low mountains (Saxony, Saxony-Anhalt, Thuringia) and a Mediterranean climate with hot, dry summers, a coast and mountains (eight departments). Both have open national station data, which the gaps lacked (Norway and Spain need a personal registration; Sweden is too sparse; Austria resembles Switzerland and its records change substations often). Their borders are administrative, fixed before looking at any product, and each was admitted only where its network matched the Dutch density and distance within 10% (Germany with four variables, France with minimum, maximum and rain).

## 2026-12-30 · The error measure and its reasons

The maintainer asked why the mean absolute error and not RMSE, and why errors are divided by the station's SD between years. The measure came from Session 17 without a written reason. Its reasons, for the report and the manuscript:

- **Product minus station in the 30-year value, ÷ the station's SD between years.** It puts °C, mm and days on one scale, so measures and regions can be compared. It has an ecological meaning: below 0.5, the error is smaller than the difference between two ordinary years, which organisms live with anyway; above 1, the product's normal year would be an unusual one at the station. It is the same signal-to-noise idea as the change ÷ SD in the maintainer's nutrient-peak and time-of-emergence studies. The limits 0.5 and 1 are conventions (judgement, Session 17), and an SD from 30 years is uncertain by about 13%, so values near a limit are close calls.
- **Mean of the absolute values over stations, not RMSE.** It is the error at a typical station, what a user of one cell meets. RMSE squares the errors, so a few valley or high stations would set the regional score, and it mixes the size of the errors with their spread (Willmott & Matsuura 2005). The signed median beside it shows the direction.

Agreed additions: physical units beside every scaled error, because the scale mixes product quality with climate; for the mean, the error also against the spread of station averages across the region, because a high-resolution product promises to tell places apart; and the correlation of annual values, product with station, because whether a product gets the right years is what links a species to a year. No RMSE. Decided after seeing results; the two additions need calculation after the round. [feedback point 8](feedback/highres_report_iteration2_v1.md).

## 2026-12-30 · The explaining analyses as their own section

The decision of 29 December placed the explaining analyses inside layer 1; the report never did, and after point 2 they draw on all three layers. Agreed: they stay a separate section after the layers, "Why CHELSA's errors look as they do", with forward links from each layer's opening. Robustness (X-E) moves to the limits or a supplement. Placement in the manuscript is decided at its outline. [feedback point 19](feedback/highres_report_iteration2_v1.md).

## 2026-12-30 · Interaction check of the agreed points

After closing the round, the maintainer asked whether the agreed changes interact. Seven interactions were found and written in the [feedback log](feedback/highres_report_iteration2_v1.md). Decided by the maintainer: both limits are the 95th percentile of all days, April–September, so the products' extra light-rain days cannot lower the precipitation limit by themselves (I1); the limit maps are left out of version 2, since no analysis uses them and recalculating needs the ThinkPad (I5); one opening section, "What iteration 2 is and how to read it" (I6). Adjustments: layer 3's links keep only the six core measures (I2); explaining verdicts stay as scored (I3); the precipitation-bias check is exploratory (I4); labels stay a scale, without verdicts (I7).

## 2026-12-30 · Each limit scaled by its own SD between years

The protocol scaled a limit's error by the SD of the annual extreme it bounds. Once the precipitation limit became the 95th percentile of all April–September days, that yardstick no longer fitted (a 3 mm, 16% Swiss shortfall scored 0.2). The maintainer chose to scale each limit by its own year-to-year SD at the station, of three options (also: precipitation as a ratio; physical units only). [Feedback log](feedback/highres_report_iteration2_v1.md), I18.


## 2026-12-31 · An upload-only key for the ThinkPad

The 2026-12-23 decision said the ThinkPad's key may only upload into the data cache. A check found that the ThinkPad uploaded with the maintainer's own login key, the only key this server accepts, so it had full access. Restricting that key would have locked the maintainer out. Agreed with the maintainer: the ThinkPad gets a second key, `~/.ssh/highres_upload`, that this server accepts only for `rrsync -wo -no-del` into `~/data/highres`. It can write there, but it cannot open a shell, download, delete or write outside the cache (all four tested). Uploads from the ThinkPad use `rsync -e "ssh -o IdentitiesOnly=yes -i ~/.ssh/highres_upload" <files> nomikos@169.58.38.244:<path inside the cache>`. To keep agents from using the login key, the maintainer puts a passphrase on it and does not let a keyring remember it.
