# Session 3 · Can a finer grid recover nearby differences?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

[Session 3 extension](session-3-extension.md) compares both products on the same grid and documents KNMI’s historical 1 km fields.

## Feasibility before scoring

![Dutch station coverage](../results/session-3/network.png)

Credit for daily weather and gauge observations goes to the Royal Netherlands Meteorological Institute (KNMI). The [manual gauges](https://www.knmi.nl/nederland-nu/klimatologie/monv/reeksen) and [automatic stations](https://www.knmi.nl/nederland-nu/klimatologie/daggegevens) use separate identifier systems. We joined the former by station number to a [pinned Hydropandas coordinate table](https://github.com/ArtesiaWater/hydropandas/blob/909af432a60983ac0504d56f2c5249b76f4c5468/hydropandas/data/knmi_neerslagstation.json). All 354 gauge IDs matched. Of 335 on the CHELSA land mask, 293 had 20 complete years. Exact duplicate daily rows for 733 and 977 were counted once. Conflicting duplicate observations would fail the import. The gauge at 977 is associated with two names. See [gauge metadata](../results/session-3/gauges.csv) and [automatic station coverage](../results/session-3/automatic.csv).

A cell is the region nearest a 0.25° ERA5 grid centre, assigning exact ties to the lower coordinate. Distances are great-circle distances. Require 20 shared complete years in 1990–2019 for each metric. The [pair inventory](../results/session-3/pairs.csv) includes common years, approximate distance to a cell edge and coastal status. The [support table](../results/session-3/support.csv) gives cumulative counts. Gauges are restricted to the same cell. The automatic network includes different cells up to 50 km.

- Annual precipitation and longest dry spell have 375 same-cell gauge pairs from 271 stations in 81 cells, spanning 2.70–26.89 km. Only six pairs fall within 5 km. Cells can share weather and are not independent replicates.
- No automatic pair shares a cell for 20 years. Stations 210 and 215 share just 2015. The nearest eligible pair is 19.49 km apart. Temperature and frost comparisons test broader gradients.
- The [12-site pilot](../results/session-3/pilot.csv) was selected before pair scoring. Require 20 years for all five quantities and choose six sites within 20 km of the coast and six farther inland. In each group start near the overall centre in standardised longitude, latitude, mean air temperature and annual precipitation. Add the site farthest from its closest selected neighbour. This diagnostic panel has previously been used in validation. Reserve other stations for later evaluation and avoid claiming independent validation of choices informed by earlier results.

Primary comparisons use annual differences at the same sites and dates, nearest and bilinear ERA5, and CHELSA. Weight same-cell gauge groups equally and resample common years together. Recheck the results with alternate observation windows, a cell-edge buffer, and exclusions for the temperature flags.

## What the station pairs show

[Four-page illustrated report](../reports/highres_report_session3_v1_2026-12-20.pdf) · [All scores](../results/session-3/scores.csv) · [Pair statistics](../results/session-3/pair_scores.csv) · [Annual differences](../results/session-3/contrasts.csv)

**CHELSA recovered some local variation in annual precipitation. For the longest dry spell, assigning both gauges the same value was more accurate.** This result concerns station contrasts, which are harder to estimate than weather at one station. It provides no basis for treating adjacent 1 km pixels as independently validated climates.

### Manual gauges sharing one ERA5 point

All 375 pairs contributed 10,897 matched pair-years per measure. For each pair, subtract station B from A for each year. Compare model and observed differences using root mean square error (RMSE). Average pair statistics within each ERA5 cell, then give the 81 cells equal weight. The nearest point assigns both gauges the same value. Bilinear interpolation can create a gradient even without downscaling. Positive gains below mean lower CHELSA error. Ranges in parentheses show sensitivity to resampling cells and years together.

| Annual quantity | Nearest ERA5 RMSE | Bilinear ERA5 RMSE | CHELSA RMSE | Gain over nearest | Gain over bilinear |
|---|---:|---:|---:|---:|---:|
| Total precipitation (mm) | 65.22 | 69.76 | 62.83 | +2.40 (−1.62 to +5.89) | +6.94 (+2.39 to +11.41) |
| Longest spell below 1 mm/day (days) | 4.00 | 4.36 | 4.45 | −0.46 (−0.62 to −0.31) | −0.09 (−0.26 to +0.09) |

**Magnitude and timing of differences.** The average absolute contrast in long-term precipitation means was 31.87 mm in observations and 16.08 mm in CHELSA. Within pairs, the average interannual SD of precipitation differences was 53.64 mm in observations, 17.56 in CHELSA and 9.83 in bilinear ERA5. The corresponding dry-spell SDs were 3.98, 1.80 and 1.65 days. CHELSA’s average temporal correlation with observed annual differences was 0.24 for precipitation and −0.007 for dry spells. Omit undefined correlations for constant series (two CHELSA dry-spell pairs and every shared nearest point).

**Which site was wetter?** CHELSA got the direction of annual precipitation differences right 60% of the time versus 51% with bilinear ERA5. For longest dry spells these figures were 12% and 13%. These averages exclude observed ties, and a model tie counts as failing to distinguish the sites. A low hit rate can result from many model ties. The pair table reports both signed means and bias. A is the lower station number, so absolute errors are easier to interpret than a national signed gradient.

### Distance and coastal setting

| Separation (km) | Pairs | Precipitation gain over bilinear ERA5 (mm) | Dry-spell gain (days) |
|---|---:|---:|---:|
| Up to 5 | 6 | −5.72 | +0.39 |
| Above 5 to 10 | 111 | +4.41 | −0.02 |
| Above 10 to 15 | 148 | +6.00 | −0.14 |
| Above 15 to 20 | 66 | +15.30 | −0.14 |
| Above 20 to 30 | 44 | +13.27 | −0.01 |

There is no validated 5 km threshold. Only six pairs fall in the closest group, two of them within 1 km of cell boundaries and one involving a station name discrepancy. Pair composition changes across groups. Precipitation gains averaged 12.24 mm for 106 pairs with both gauges within roughly 20 km of the coast and 3.15 mm for 229 inland pairs. These are exploratory differences. Correcting a coarse coastal gradient could improve the score without resolving individual storms.

### Automatic stations up to 50 km apart

The automatic network tests broader contrasts between different ERA5 cells. Here each pair has equal weight. Results below report RMSE of annual differences and mean temporal correlation of CHELSA differences with KNMI.

| Quantity | Pairs | Nearest ERA5 | Bilinear ERA5 | CHELSA | CHELSA r |
|---|---:|---:|---:|---:|---:|
| Mean air temperature (°C) | 50 | 0.186 | 0.180 | 0.183 | 0.37 |
| Frost count (days) | 50 | 8.84 | 8.33 | 8.39 | 0.11 |
| Last frost date (days) | 45 | 24.46 | 23.62 | 23.16 | 0.01 |
| Precipitation (mm) | 46 | 117.57 | 109.54 | 67.82 | 0.55 |
| Longest dry spell (days) | 46 | 5.84 | 5.71 | 5.84 | 0.07 |

The last-frost support screen starts with 46 pairs. Six pair-years lacked a frost date at one or both nearest ERA5 points, leaving one pair below 20 common years. The comparison uses 1,206 paired years in 45 pairs with frost in all sources. Missing events warrant separate ecological attention. These are January–June air frost dates relative to 1 March. Automatic precipitation, mean temperature and frost counts follow the [Session 2 definitions](session-2.md). Automatic and manual precipitation results cover different places, separations and observing windows.

## Robustness and limitations

- **Sampling years and places.** The year-only ranges use 2,000 replicates of ten circular three-year blocks from the 30-year calendar, using the same years for all pairs and models. For each pair, only its eligible years contribute. The joint ranges additionally draw 81 cells with replacement, keeping every gauge pair in a cell together. These central 95% ranges are sensitivity measures. Adjacent cells share weather and circular blocks can cross long-term trends. For automatic pairs we also leave out each station with all its pairs and examine disjoint shortest-first pairs. The disjoint precipitation gain was 31.52 mm over bilinear ERA5 versus 41.71 with all automatic pairs. The frost-count gain changed sign near zero.
- **Cell membership.** Removing pairs with either gauge within 1 km of a cell edge retained 248 pairs and gave a precipitation gain of 6.63 mm. Keeping only the shortest pair per cell gave 3.99 mm. Removing four potentially ambiguous gauge IDs (583, 670, 733 and 977) retained 367 pairs and gave 7.35 mm. These comparisons use bilinear ERA5.
- **Observation windows.** KNMI manual precipitation is recorded in tenths of a millimetre ending at 08 UTC on the labelled date. We assigned each reading to the previous day, using 1 January 2020 for the final 2019 interval. ERA5 hourly totals use the same 08–08 UTC window. CHELSA retains published dates. Midnight ERA5 instead gave a 6.93 mm gain for CHELSA, and pairing the unshifted gauge labels with midnight ERA5 gave 6.96 mm. This second check changes date assignment and year boundaries. It does not reconstruct hourly CHELSA rainfall.
- **Temperature consistency.** The [flag map](../results/session-3/flags.png) and [cell counts](../results/session-3/flags.csv) cover the 13 dates flagged previously. On 28 March 1991 only 26 cells had a maximum below the minimum, affecting no land station coordinate. The five 2002 dates affected 6–32 station coordinates each. Six dates in 2007 affected every land cell. On 9 March 2007 the mean lay outside the two extremes nationwide. Different windows can affect the latter check. [Omitting all 13 dates](../results/session-3/flag_sensitivity.csv) from all sources changed the frost-count gain from −0.053 to −0.054 days and last-frost gain from +0.47 to +0.27 days. Removing 1991, 2002 and 2007 entirely gave −0.065 and +0.26 days. This retains the primary sites with up to three fewer years. We did not change any original raster.
- **Station histories.** All annual automatic station headers gave a single coordinate per ID. These can be retrospective listings. The [KNMI homogenisation notes](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/gehomogeniseerde-tijdreeksen-dagwaarden) document moves at five long-running sites before the baseline. The [historical archive](https://dataplatform.knmi.nl/dataset/digitalized-weather-station-metadata-archive-1-0) covers selected gauges through 2015 and required separate credentials for data access. We could not verify every relocation. In the gauge inventory, tmin and tmax are catalogue coverage dates, not temperatures. A distant future date is an open-ended catalogue entry. The first and last observation columns refer to interval start dates within the study.
- **Attribution.** Both products share forcing, and precipitation corrections may incorporate observations. The analysis tests how the products perform at these locations. It cannot isolate the downscaling algorithm or separate instrument noise from true local differences.

## Next observations to pursue

The [DWD daily climate archive](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/) and [Belgian RMI open data](https://opendata.meteo.be/) are candidates for a cross-border extension. Check station histories, common years and observation windows before expanding the grid. [WOW-NL](https://www.knmi.nl/kennis-en-datacentrum/uitleg/wow-nl) could support a separate recent temperature study after siting and instrument checks. Its record cannot cover this 30-year baseline. These networks were reviewed only. For the next session use the selected station panel for weather distributions and retain station-level diagnostics alongside any maps.

## Reproduction

Prepare the complete [Session 2 cache](session-2.md#reproduction). Run from the repository root in the project environment. The gauge module retrieves quarterly KNMI records to avoid the annual query limit. It stores raw observations and extracted CHELSA daily arrays outside Git. The network step uses availability and observed climatology before evaluating contrasts.

```bash
set -e
for module in gauges network spatial spatial_flags contrast_scores session_three_report; do
    python -m "src.highres_variability.$module"
done
python -m pytest -q
```
