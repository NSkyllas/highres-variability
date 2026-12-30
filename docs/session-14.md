# Session 14 · Do the right conditions occur together?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Six-page report](../reports/highres_report_session14_v1_2026-12-22.pdf) · [Validation](../results/session-14/scores.csv) · [Input swaps](../results/session-14/swaps.csv) · [Shuffled years](../results/session-14/pairing.csv) · [Fixed and moving windows](../results/session-14/fixed-moving.csv)

**CHELSA misses many frosts after spring warming and many two-week favourable windows. The errors come from single variables, minimum temperature in the Netherlands and rain in both countries. We found no evidence that products pair temperature and rain wrongly.** All results describe climate. No organism has been calibrated and no climate field was corrected.

## 1. Frost after warming

The cue is the first day with 250 °C days above 5 °C since 1 January, up to 30 June. Frost means a minimum below 0 °C in the following 30 days, excluding the cue day.

| 250 degree-days | Observed | CHELSA | ERA5 | CHELSA detection | Expected by chance |
|---|---:|---:|---:|---:|---:|
| Netherlands, 26 sites | 17% | 4% | 3% | 22 of 120 | 6% |
| Switzerland, 48 sites | 5% | 7% | 5% | 36 of 72 | 8% |

CHELSA dates the Dutch cue with a mean absolute error of 2.1 days (r = 0.98), so spring timing is not the problem. Using station minimum temperatures with the CHELSA cue detects 114 of the 120 frosts. Using the station cue with CHELSA minimum temperatures detects 20. An earlier cue of 100 degree-days is followed by frost in 77% of Dutch years and CHELSA gives 52%. After 500 degree-days no station recorded frost.

Swiss results cover sites where every product reaches the cue in at least 20 shared years, so mainly lower elevations. At the 22 sites from 1,500 m the cue is reached in 35% of years. ERA5 reaches it at only 69% of all Swiss station-years against 83% observed.

## 2. Rain after drought

Dry spells below 1 mm of at least 14 days that end in April–September, pooled over stations.

| | Spells | Mean rain in 7 days | With a day of at least 20 mm |
|---|---:|---:|---:|
| Netherlands, stations | 1,114 | 23 mm | 14% |
| Netherlands, CHELSA | 651 | 19 mm | 5% |
| Switzerland, stations | 1,985 | 31 mm | 27% |
| Switzerland, CHELSA | 418 | 25 mm | 10% |

On the [observed dates](../results/session-14/drought-observed-dates.csv) CHELSA gives almost the right seven-day total after Swiss spells of 14–20 days (30.8 mm against 31.1), but contains 181 of 424 heavy endings. At Swiss stations the following rain falls from 37 mm after spells of 1–6 days to 29 mm after at least 21 days. At Dutch stations it stays between 20 and 24 mm with no clear trend. We found no sign that long droughts end in unusually heavy rain.

## 3. Hot and dry together

| April–September days with Tmax at least 25 °C in a dry spell of at least 7 days | Observed | CHELSA | ERA5 |
|---|---:|---:|---:|
| Netherlands | 16.4 | 7.9 | 7.6 |
| Switzerland | 13.5 | 3.4 | 1.9 |

At seasonal scale the products do much better. CHELSA finds 82% of Dutch and 81% of Swiss station-summers that fall in both the warmest and driest third of their own record, against 18% and 21% expected by chance. Ranking within each record removes the mean bias. **Products identify hot, dry summers well and count hot, dry days poorly.**

## 4. Opportunity windows

A favourable day has a mean above 5 °C, no frost and less than 1 mm. Values are the share of years with an uninterrupted run in April–September.

| Run | Dutch stations | CHELSA | Swiss stations | CHELSA |
|---|---:|---:|---:|---:|
| 7 days | 100% | 100% | 96% | 75% |
| 14 days | 75% | 57% | 43% | 9% |
| 21 days | 24% | 15% | 9% | 2% |

Replacing CHELSA rain with station rain gives 77% and 42% for 14 days. Replacing its temperature gives 54% and 10%. The rule matters as well. Below 5 mm almost every Dutch year qualifies in every source, and one tolerated interruption raises the Dutch observed value to 98%.

**Fixed or moving.** On identical station-years, a 92-day window starting after the cue contains a 14-day run in 54% of Dutch years, against 42% from 1 March (gain 12 points, 95% interval −1 to 26). CHELSA shows a gain of 4 points. For 48 Swiss sites the observed gain is 1 point (−11 to 14) while CHELSA loses 6 (−14 to 0). Most intervals include zero, so the direction of the benefit is uncertain. A moving window also uses a cue known only on that day.

## 5. Is the pairing itself wrong?

We paired each year's temperature with precipitation from each of the other 29 years, keeping the calendar day, and averaged the results. For frost we shuffled minimum against mean temperature. This keeps each variable intact and breaks the link between them.

- **Windows.** Shuffling lowers the 14-day frequency by 2 points at Dutch and 5 at Swiss stations, and both intervals include zero. Coincidence between years adds little beyond each variable's own behaviour. The pairing part of CHELSA's error is +1 point (−8 to 10) and −3 (−8 to 3).
- **Frost after warming.** The pairing part is +1 point (−5 to 6) in the Netherlands and −1 (−4 to 2) in Switzerland.
- **Hot and dry days.** Heat and drought coincide more than chance, by a factor of 1.73 at Dutch and 1.43 at Swiss stations. [Every product](../results/session-14/coupling.csv) gives an equal or higher factor for seven-day spells (CHELSA 2.08 and 1.67). The additive split in the pairing table shows a shortfall of 2.8 days, but this follows from having fewer hot and dry days to combine. Use the ratio here. Ratios also rise as events become rarer, so do not read them as proof of excess coupling.

## 6. Can we trust local contrasts?

For [station pairs](../results/session-14/contrasts.csv) with similar average temperature and precipitation, hot and dry days differ by a median of 3.4 days between Dutch sites, and CHELSA ranks those differences well (Spearman 0.89, Swiss 0.63). For 14-day windows the Dutch rank correlation is 0.03, and the typical error (12 points) exceeds the typical difference (8 points). For Dutch frost after warming they are nearly equal, at 12 and 13 points. Pairs share stations, so they are not independent. Session 15 takes this further.

## Which outputs warrant ecological use?

| Output | Suggested use |
|---|---|
| Warm and dry seasons ranked within each record | Suitable for comparing years |
| Timing of accumulated warmth in the Netherlands | Suitable |
| Hot and dry days | Relative Dutch patterns only. Absolute counts are far too low |
| Dutch frost after warming | Do not use CHELSA alone. Risk is underestimated more than fourfold |
| 14-day windows with a 1 mm limit | Do not use CHELSA rain in Switzerland. Use local rain records |

## Reading the data

Files are in `~/data/highres/s14`. Keep source-derived data local pending licence review.

- `NLD.nc` and `CHE.nc` hold 93 yearly fields on year × latitude × longitude for 66,509 and 69,408 CHELSA land cells. Every field was read back and compared.
- Four GeoTIFFs per country hold 85 bands. See the [Dutch](../results/session-14/NLD-maps.csv) and [Swiss](../results/session-14/CHE-maps.csv) lists. Statistics need 20 defined years, and conditional shares need 20 spells or hot days. This leaves the Swiss 14-day and all 21-day rain-after-drought bands empty.
- `stations.npz` holds the same fields for 115 stations and six series.
- `status` is 0 when the cue is not reached, 1 when no frost follows within 30 days and 2 when it does. Dates count from 1 March. Missing input gives a missing value.
- `q14` counts separate spells of at least 14 days, `fit14` the windows that fit without overlap and `starts14` the possible, overlapping start days. `bridge` is the longest run allowing one interrupted day, including that day.

## Methods and checks

- Station comparisons use calendar years complete for four variables in all six series, with at least 20 per site. That leaves 26 Dutch and 86 Swiss sites. Cue-based metrics also need the cue in every series.
- Intervals use 1,000 paired draws of three-year and spatial blocks. They omit multiple-testing adjustment and observation error. Expected detection assumes hits occur at random given each site's own frequencies.
- [Excluding 1991, 2002 and 2007](../results/session-14/omit-flagged.csv) leaves the main CHELSA results nearly unchanged.
- The kernel matches an independent pandas calculation on synthetic data and reproduces all 18 published Session 5 window counts [exactly](../results/session-14/reproduction.csv).
- Point gauges and 1 km averages differ in support, which favours more light-rain days in any grid. E-OBS probably includes many of these stations, so its better scores are not independent.
- Thresholds are general climate diagnostics. Replace them before drawing conclusions about a species.

## Reproduction

Run one job at a time under a memory limit. The scores need the Session 13 station arrays. Each grid build writes a temporary 750 MB array, which can be deleted once the maps are written.

```bash
python -m src.highres_variability.fourteen_scores
for c in NLD CHE; do python -m src.highres_variability.fourteen_maps "$c"; done
python -m src.highres_variability.fourteen_report
python -m pytest -q
```
