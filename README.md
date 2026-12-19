# highres-variability

**How much does climate vary from year to year at sites with similar long-term averages?**

Two sites can receive the same annual rainfall, yet one may experience a predictable summer dry spell while the other alternates between wet summers and prolonged drought. For an ecologist studying seedling survival, the duration and timing of those dry spells may matter more than the annual total.

This project will derive per-pixel measures of temperature and precipitation variability, extremes and persistence from [CHELSA daily v2.1](https://www.chelsa-climate.org/datasets/chelsa_daily). The first study area is the European Netherlands, on CHELSA’s native 30 arc-second grid (roughly 1 km).

**Status — planning.** The repository contains the [research and implementation roadmap](docs/roadmap.md). There is no runnable pipeline or published dataset yet. The next step is a one-month download and processing benchmark.

## The first eight maps

For each land pixel, we will calculate one value per year and then summarize the annual series over 1990–2019. The three-year development subset (2017–2019) is for testing only.

| Question | Temperature | Precipitation |
| --- | --- | --- |
| What is typical? | Mean of annual mean air temperatures (°C) | Mean annual precipitation (mm) |
| How much do years differ? | Standard deviation of annual means (°C) | Coefficient of variation of annual totals (%) |
| How severe is a typical year’s extreme? | Mean of annual highest daily maxima (°C) | Mean of annual longest dry spells (days) |
| How predictable is exposure? | Standard deviation of annual frost-day counts (days) | Standard deviation of annual longest dry spells (days) |

A frost day has a minimum air temperature below 0 °C. A dry day receives less than 1 mm of precipitation.

## How to interpret the maps

The grid spacing describes where estimates are available. How well they capture local frost, heavy rain and persistent dry spells is an empirical question. We will compare individual metrics with [KNMI station observations](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/data-ophalen-vanuit-een-script) before recommending them for ecological use.

Planned outputs include GeoTIFF layers for GIS, a multidimensional dataset for analysis, and documentation of coverage, calculations and validation results. See the [roadmap](docs/roadmap.md) for the data sources, methods and milestones.
