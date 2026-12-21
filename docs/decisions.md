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
