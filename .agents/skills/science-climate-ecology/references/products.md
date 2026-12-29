# Notes on climate products

Checked in December 2026 in the highres-variability project. Products change, so check the version and date before relying on a line. Details and sources are in that project's `docs/chelsa-method.md`, `docs/session-17-protocol.md` and `docs/session-17-reanalysis-protocol.md`.

| Product | Source of its weather | Worth knowing |
|---|---|---|
| ERA5 | ECMWF reanalysis, about 31 km | Its surface is smoother than real terrain. Use its own surface height |
| ERA5-Land | ERA5, on 9 km | Temperature adjusted for height. Rain only interpolated |
| AgERA5 | ERA5, on 0.1° | Daily values follow local time. Trained on ECMWF's finer forecast model |
| CHELSA Daily v2.1 | ERA5, on about 1 km | Height correction for temperature, wind and terrain for rain, then monthly gauges. Rain days stay those of ERA5. Fault in mountain temperature, 3 September–22 December 2016 |
| TerraClimate v1.1 | ERA5 changes over CHELSA averages, monthly | Not independent of either |
| WorldClim historical | CRU station grids, monthly | Not based on ERA5. No daily values |
| E-OBS | Interpolated European stations | May contain the stations you validate with |
| MERRA-2 | NASA reanalysis, 0.5° × 0.625° | The corrected rain (`PRECTOTCORR`) uses gauges, fading from 42.5° to 62.5° latitude |
| JRA-3Q | Japanese reanalysis, about 40 km | Hourly extremes and rain available without a login |

- **Reanalyses share observations.** Agreement between ERA5, MERRA-2 and JRA-3Q is not proof.
- **ERA5's 10-member ensemble** leaves out systematic errors. ECMWF calls it generally too narrow.
