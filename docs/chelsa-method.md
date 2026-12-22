# How CHELSA Daily v2.1 works

A guide to the method behind our main product, from the papers, the model page and the released code. We read the code and tested its fingerprints in our data. We did not run the full model, which needs global ERA5 input and at least 64 GB of memory.

Code links point to one version, [`adde9c6` of 19 September 2025](https://code.wsl.ch/karger/chelsa_v2/-/tree/adde9c60b6767e159c86d92bff28d98a04672db4). We cannot confirm that this version produced the files we downloaded.

## In one picture

```mermaid
flowchart LR
  E[ERA5, about 25 km, daily] --> T[Temperature near the ground]
  E --> L[Temperature at 850 and 950 hPa]
  E --> W[Wind and boundary layer]
  E --> R[Rain]
  D[Fine elevation map, about 1 km] --> H[Height difference]
  L --> G[One lapse rate per day]
  T --> TT[tas, tasmin, tasmax]
  G --> TT
  H --> TT
  W --> F[Windward and leeward factor]
  D --> F
  F --> P[prec, daily rain pattern]
  R --> P
  S[Rain gauges, monthly] --> PR[pr, the rain we use]
  P --> PR
```

## Temperature

**fine temperature = ERA5 temperature + lapse rate × (fine height − ERA5 height)**

1. ERA5 temperature is interpolated smoothly to the fine grid.
2. The lapse rate is how much temperature changes with height between the 950 and 850 hPa levels, about 500 to 1,500 m above sea level. There is one value per ERA5 cell and day. [Code](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/chelsa_main.py#L590-L599)
3. The temperature is shifted by that rate times the height difference. [Code](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/saga_functions.py#L1136-L1168)

For example, a valley 1,000 m below the ERA5 surface, on a day with a lapse rate of −5.5 °C per km, becomes 5.5 °C warmer than ERA5.

The daily minimum, mean and maximum all use the same lapse rate: [maximum](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/chelsa_main.py#L711), [mean](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/chelsa_main.py#L757), [minimum](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/chelsa_main.py#L805).

**Use the right ERA5 height.** ERA5 has its own smooth surface, published as geopotential. With it, a straight line explains 97–99% of the differences in average correction between stations in three regions. An average from a terrain map explains only 55–89% ([Session 16](session-16.md#4-why)).

**What follows from this**
- On flat land the height difference is near zero, so CHELSA temperature is almost ERA5 temperature.
- Cold air pooling in valleys at night cannot appear unless ERA5 has it, because the rate comes from the air well above the ground.
- Coasts, cities, soils and vegetation add nothing beyond ERA5.
- No weather station enters this step.

## Rain

**prec = ERA5 rain × fine wind factor ÷ its coarse average**

1. A wind factor marks slopes facing the wind as wetter and sheltered slopes as drier. It depends on daily wind, terrain and the height of the boundary layer. [Code](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/chelsa_main.py#L371-L415)
2. Dividing by the coarse average keeps each ERA5 cell's rain total about the same. [Code](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/saga_functions.py#L1419-L1447)
3. **pr = prec × monthly gauge factor.** The factor compares monthly GPCC gauge totals with the model where gauges exist, adds an allowance for snow and rain that gauges miss, and is interpolated between them. [Model page](https://www.chelsa-climate.org/models/chelsa)

**What follows from this**
- A day without rain in ERA5 stays dry. No step moves rain to another day.
- Drizzle in ERA5 stays as drizzle. The gauge factor corrects monthly totals, not the number of wet days.
- Local summer showers cannot be added.

## Where the papers and the code differ

| Topic | Papers | Released code or v2.1 page |
|---|---|---|
| Gauge correction of rain | [2021 paper](https://doi.org/10.1038/s41597-021-01084-6): ERA5 is corrected with GPCC before downscaling | Model page: applied after downscaling. The step is missing from the released code, apart from a test stub |
| Cloud cover from satellites | 2021 paper uses MODIS cloud for daily rain from 2003 | Not part of the v2.1 rain step we read |
| Lapse rate | [2017 paper](https://doi.org/10.1038/sdata.2017.122): monthly, fitted over many levels of ERA-Interim | Daily, from two levels of ERA5, as in the [2023 paper](https://doi.org/10.5194/essd-15-2445-2023) |
| Sunshine and cloud correction of temperature | Not described for daily v2.1 | A function exists, but nothing in the released code calls it |

The three papers describe related versions. None describes Daily v2.1 exactly, so we treat the model page and code as the best evidence and check them against our data.

## Limits the authors state themselves

From the [2023 paper](https://doi.org/10.5194/essd-15-2445-2023), which applies the same temperature method to other input data:

- One mean daily lapse rate can increase the error in minimum temperature, especially during night inversions and where cold air pools.
- Downscaling does not change the order of the weather in time.
- In flat terrain it adds little and can worsen extremes.
- It cannot resolve convective rain.

Several of our findings therefore agree with limits the authors already published. We measure how large they are at our stations and what they mean for exposure.

## Licence

The code is released under GPL version 3 or later. We link to it and copy none of it. Files and checksums are listed in the [references](references.md#chelsa).
