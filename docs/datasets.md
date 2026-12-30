# Datasets used in Session 17

One row per dataset, for 1990–2019 without 2016. Nothing here is in Git. Paths are under `~/data/highres`. *To check* means the terms have not been read yet, and nothing derived from that dataset should be shared until they are.

## Stations, the main reference

| Dataset | Provider | Variables used | Licence | Script |
|---|---|---|---|---|
| Dutch automatic stations | [KNMI](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/daggegevens-van-het-weer) | Daily mean, minimum, maximum, rain | To check | `sources` |
| Swiss automatic stations | [MeteoSwiss](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) | Same | To check | `swiss` |
| German stations, version 24.3 | [German Weather Service](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/) | Same | CC BY 4.0 | `sixteen_sites` |
| French stations | [Météo-France](https://www.data.gouv.fr/datasets/donnees-climatologiques-de-base-quotidiennes) | Daily minimum, maximum, rain | Licence Ouverte 2.0 | `sixteen_sites` |

## Products

| Dataset | Provider | Grid | Variables used | Licence | Script |
|---|---|---|---|---|---|
| CHELSA Daily v2.1 | [CHELSA](https://doi.org/10.16904/envidat.687) | About 1 km | Daily mean, minimum, maximum, rain | To check | `sixteen_archive` |
| ERA5 | [ECMWF](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | 0.25° | Same | To check | `sixteen_archive` |
| ERA5-Land | [ECMWF](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land) | 0.1° | Same | To check | `sixteen_archive` |
| AgERA5 | [Copernicus](https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators) | 0.1° | Same | To check | `sixteen_archive` |
| E-OBS | [ECA&D](https://surfobs.climate.copernicus.eu/dataaccess/access_eobs.php) | 0.1° | Same | To check | `sixteen_archive` |
| WorldClim 2.1 with CRU TS 4.09 | [WorldClim](https://www.worldclim.org/data/monthlywth.html) | 2.5′ | Monthly minimum, maximum, rain | To check | `seventeen_archive` |
| TerraClimate v1.1 (CHELSA V2.1 normals + ERA5 anomalies) | [Climatology Lab](https://www.climatologylab.org/terraclimate.html) | 1/30°, about 4 km | Same | To check | `seventeen_archive` |
| MERRA-2 | [NASA POWER](https://power.larc.nasa.gov/) | 0.5° × 0.625° | Daily minimum, maximum, rain | To check | `reanalysis_archive merra` |
| JRA-3Q | Japan Meteorological Agency, through [NCAR](https://gdex.ucar.edu/datasets/d640000/) | 0.375° | Same, from hourly values | To check | `reanalysis_archive jra` |
| KNMI maps Tg1 v5, Tn1 v2, Tx1 v2, Rd1 v5 | [KNMI](https://dataplatform.knmi.nl/dataset/rd1-5) | 1 km | Daily mean, minimum, maximum, rain | CC BY 4.0 | [Session 4](session-4.md) |

`sixteen_archive` holds the German and French sites. Values at the Dutch and Swiss stations come from Sessions 2–13, whose guides name the scripts.

The monthly products, both extra reanalyses and the KNMI maps were downloaded on or before 22 December 2026. Download dates of the older files are in the guides of their sessions.
