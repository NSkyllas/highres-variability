# Session 8 · How much does climate product choice matter?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Illustrated report](../reports/highres_report_session8_v1_2026-12-21.pdf) · [Protocol](session-8-protocol.md) · [Scores](../results/session-8/exact-scores.csv) · [Station maps and values](../results/session-8/exact-sites.csv) · [Events](../results/session-8/exact-events.csv)

**The choice changes both the estimated timing of spring and the ranking of products.** Across 19 Swiss stations at 500–999 m, the median difference between the earliest and latest product's long-term mean GDD250 date is 24.5 days. Across the matched Dutch sites it is 3.6 days. GDD250 is the first day that warmth accumulated above 5 °C since 1 January reaches 250 degree days. This is a climate diagnostic. Whether a bird, plant or insect responds to these dates requires separate observations.

## The five-product comparison

All columns below give mean absolute errors at 500–999 m in Switzerland. For SD we take the absolute difference in interannual SD at each station before averaging. For the other columns we average absolute annual errors within stations first.

| Product | Annual temperature °C | Temperature SD °C | GDD250 days | Annual rain mm | Wettest day mm |
|---|---:|---:|---:|---:|---:|
| CHELSA | 0.60 | 0.188 | 5.1 | 121 | 18.9 |
| ERA5 bilinear | 3.03 | 0.094 | 26.5 | 429 | 15.5 |
| ERA5-Land | 3.46 | 0.063 | 33.4 | 443 | 15.0 |
| AgERA5 | 3.20 | 0.082 | 31.2 | 414 | 15.8 |
| E-OBS | 1.95 | 0.049 | 18.8 | 175 | 12.4 |

- **Annual temperature.** CHELSA has the lowest mean absolute error in all three Swiss elevation bands and the largest error in interannual SD in each. At 500–999 m its temperature error is 0.60 °C (joint 95% resampling interval 0.38–0.84). Observed annual temperature SD averages 0.607 °C and CHELSA gives 0.752 °C. Removing a linear trend gives 0.539 and 0.616 °C. The stronger fitted warming in CHELSA (0.50 versus 0.33 °C per decade) accounts for part of the excess spread.
- **Rain extremes.** At these same sites, E-OBS reduces wettest-day error relative to CHELSA by 6.51 mm (3.63–9.36). But the five products recover only 19–40% of the observed top-decile years for that metric. CHELSA recovers 37% and ERA5 19%. Accurate intensity and correct identification of exceptional years are different questions.
- **Transfer.** Dutch mean temperature errors range from 0.036 °C (E-OBS) to 0.182 °C (CHELSA). Across products the median station range in long-term mean temperature is 0.20 °C in the Netherlands, 1.78 °C below 500 m in Switzerland, 2.11 °C at 500–999 m and 4.42 °C at higher sites. Removing E-OBS leaves 0.11, 1.76, 2.02 and 4.33 °C. The high group remains exploratory.
- **Exposure.** For 14 days from 15 April at 500–999 m, CHELSA misses 71 observed frost events and raises 74 false alarms. ERA5-Land misses 28 and raises 178. A decision favouring fewer misses comes at a cost. These are counts across 569 matched station-years. Air frost alone does not establish biological damage.

## What did the complete ERA5 forecast series change?

The 30-year [Earth Data Hub extraction](earthhub.md) covers 10,957 days at all 86 Swiss sites with no missing or reversed extrema. After a 3.2-second 2007 benchmark, the remaining extraction and overlap check took about two minutes. Using forecast interval extrema in place of hourly readings raises Swiss middle-band ERA5 frost-count error from 47.94 to 63.61 days per year and last-frost error from 25.87 to 28.82 days. For 15–28 April the number of missed frost windows falls from 67 to 41, while false alarms rise from 140 to 169. The same 569 windows include 313 observed frost events. The archive comparison changes both the source series and the sampling definition. These shifts cannot be attributed to rounding alone.

## Does changing the forcing help?

On the [six-product overlap](../results/session-8/w5-scores.csv) from 1990 through 2016, CHELSA Daily and CHELSA-W5E5 give different answers even at similar nominal resolution. On the same 19 middle-band Swiss sites, switching to W5E5 increases annual temperature error from 0.610 to 1.146 °C. The paired increase is 0.536 °C (95% interval 0.156–0.933). Absolute interannual SD error falls from 0.203 to 0.047 °C. The estimated improvement of 0.156 °C has an interval of −0.013 to 0.350 °C, so the ranking for variability is uncertain. W5E5 also increases GDD250 date error from 4.8 to 9.6 days. The two versions differ in both forcing and downscaling algorithms. See [station results](../results/session-8/w5-sites.csv) and [event counts](../results/session-8/w5-events.csv).

The [Swiss CHIRPS check](../results/session-8/chirps-scores.csv) covers all 86 stations from 1990 through 2019. In the middle band its annual rainfall error averages 240 mm. Its wettest day is 32.7 mm too wet on average, while CHELSA’s is 17.7 mm too dry. Year-to-year correlation for CHIRPS falls from 0.79 for the annual total to 0.15 for the wettest day. The [site table](../results/session-8/chirps-sites.csv) retains both error and spread.

## Reference periods and dependence

The five daily products cover 1990–2019. The 115 eligible sites are fixed from Session 7. A station must have at least 20 matching complete years for a metric. Missing coastal cells stay missing. Annual temperature retains 26 Dutch and 86 Swiss sites. See each row for denominators. A date comparison additionally requires a crossing in each series. Fixed dates and the station-derived cue align biological windows. The own-cue sensitivity deliberately changes dates and support. Seasonal calculations, thresholds, GDD and the 31-day leave-one-year-out anomaly baseline follow [Session 7](session-7.md).

- [CHELSA](https://www.chelsa-climate.org/models/chelsa) and [ERA5](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) follow the prior cached daily analysis at the containing CHELSA cell and its bilinear ERA5 estimate. Both countries now use [Earth Data Hub ERA5 forecast intervals](earthhub.md) for daily extrema. The file prefix exact denotes the interval definition. Values have finite archive precision. The [hourly snapshot sensitivity](../results/session-8/pilot-scores.csv) is retained separately. A [360-hour cross-check](../results/session-8/forecast-overlap.csv) for each field from 1 January 2007 at 07 UTC finds maximum NCAR versus CDS differences below 0.0003 °C. Against CDS, Earth Data Hub rounding changed 129 frost and 42 summer-day classifications among 100,464 native cell-days in 2007. Temperature means, warmth accumulation and rain comparisons do not depend on the extrema source.
- [ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-timeseries) uses hourly 0.1° estimates, with 00–23 UTC temperatures and de-accumulated precipitation ending 01–24 UTC. [AgERA5](https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators-timeseries) uses daily 0.1° local-time fields. [E-OBS](https://surfobs.climate.copernicus.eu/dataaccess/access_eobs_chunks.php) uses the 0.1° v33.0e ensemble mean. All three are sampled at nearest grid centres. The ensemble mean can smooth extremes. Station overlap can favour E-OBS. Swiss 06 UTC rain days, product-specific clocks and spatial support complicate wettest-day comparisons.
- **Shared inputs.** Four products depend on ERA5 in different ways. E-OBS and the CHELSA precipitation adjustment can draw on stations. Product SD and range describe sensitivity to this set. They cannot bound the true climate or establish causal effects of resolution.
- **Normals only.** Compare [WorldClim 2.1](https://www.worldclim.org/data/worldclim21.html) at 2.5 arc-minutes with E-OBS over the same 1970–2000 period, using equally weighted monthly mean temperatures and summed monthly precipitation normals. Require complete E-OBS months in all 31 years. The median WorldClim minus E-OBS offset at 500–999 m is +0.78 °C and +2.7 mm per year. See [temperature](../results/session-8/normals-tas.csv) and [precipitation](../results/session-8/normals-pr.csv). These are differences between normals, not daily validation.

## Reading the outputs

The scores include mean, bias, RMSE, sample SD, linear trend per decade, detrended SD with two fitted parameters, Pearson correlation and annual rain CV. Selected metrics also include Spearman rank correlation and the overlap of top and bottom tenths of years. Select the ceiling of 10% of available years and split membership equally across ties. For binary events read the confusion counts instead. For primary metrics, low and high bound mean absolute error using 1,000 draws of three-year circular runs and 50 km spatial blocks. Positive gain versus CHELSA means smaller error for the named product. For temperature, annual rainfall, the wettest day and GDD250, sd_gain columns repeat the paired comparison for absolute SD error, recalculating the SD on each draw. The W5E5 bootstrap uses nine three-year blocks over its 27 years. These are descriptive intervals across many tests.

Site tables distinguish product spread of long-term means, spread of interannual SD and average within-year disagreement. On the map, the land background uses Session 6's 25 km and 250 m coverage rule for at least 20 years. Only station dots carry error estimates.

## Reproduction

Run in the existing project environment after Sessions 5–7. Keep credentials and all caches outside the repository. Set HIGHRES_DATA to the cache root if needed. Run each module under the [Session 7 memory limits](session-7.md). Use one analysis stage at a time.

1. Run product_archive, product_normals and product_arco in the src.highres_variability package. The first two use KNMI E-OBS chunks and the WorldClim monthly files. The third uses the Copernicus ARCO stores with a private CDS configuration.
2. Run product_scores pilot for the hourly snapshot sensitivity. Each run uses the ordered Session 7 site table. Keep the original Dutch and Swiss caches unchanged.
3. For the Swiss precipitation comparison run product_ranges rain followed by product_scores rain. [CHIRPS v2](https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_daily/netcdf/p05/) ends at 50° N and excludes the Netherlands.
4. For the matched 1990–2016 extension run product_ranges w5 to extract monthly 30 arc-second [CHELSA-W5E5](https://data.isimip.org/10.48364/ISIMIP.836809.3) fields from the ISIMIP archive. Convert precipitation rates to daily mm. Run product_scores w5-pilot for the sensitivity with Swiss ERA5 snapshots.
5. Run swiss_edh with the private credentials described in [Earth Data Hub access](earthhub.md). This requires the Session 7 CDS benchmark for 2007. Run product_scores exact, product_scores w5 and product_report exact in that order. The NCAR and CDS readers remain fallback options. Never mix archive versions within a series.
