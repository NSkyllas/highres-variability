# Session 13 · Do climate products capture individual events?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Six-page report](../reports/highres_report_session13_v1_2026-12-22.pdf) · [Distributions](../results/session-13/distributions.csv) · [Event matching](../results/session-13/scores.csv) · [Intervals](../results/session-13/intervals.csv) · [Local data checksums](../results/session-13/manifest.csv)

**CHELSA has roughly the right number of dry spells but ends them too early, and it misses most heavy precipitation events.** We catalogued individual frost, ice, warm, heatwave, dry, wet and heavy precipitation events over 1990–2019. We then compared both their distributions and their dates with station observations. No climate fields were fitted or corrected.

## Are the event distributions right?

Site means, with equal weight per station. The last column pools all spells across stations and gives the share of seven-day spells that reach day 14.

| Dry spells below 1 mm/day | Per year | Mean duration, days | Reaching day 14 |
|---|---:|---:|---:|
| Netherlands, stations | 58.3 | 4.03 | 26.6% |
| Netherlands, CHELSA | 56.6 | 3.57 | 22.2% |
| Switzerland, stations | 55.4 | 4.39 | 24.3% |
| Switzerland, CHELSA | 56.0 | 3.25 | 18.8% |

The paired persistence deficits are 4.4 percentage points in the Netherlands (95% interval 1.9–7.0) and 5.5 in Switzerland (3.3–7.6). Wet spells show the reverse. In CHELSA 16.8% of five-day wet spells reach day 10 in both countries, against 7.8% and 7.6% observed. Counting spells alone would hide both errors.

Frost differs by country. CHELSA has 10.5 Dutch frost spells per year against 15.1 observed. Swiss frost spells are too long, averaging 8.9 days against 7.0.

## Are the same events detected?

Detection means that a product spell overlaps an observed spell by at least one day, with each event matched once. Values are site means.

| Event | Dutch detection | Swiss detection | Dutch exact onset | Swiss exact onset |
|---|---:|---:|---:|---:|
| Dry spell | 79% | 75% | 58% | 38% |
| Wet spell | 79% | 76% | 62% | 50% |
| Ice spell | 73% | 58% | 54% | 34% |
| Frost spell | 61% | 60% | 36% | 31% |
| Warm spell | 61% | 54% | 40% | 29% |
| Heatwave | 37% | 33% | 18% | 16% |
| Heavy precipitation | 30% | 40% | 28% | 32% |

Dry and wet spells are frequent, so some overlap is expected by chance. We have not estimated a chance baseline. Do not rank event types by detection alone.

A tolerance of three days raises Swiss dry-spell onset agreement to 80%, but Dutch heavy precipitation only to 33%. Date shifts alone do not explain the missed heavy events. Of the Swiss heavy precipitation events in CHELSA, 43% match no observed event.

### Late frost

| January–June frost | Median last frost, days after 1 March | Years with frost after 15 April |
|---|---:|---:|
| Netherlands, stations | 46 | 56% |
| Netherlands, CHELSA | 30 | 25% |
| Switzerland, stations | 59 | 65% |
| Switzerland, CHELSA | 63 | 65% |

These are means of site values. In years with frost in both series, the last frost in CHELSA differs by 18 days on average at Dutch sites and 12 days at Swiss sites. The matching Swiss frequency therefore does not imply matching dates. Session 14 depends on late frost, so treat Dutch frost after warming as a likely underestimate in CHELSA.

## Does CHELSA improve on ERA5?

Differences in detection in percentage points, CHELSA minus ERA5, with each observed event weighted equally. The 95% intervals use 1,000 paired draws of three-year and spatial blocks.

| Event | Netherlands | Switzerland |
|---|---:|---:|
| Frost | +0.4 (−0.1 to 1.0) | +14.6 (9.3 to 20.2) |
| Ice | +0.4 (−0.6 to 1.3) | +15.7 (10.5 to 20.1) |
| Warm | +0.7 (−0.1 to 1.6) | +27.5 (19.3 to 35.9) |
| Heatwave | +1.6 (−0.8 to 5.1) | +26.0 (17.2 to 34.7) |
| Dry | −0.9 (−1.4 to −0.3) | 0.0 (−0.6 to 0.6) |
| Wet | −1.1 (−1.7 to −0.5) | −0.2 (−0.7 to 0.4) |
| Heavy precipitation | +5.2 (1.4 to 8.8) | −6.7 (−10.4 to −3.4) |

Swiss temperature events gain clearly. Precipitation events gain little or lose. E-OBS has higher site-mean detection than CHELSA in every family, but possible reuse of the same stations limits its independence. Shared forcing, point versus grid support and daily reporting boundaries prevent attributing differences to downscaling.

Swiss frost detection falls with elevation (Spearman −0.70 across 86 sites) and duration errors grow (0.84). At the 36 highest sites 49% of frost spells are detected, against 69% at the 31 lowest. Long winter spells merge at altitude, so one product spell can cover several observed ones.

## Sensitivity

[All tests](../results/session-13/sensitivity.csv) compare pooled detection.

- **Dry threshold.** At 0.1 mm CHELSA has 38 Swiss and 39 Dutch dry spells per year against 56 and 57 observed, and detection drops to about 50%. At 2 mm detection rises to 80% and 84%. Avoid thresholds below 1 mm for CHELSA.
- **Interruptions.** Allowing isolated single-day interruptions doubles the mean observed Swiss dry spell from 4.4 to 8.8 days, against 5.1 in CHELSA. The duration deficit widens.
- **Heavy precipitation.** Detection falls from 62% and 57% at 10 mm to 29% and 12% at 50 mm (Switzerland, Netherlands). At 50 mm Dutch events are too rare for conclusions.
- **Flagged years.** Excluding 1991, 2002 and 2007 leaves the main results nearly unchanged. It also changes site membership.

Among [Dutch](../results/session-13/NLD-pairs.csv) and [Swiss](../results/session-13/CHE-pairs.csv) cells with similar annual temperature and precipitation, the median difference in the chance of a seven-day dry spell reaching day 14 is 1.4 and 2.1 percentage points. These contrasts are smaller than the errors at stations. Session 15 will test whether observations support them.

## Definitions

| Event | Rule |
|---|---|
| Frost | Daily minimum below 0 °C |
| Ice | Daily maximum below 0 °C |
| Warm | Daily maximum at least 25 °C |
| Heatwave | At least five days at or above 25 °C, of which three at or above 30 °C |
| Dry | Below 1 mm |
| Wet | At least 1 mm |
| Heavy | At least 20 mm |

An event is an unbroken run of qualifying days. It stays intact across New Year and belongs to the season of its onset. Exposed days are counted separately within each window. A missing day ends a run and marks its boundary as open. Runs with an open boundary are excluded from duration, severity and persistence.

Peak is the lowest value for events below a threshold and the highest otherwise. Severity sums the departures from the threshold. For dry spells it is the accumulated shortfall below 1 mm, so it mostly tracks duration. For heavy precipitation it is the excess above 20 mm. Gap counts the days since the previous event in the same uninterrupted record. Interruptions are zero in the main catalogue by definition and appear only in the sensitivity test.

Station comparisons use calendar years complete in all six series, with at least 20 per site. That leaves 26 Dutch and 86 Swiss sites. Fifty-nine Swiss sites recorded a heatwave. Persistence compares day 14 with day 7 for dry spells, day 4 with day 3 for frost, and day 10 with day 5 otherwise.

## Reading the data

The files are in `~/data/highres/s13`. Keep source-derived data local pending licence review.

- `NLD.h5` and `CHE.h5` hold every CHELSA event on 66,509 Dutch and 69,408 Swiss land cells, about 586 million records in total. `stations.h5` holds 3.1 million records for 115 stations and six series. Each family has an `events` table and an `offset` index delimiting each location.
- `*-summary.nc` holds yearly values for annual, DJF, MAM, JJA, SON, April–September and January–June windows.
- Seven GeoTIFFs per country have 28 bands each. See the [Dutch](../results/session-13/NLD-maps.csv) and [Swiss](../results/session-13/CHE-maps.csv) band lists. Durations and gaps are in days. In band names, n3 counts spells of at least three days and pct14_given7 is the percentage of seven-day spells reaching day 14. First and last dates are zero-based offsets from the window start.
- Event flags add 1 for an open start, 2 for an open end, 4 for inverted extrema and 8 for a mean outside the extrema.

Read one location without loading the archive. Use a station code or a zero-based land-cell index.

```bash
python -m src.highres_variability.thirteen_extract stations dry 260 --product CHELSA
python -m src.highres_variability.thirteen_extract CHE frost 0
```

## Verification

The longest frost, warm, dry and wet runs match [Session 12](session-12.md) exactly in all six shared windows wherever Session 12 has a value. Station events were recomputed and compared field by field. Every map band was read back. The checksums in the manifest were verified against a ZIP bundle. That ZIP and those of Sessions 10–12 were deleted on 22 December 2026 to save space, after each member matched a file on disk. The `*_bundle` modules rebuild them.

## Reproduction

Use the Session 10 daily grids, Session 12 series and Session 8 caches. Run one job at a time under a memory limit.

```bash
for c in stations NLD CHE; do python -m src.highres_variability.thirteen_archive "$c"; done
for c in NLD CHE; do python -m src.highres_variability.thirteen_maps "$c"; done
python -m src.highres_variability.thirteen_scores
python -m src.highres_variability.thirteen_windows
python -m src.highres_variability.thirteen_report
python -m src.highres_variability.thirteen_bundle  # optional, writes 6 GB
python -m pytest -q
```

**Added in Session 15.** Dry and wet spells overlap often by chance. See [detection against chance](session-15.md#6-how-often-are-events-detected-by-chance) before ranking event types.
