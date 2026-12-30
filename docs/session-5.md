# Session 5 · Do the right days occur together?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

[Four-page report](../reports/highres_report_session5_v1_2026-12-20.pdf) · [Annual and seasonal records](../results/session-5/years.csv) · [Paired scores](../results/session-5/scores.csv) · [Individual stations](../results/session-5/stations.csv) · [Event tests](../results/session-5/events.csv)

**Dutch result, 1990–2019.** CHELSA locates the date of accumulated warmth quite closely, but it misses many frosts after that date. It also distributes precipitation over more days than observed, changing whether an uninterrupted interval appears available. A timing estimate alone would give a misleading impression of how well the product describes the subsequent weather.

This follows the [thesis questions](thesis-notes.md) about timing, interruptions and flexibility. The tests describe climate. No species, life stage, behavioural adjustment or demographic outcome has been calibrated. The official KNMI grid retrieval in [Session 4](session-4.md) is separate. All validation here uses station observations.

## A fixed window and a moving cue

For every spring start from 1 March to 31 May, include that day and the following 6, 13 or 20 days. Air frost means a daily minimum below 0 °C. For the shift experiment require coverage at the baseline and both alternatives, ten days earlier and later. The start must lie within the 92-day range. The window can extend into June.

| Start for 14 days | Station-years | Frost observed | CHELSA misses / false alarms | ERA5 misses / false alarms |
|---|---:|---:|---:|---:|
| 5 April | 875 | 604 | 273 / 7 | 280 / 8 |
| 15 April | 875 | 450 | 247 / 5 | 256 / 3 |
| 25 April | 875 | 195 | 162 / 2 | 165 / 2 |
| Observed 250 GDD5 date for every source | 816 | 115 | 95 / 1 | 98 / 1 |
| Each source’s own 250 GDD5 date | 791 | 113 | 90 / 4 | 93 / 4 |

For the 15 April start, **54.9% of observed frost events were missed by CHELSA**. Among the 667 intervals CHELSA classified as frost-free, 247 (37.0%) actually contained frost. Omitting all three flagged years leaves 212 misses among 389 observed frosts. Coverage falls to 29 stations. A window starting ten days earlier increased observed exposure by 17.8 percentage points on average across sites (joint 95% interval 4.9–32.2). CHELSA and ERA5 gave the same direction. Exposure remains systematically underestimated.

The station-cue test fixes the date across products. The own-cue test combines errors in the date and following conditions. Eligibility differs, so differences between their counts cannot be attributed solely to the cue. A retrospective shift before a cue assumes information that might not be available in real time.

[Shift scores](../results/session-5/spring_scores.csv) give pooled counts and equal-site changes relative to the unshifted start. [Paired dates and minima](../results/session-5/spring_years.csv) permit inspection of individual cases. The [spring curves](../results/session-5/spring_curve.csv) and [event table](../results/session-5/events.csv) use all complete records at each start, including four extra station-years at 15 April. The [window archive](../results/session-5/spring.npz) contains minimum temperature and longest frost-free run for every start. Array axes are year, zero-based day from 1 March, station and source. Missing minima are NaN and missing runs are −1.

## Thermal timing, variability and persistence

- Sum positive daily mean temperature departures above 5 °C from 1 January. Record the first crossing of 100, 250 and 500 °C days. For 250, median station MAE was 2.00 days for CHELSA and 2.15 days for bilinear ERA5. The station-average paired gain was −0.014 days (−0.155 to +0.146). The difference of medians and mean paired gain can have different signs. Median observed interannual SD was 10.30 days. CHELSA reproduced much of the year-to-year variation (median r = 0.981).
- For spring warming, find the first six consecutive daily means above 10 °C within March–June. Define thermal season onset as the first six above 5 °C within January–June and termination as the first six below 5 °C within July–December. Date each run by its first day. Length is termination minus onset. Express dates relative to 1 March, keeping leap days. Require complete calendar years and leave unreached transitions missing. Only 22 sites support termination and length. Early winter warmth can trigger a January onset. These are diagnostic rules, not measured plant phenology.
- Median CHELSA MAE for warming, onset, termination and length was 2.93, 6.13, 1.09 and 7.04 days respectively. Onset RMSE was 17.45 days, showing the influence of occasional large errors.
- Estimate a separate daily mean-temperature climatology for each source and site, using shared available days from all other calendar years. Pool 31 centred days with circular year boundaries and at least ten equivalent years of daily support. Exclude leap day in fitting and interpolate its baseline from adjacent days. Compare 15 and 61 days. April–September median within-season anomaly SD stayed within 2.82–2.83 °C for CHELSA and 2.84–2.86 °C at stations. No threshold was selected by optimizing these scores.
- Lag one is the Pearson correlation of adjacent anomalies within the season. Daily change is the mean absolute first difference of daily means, also calculated for anomalies. For April–September the median station lag-one correlation was 0.765 versus 0.785 for CHELSA. Raw day-to-day change averaged 1.48 versus 1.42 °C at the median site.
- Count longest consecutive frost, warm (maximum at least 25 °C), wet (at least 1 mm) and dry (below 1 mm) runs. Apply the [KNMI heatwave rule](https://www.knmi.nl/kennis-en-datacentrum/uitleg/hittegolf) locally, requiring at least five consecutive maxima of 25 °C or more including three or more at least 30 °C. Keep the longest qualifying duration, zero when absent. This differs from the earlier strictly greater than 25 °C day count. Local events confined to June–August differ from national declarations at De Bilt. Of 320 observed station-summers with a heatwave, CHELSA missed 159 and ERA5 missed 163. Both had four false alarms.

## How precipitation changes the opportunity

For April–September, the median wet-day fraction was 32.6% observed, 43.6% in CHELSA and 44.0% in ERA5. The wettest 10% of all days (round the count up) supplied 64.8%, 51.1% and 49.8% of precipitation respectively. A zero total gives undefined concentration. The grid spreads rain over more days even when annual totals compare favourably. Point gauges and spatial averages have different support.

For March–May and April–September count days with mean temperature above 5 °C, no air frost and precipitation below 1 mm. Count distinct uninterrupted spells, mean duration (zero when absent), longest duration and whether seven consecutive days fit. Vary required duration and precipitation threshold separately. In 782 April–September station-years, a 14-day run occurred in 594 observations, 449 CHELSA cases and 412 ERA5 cases. CHELSA missed 178 runs and added 33. The mean paired difference in occurrence was −18.3 percentage points (−27.4 to −8.4). The rank correlation of site frequencies was 0.17.

**Input substitution.** Using station precipitation and CHELSA temperatures produced 611 qualifying seasons, with zero misses and 17 false alarms. The reverse combination produced 428, with 189 misses and 23 false alarms. This identifies the influential input under this rule. It cannot isolate the cause of the precipitation error. At 0.1 mm, traces and spatial averaging matter strongly. At 5 mm almost all seasons qualify. A biological threshold needs independent justification.

## Support and uncertainty

The [KNMI automatic network](https://www.knmi.nl/nederland-nu/klimatologie/daggegevens) supplies daily means, minima, maxima and total precipitation. Treat recorded traces below 0.05 mm as zero. Use the containing CHELSA v2.1 land pixel and daily ERA5 bilinearly interpolated to that centre as in [Session 3](session-3-extension.md). ERA5 days start at midnight UTC and CHELSA retains published dates. Day-boundary, station-history and point-versus-grid effects remain. The full eligible network was previously examined. This is a retrospective assessment.

Require complete inputs per metric and 20 paired years per site. MAM, JJA, SON and April–September span 1990–2019. DJF spans December 1990–February 1991 through December 2018–February 2019. Spells stop at boundaries. The [score table](../results/session-5/scores.csv) reports station medians, including temporal r for nonconstant series and sample SD over years. Gains are the equal-site mean reduction in absolute error relative to ERA5. The gain columns are repeated on both model rows. Positive favours CHELSA. For event occurrence, bias is model minus station frequency. Percentile intervals use 1,000 matched resamples of circular three-year blocks and occupied 50 km spatial squares as in Session 4. These exploratory intervals omit multiple-testing adjustment and observation uncertainty.

Sensitivity rows omit 2007 or all [flagged years](session-2.md) (1991, 2002, 2007) from scoring, removing both winters touching each excluded year. The climatology remains fixed. Eligibility can change. Zero variance gives undefined correlation. Pooled event counts weight longer records more heavily than station-average changes.

## Reproduce

With the Session 3 daily caches and KNMI records present, run the following from the repository root. Remove the local session5 panel cache before rerunning against changed source files.

```sh
python -m src.highres_variability.sequences
python -m src.highres_variability.sequence_scores
python -m src.highres_variability.spring_trial
python -m src.highres_variability.sequence_events
python -m src.highres_variability.session_five_report
```

[Session 6 network screening](network-screen.md) is separate. No additional study region has been selected.
