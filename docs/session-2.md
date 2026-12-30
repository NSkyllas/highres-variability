# Session 2 · Which exposures do the grids capture?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

[Illustrated report](../reports/highres_report_session2_v1_2026-12-20.pdf) · [Results and diagnostics](../results/session-2) · [Session 1 baseline](results.md)

**One date changes the apparent skill of CHELSA for the coldest night of the year.** In the Dutch 1990–2019 baseline, excluding 9 March 2007 from all three records raises the median CHELSA correlation with KNMI from 0.51 to 0.88. We retain the original data and present the exclusion as a sensitivity check. Treat cold extremes and any threshold derived from the flagged dates as provisional.

## Common station comparison

For each annual quantity, match complete years across KNMI, ERA5 and CHELSA v2.1 at each land station. Keep stations with at least 20 matched years. We compare each station with the containing CHELSA cell and a bilinear sample of daily ERA5 grids. ERA5 uses midnight UTC. The [annual series](../results/session-2/annual.csv) retain missing values before filtering. The [station table](../results/session-2/stations.csv) contains the eligible sites. Stations are point references, potentially affected by relocation and differences in observing windows.

Each entry below gives **ERA5 / CHELSA**. Bias is model minus KNMI. SD is the sample standard deviation over years in the original units. RMSE is the root mean square error. Pearson r measures temporal agreement. We take each statistic’s median over stations. The [full summary](../results/session-2/summary.csv) includes SD ratios calculated within sites, which can differ from ratios of medians. The [earlier comparison](earthhub.md) used means across all stations with at least one complete year. Its bias estimates therefore differ.

| Annual quantity | Sites | KNMI SD | Grid SD | Bias | RMSE | r |
|---|---:|---:|---:|---:|---:|---:|
| Mean air temperature (°C) | 31 | 0.69 | 0.66 / 0.67 | +0.17 / +0.17 | 0.18 / 0.19 | 0.99 / 0.99 |
| Hottest day (°C) | 31 | 1.96 | 1.91 / 1.93 | −1.98 / −1.90 | 2.15 / 2.10 | 0.90 / 0.90 |
| Coldest night (°C) | 31 | 3.65 | 3.05 / 4.56 | +2.17 / +1.51 | 2.92 / 4.30 | 0.88 / 0.51 |
| Frost days (days) | 31 | 17.22 | 18.44 / 18.16 | −10.97 / −11.93 | 13.25 / 13.18 | 0.94 / 0.94 |
| Days above 25 °C | 31 | 9.47 | 7.16 / 7.16 | −9.33 / −9.31 | 9.92 / 10.00 | 0.92 / 0.92 |
| Total precipitation (mm) | 29 | 122.83 | 114.83 / 126.46 | +69.05 / +53.57 | 89.32 / 69.24 | 0.87 / 0.94 |
| Wettest day (mm) | 29 | 11.62 | 6.35 / 6.80 | −10.65 / −9.04 | 15.96 / 14.03 | 0.29 / 0.49 |
| Wettest five consecutive days (mm) | 29 | 18.33 | 11.97 / 13.72 | −11.05 / −6.72 | 18.33 / 13.58 | 0.60 / 0.75 |
| Longest dry spell (days) | 29 | 6.97 | 5.24 / 6.10 | −3.65 / −2.93 | 6.74 / 5.65 | 0.65 / 0.75 |

CHELSA had lower RMSE than ERA5 for annual precipitation at 22 of 29 stations, the wettest five days at 28 and longest dry spell at 19. For wettest-day intensity, CHELSA tracked the years better than ERA5 but captured only 58% of observed SD at the median station. GPCC correction, timing, shared inputs and spatial support all affect these contrasts. They cannot isolate the effect of spatial downscaling. Agreement in frost counts does not validate the [date of the last frost](earthhub.md#matched-19902019-results).

## Two distinct problems in 2007

**Timing.** We compared ERA5 interval starts at 23 UTC on the preceding day, midnight and 06 UTC with CHELSA at the same station locations. Use all interior days, excluding 1 January and 31 December in each year for consistent coverage. For each variable and year the same land sites with complete records contribute to each window. Average absolute differences across sites and then dates. The [monthly scan](../results/session-2/monthly_windows.csv) shows 06 UTC fitted both extremes best for 11 months of 2007. April favoured the previous-day 23 UTC choice, as did all 24 months in 2006 and 2008. The result [survives removal of the flagged variable-days](../results/session-2/windows_without_flags.csv). The best agreement is an empirical timing diagnostic. It does not establish a processing convention or justify automatically shifting dates.

**Extreme discrepancies.** We screened all 10,957 days for an absolute median signed CHELSA–KNMI difference exceeding 10 °C across reporting stations, including coastal sites. This exploratory cutoff identified [eight temperature grids on seven dates](../results/session-2/flagged_days.csv), all in early 2007. Reopening the remote GeoTIFFs via GDAL reproduced all 193,536 cached pixels per flagged grid. On 9 March the median minimum at 35 locations was −25.05 °C in CHELSA and +3.6 °C in KNMI. All Dutch land cells had a daily mean outside the reported extrema that day. Different day windows can complicate this latter check.

A separate [minimum versus maximum screen](../results/session-2/range_check.csv) found inversions on 12 dates. They affected every Dutch land cell on 6 and 10 January, 20 February, and 3, 10 and 18 March 2007. Five dates in November–December 2002 affected 11,354–56,562 cells. On 28 March 1991 only 26 cells were affected, by 0.1 °C. These flags describe the published Dutch subset. We cannot identify the production cause.

| Coldest night, median CHELSA statistic | Station-years | Bias (°C) | RMSE (°C) | r | SD ratio |
|---|---:|---:|---:|---:|---:|
| Original | 858 | +1.51 | 4.30 | 0.51 | 1.27 |
| [Omit only 9 March 2007](../results/session-2/without_march9.csv) | 858 | +2.17 | 2.92 | 0.88 | 0.87 |
| [Omit 2007](../results/session-2/without_2007.csv) | 827 | +2.18 | 2.93 | 0.88 | 0.87 |

The first sensitivity run recomputes 2007 minima over 364 days in all three series. The second keeps the same sites and removes one year from all sources. Neither is a corrected climate record. The original signed bias looked smaller because the anomalous cold event offset a tendency to estimate warmer nights. Do not silently substitute ERA5 into CHELSA when evaluating the difference between them.

## Source choice and precipitation validation

Use [Earth Data Hub](earthhub.md) for all forecast extrema and [Copernicus cloud data](copernicus.md) for all mean air temperature and total precipitation. Avoid an archive transition within either series. The cloud analysis uses hourly temperature snapshots at 00–23 UTC and precipitation intervals ending at 01 UTC through the following midnight. Sum metres and multiply by 1,000. For NCAR, multiply the hourly mean precipitation rate by 3,600 seconds and sum. Precipitation includes snow water equivalent.

Across [2017–2019](../results/session-2/precipitation.csv) on all 266 ERA5 cells, including sea, mean absolute daily difference was 0.00081 mm and the maximum was 0.00716 mm or less. Only 42 of 291,270 cell-days crossed the 1 mm boundary and none of the 798 cell-years changed longest annual dry spell. The maximum absolute annual total difference was 0.116 mm or less. This supports using the total field for the pilot. Differences outside the overlap remain untested. Both products distribute ERA5, so this is not independent validation.

## Reproduction

Prepare the [baseline](../README.md#reproduce-the-baseline), [Earth Data Hub windows](earthhub.md) and [2017–2019 NCAR inputs](era5.md). Use the project environment and a private CDS configuration. The first command retrieves only missing Copernicus chunks. The third rereads the flagged CHELSA grids over the network. The report can be rebuilt offline from the committed tables.

```bash
python -m src.highres_variability.arco
python -m src.highres_variability.session_two
python -m src.highres_variability.temperature_audit
python -m src.highres_variability.session_two_report
python -m pytest -q
```

The next question is whether nearby station pairs within the same ERA5 cell show the local differences predicted by CHELSA. Check paired record lengths, station histories and independent spatial coverage first. Keep the 2007 flags visible in any subsequent analysis.
