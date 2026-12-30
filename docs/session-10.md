# Session 10 · What do climate averages leave out?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Six-page atlas](../reports/highres_report_session10_v1_2026-12-21.pdf) · [Core layers](../results/session-10/core.csv) · [Band catalogue](../results/session-10/catalogue.csv) · [Use guide](../results/session-10/use-guide.csv) · [Checksums](../results/session-10/manifest.csv)

**Locations with similar climate averages can differ appreciably in exposure. The maps resolve some of those differences more convincingly than others.** We calculated and validated existing CHELSA Daily v2.1 fields on their native 30 arc-second grid. We made no changes to downscaling, forcing, bias correction or source observations. The analysis is species-independent and establishes no biological effects.

## What varies across the landscape?

| CHELSA estimate, median across land cells (5th–95th percentiles) | Netherlands | Switzerland |
|---|---:|---:|
| Interannual SD of annual temperature, °C | 0.670 (0.641–0.720) | 0.677 (0.569–0.885) |
| Interannual SD of annual precipitation, mm | 125 (101–140) | 204 (140–420) |
| Interannual SD of annual frost counts, days | 18.4 (14.5–20.2) | 13.9 (10.9–17.0) |
| Mean longest annual dry spell, days | 18.5 (17.8–19.8) | 16.7 (14.5–20.2) |

The largest mapped precipitation fluctuations occur in parts of the southern Swiss Alps. Swiss temperature SD is high in rugged terrain. At the 85 Swiss station locations represented in the land mask, its Spearman correlation with elevation SD within 5 km is 0.80, compared with 0.31 for station elevation. Swiss annual temperature SD also has substantial station error. Treat this terrain pattern as a feature of the product requiring verification. Dutch terrain SD was unavailable in the station table, so Dutch terrain comparisons use elevation only. [Terrain associations](../results/session-10/terrain.csv)

## Similar climates, different exposure

We sampled 5,000 land cells without replacement in each country using seed 103. For each anchor we randomly selected a same-country cell at least 25 km away, within 0.2 °C of mean temperature and 25 mm of mean annual precipitation. Distances use a local equirectangular approximation. We found matches for 4,880 Swiss and 4,985 Dutch anchors. Partners may repeat. The sample describes matched cells rather than independent pairs or the area of each country.

| Absolute difference between matched cells, median (90th percentile) | Netherlands | Switzerland |
|---|---:|---:|
| Interannual precipitation SD, mm | 5.7 (16.7) | 27.6 (145.2) |
| Interannual temperature SD, °C | 0.010 (0.025) | 0.049 (0.201) |
| Interannual frost-count SD, days | 0.56 (3.25) | 1.02 (2.64) |
| Typical longest dry spell, days | 0.40 (1.00) | 0.73 (3.30) |

**The station check changes the interpretation.** Mean absolute error in precipitation SD is 8.4 mm in the Netherlands and 32.9 mm in Switzerland. Both exceed the respective median mapped difference above. These errors describe individual sites and cannot establish the uncertainty of a pair. The upper tail of Swiss contrasts merits study, while typical small differences should be interpreted cautiously. CHELSA underestimates typical longest dry spells by 2.8 and 5.0 days respectively. [Dutch pairs](../results/session-10/NLD-pairs.csv) · [Swiss pairs](../results/session-10/CHE-pairs.csv)

### Can the averages predict the additional layers?

For each country, we related 27 annual summaries to the two climate means with a quadratic regression including their interaction. We evaluated predictions on five held-out sets of approximately 50 km blocks. This association test produces no climate fields. The pooled held-out R² compares prediction error with variation around the countrywide cell mean. A negative value means that the regression transferred poorly to held-out blocks. It does not imply a negative population variance. These spatial associations are descriptive and cannot establish ecological predictive power.

The two means predicted 99% of spatial variation in average GDD250 timing in Switzerland and 59% in the Netherlands. For average within-year daily anomaly SD the corresponding R² values were 0.31 and 0.08. Annual precipitation SD yielded 0.38 and 0.71. The remaining variation can include product artefacts. Across the same 27 summaries, complete-linkage clustering using 1 minus absolute Spearman correlation at a distance cutoff of 0.15 identified 13 Swiss and 16 Dutch groups. Clusters are country-specific. [Contrasts and clusters](../results/session-10/contrasts.csv) · [Dutch correlation matrix](../results/session-10/NLD-correlation.csv) · [Swiss correlation matrix](../results/session-10/CHE-correlation.csv)

## Recommended starting set

Use the eight-band core for regional screening. Include the two mean layers for context. Add other metrics when a specific process justifies them.

| Bands | Use and limits |
|---|---|
| 1–2. Mean temperature and annual precipitation | Baseline climate. Dutch precipitation has an average positive bias of 54 mm. |
| 3–4. Interannual precipitation SD and CV | Absolute and relative variability. Prefer SD for physical exposure. CV is sensitive to the denominator. Check reference-period and product differences. |
| 5. Average annual SD of daily temperature anomalies | Within-year fluctuations complementary to mean climate. Station MAE is 0.11 °C in the Netherlands and 0.29 °C in Switzerland. |
| 6–8. Mean, SD and valid years of the GDD250 date | Thermal timing and its consistency. Choose only for questions about cumulative warmth. Dates are conditional on reaching 250 degree-days above 5 °C. Only 62,109 Swiss cells have at least 20 qualifying years. |

Keep annual temperature SD, frost and dry-spell diagnostics available in the full atlas. Swiss temperature SD has a station MAE of 0.152 °C versus an observed spatial IQR of 0.087 °C. Dry-spell duration and wet-day frequency need local checks in both countries. Do not treat fine grid spacing as evidence of local accuracy.

## Quality, validation and uncertainty

All 10,957 source dates were available at every included cell. **Minimum temperature exceeded maximum temperature at least once in every land cell**, with maxima of 11 days in the Netherlands and 14 in Switzerland. Inversions affected both complete study masks on 6 January and 3 March 2007. Omitting 2007 changed the SD of annual coldest nights by a median 1.19 °C in the Netherlands and 0.19 °C in Switzerland. This is a year-sensitivity check, not an estimate of the effect of individual suspect days. We retained all original values. Check timing conventions and flagged days before using extrema. A daily mean outside the reported extrema may also reflect different observation windows.

- The three bands in each quality raster count days with missing input, inverted extrema and a mean outside the extrema. [Flagged dates](../results/session-10/flagged-dates.csv) include all inversion dates and dates with at least 1% of land cells outside the extrema. [Omit-2007 check](../results/session-10/omit-2007.csv)
- We calculated identical indicators using the [Session 8 station series](session-8.md), CHELSA, ERA5, ERA5-Land, AgERA5 and E-OBS. From 86 Swiss and 29 Dutch locations we required 20 common valid years per metric across all six series. Event dates use only shared occurrence years. Some timing layers consequently represent fewer sites. Shared forcing and possible station reuse limit independence.
- The [use guide](../results/session-10/use-guide.csv) covers each substantive layer and country. Station MAE compares the 30-year summary at each site over matched years. We divide MAE by the observed spatial IQR to screen regional contrasts. Up to 0.5 is lower error, above 0.5 through 1 calls for caution and above 1 is higher error. Fewer than 15 sites or zero IQR gives limited evidence. These are exploratory thresholds. They do not certify fitness for a particular ecological question.
- Product range is the median across sites of the maximum minus minimum product estimate. Period shift is the median absolute difference between 1990–2004 and 2005–2019 CHELSA summaries with at least 10 common years in each half. Both actual change and sampling affect it. Spatial support columns give median absolute differences between the central land pixel and the area-weighted mapped summary within 5, 10 and 25 km diameter circles around that pixel at available station cells. This checks geographic averaging of finished layers. None of these diagnostics is a confidence interval.

## Using the atlas

Each country has 18 multiband GeoTIFFs, one quality file and one compact core. Native WGS84 grid, float32, NoData −9999. The 1,212 bands across the 18 windows include 1,005 climate summaries and 207 valid-year counts. The core repeats selected bands. The [catalogue](../results/session-10/catalogue.csv) uses one-based band numbers. For example, select the annual file and the row named annual_rain_sd for interannual SD of precipitation totals. Read units and the statistic together. For percentage event layers, the mean is the proportion of qualifying years times 100.

- Use the European Netherlands and Switzerland masks from the earlier sessions, excluding mapped lakes. The original CHELSA grid spacing is about 1 km north–south and narrower east–west. National percentiles weight pixels equally. Countries have 66,509 and 69,408 land cells respectively.
- Annual, DJF, MAM, JJA, SON and April–September windows cover mean climate, anomalies, precipitation, extremes, thresholds and spells. Monthly files cover temperature means, precipitation totals and diurnal range. DJF is labelled by January and starts in 1991. Calendar lengths include leap days. Spells and five-day totals stay within each window. Annual timing uses days from 1 March, with negative dates permitted. Missing events have no date.
- Each window first produces one value per year. Summaries require at least 20 valid years. Sample SD uses n−1. Residual SD uses n−2 after a linear trend against actual year. Trends are per decade. IQR uses linear percentile interpolation. CV is 100 × SD divided by positive mean precipitation. Daily anomalies remove a circular 31-day climatology estimated without the target year, with at least 310 contributing observations. Leap day uses adjacent climatological days.
- We verified [all exported climate bands](../results/session-10/verified.csv) against the computation cache and independently reproduced Dutch means and SDs for temperature, precipitation, annual frost counts, dry spells, annual temperature extremes and one- and five-day precipitation extremes. Annual precipitation uses the existing GPCC-adjusted CHELSA pr series including snow water equivalent.

## Reproduction

Use the project Python environment, g++ with C++17 and OpenMP, and existing CHELSA, boundary and Session 8 station caches. The default local output folder is ~/data/highres/s10. Allow about 16 GB beyond the source archive. The processing cache uses partial year and pixel files. Use a fresh cache when changing scientific definitions. The GIS bundles stay outside Git.

```bash
run_ten() {
  systemd-run --user --pipe --wait --collect --working-directory="$PWD" \
    -p MemoryHigh=512M -p MemoryMax=768M -p MemorySwapMax=64M \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 \
    --setenv=HIGHRES_DATA="${HIGHRES_DATA:-$HOME/data/highres}" \
    "$(command -v python)" -m "src.highres_variability.$1" "${@:2}"
}
for v in tas tasmin tasmax pr; do run_ten ten_cache "$v" || exit 1; done
run_ten ten CHE && run_ten ten NLD && run_ten ten_export CHE NLD || exit 1
for step in validate audit sensitivity use contrasts report bundle
do
  run_ten "ten_$step" || exit 1
done
```

Source attribution and acquisition details are in [the roadmap](roadmap.md) and [Session 8](session-8.md). These local research outputs have not been released publicly as a dataset.
