# Core set of variables, metrics and methods

A small, fixed set that every report and the manuscript start from. It connects to the maintainer's earlier work: Skyllas et al. (2026, Int. J. Biometeorol.), the nutrient-peak study (J. Biogeogr. 2026) and the time-of-emergence study (Sci. Rep. 2025). Their findings are in `~/GIT/research-knowledge/findings/`. Agreed with the maintainer on 29 December 2026.

Earlier work stays as it is. Distributions, event catalogues, joint conditions, `rx5`, summer days, seasonal maps, monthly-versus-daily tests and the growing season are extensions outside the core. Each points back to a core metric where it can.

## Variables

The four CHELSA daily inputs: `tas`, `tasmin`, `tasmax` and `pr` (see [variables](variables.md)). Precipitation includes snow. Rain and snow are not separated, because that would mean building a product of our own. This limits interpretation in Switzerland more than in the Netherlands.

## Annual metrics

One value per pixel or station and calendar year. Six measures: the typical value and both extremes of temperature and of precipitation.

| Question | Metric | Variable | Unit | Existing file |
|---|---|---|---|---|
| Typical | Mean temperature | `tas` | °C | `temp` |
| Typical | Total precipitation | `pr` | mm | `rain` |
| Extreme | Hottest day (TXx) | `tasmax` | °C | `hot` |
| Extreme | Coldest night (TNn) | `tasmin` | °C | `cold` |
| Extreme | Wettest day (Rx1day) | `pr` | mm | `rx1` |
| Extreme | Longest dry spell, below 1 mm per day | `pr` | days | `dry` |

## Exposure metrics, in layer 3

Moved out of the core on 30 December 2026 ([feedback point 2](feedback/highres_report_iteration2_v1.md)): frost days (minimum below 0 °C, `frost`) and the two local limits below. They are points on the daily distributions, so they belong to layer 3, the daily weather beneath the core; they are calculated as before, except for the change of percentile and season below.

### Local limits

Where no physical limit exists, thresholds are relative to the local climate. One value per pixel or station over the period.

| Limit | Definition | Unit |
|---|---|---|
| Hot-day limit | 95th percentile of daily maximum temperature, April–September | °C |
| Heavy-precipitation limit | 95th percentile of daily precipitation on all days, April–September | mm |

One rule for both since 30 December 2026 ([feedback point 4](feedback/highres_report_iteration2_v1.md)): the 95th percentile within April–September. Sensitivity: the 90th and 99th percentiles, and the whole year. Both use all days, not wet days only (interaction I1, 30 December 2026): products have 25–45% more wet days, mostly light, which would lower a wet-day percentile for that reason alone. Where fewer than 5% of April–September days are wet, the limit is below 1 mm and is reported as missing. A limit's error is divided by the limit's own SD between years (the same percentile computed within each year at the station), not by the SD of the hottest or wettest day (30 December 2026). Until then the hot-day limit was the 90th percentile (Session 17) and the heavy-rain limit used the whole year; the iteration 2 report, version 1, shows those.

Map the limit itself. A count of days above a limit taken from the same period averages about the same everywhere, so counts are reported only to compare products, or the two half-periods against a limit from the whole period. Physical limits stay fixed: 0 °C for frost and 1 mm for a dry day.

## Summaries across years

The same three for every annual metric (since 30 December 2026, [feedback point 3](feedback/highres_report_iteration2_v1.md)).

1. Mean.
2. Sample SD across years, in physical units. Precipitation CV only for annual totals.
3. Change between halves: the mean of 2005–2019 minus the mean of 1990–2004, in physical units and divided by the SD across years. This matches the signal-to-noise of the nutrient-peak study and the time-of-emergence study, and the scale of the error labels.

Scored against stations, beside the three summaries (since 30 December 2026, [feedback point 8](feedback/highres_report_iteration2_v1.md)): the Pearson correlation of annual values, product with station, over the shared years. It asks whether a product puts the good and bad years in the right order, which the mean and the SD cannot show.

Sensitivity check, not a summary: the linear trend per decade, which the literature quotes, and the SD around it (detrended SD).

## Methods

- Period 1990–2019. Swiss temperature without 2016 ([why](without-2016.md)).
- Complete years only, with the number of valid years kept.
- Variability is calculated locally, then averaged. Never from a regional mean, which smooths it away (Sci. Rep. 2025).
- No 99th percentiles and no empirical return periods. Thirty years cannot support them; annual maxima are the 30-year form.

## Reporting

- Absolute values beside relative ones.
- Regions and stations beside overall means.
- Mean ± SD across years, with the number of valid years.
- Validation against stations in physical units and as a fraction of the SD across years, always both. For the mean, also as a fraction of the spread of station averages across the region, the scale of differences between places.
