# Analysis decisions

## 19 December 2026

- Use the CHELSA grid without resampling. Select pixel centres inside the Natural Earth 1:10m Netherlands polygon and outside mapped lakes. Retain islands within the European window. Small waterways and coastal cells remain uncertain at this scale.
- Cache raw unsigned integers with source URL and ETag. Convert tenths of kelvin to °C and tenths of mm to mm after masking 65535. Use bias-corrected precipitation only.
- Require complete daily records per annual metric and complete annual series for maps. Restrict station comparisons to common observations and compute annual metrics on complete paired years.
- Split spells and five-day precipitation windows at year boundaries. Dry means below 1 mm and frost means below 0 °C. Calculate sample SD with one degree of freedom lost and linear residual SD with two. Report precipitation CV only for positive means.
- Use annual NumPy arrays for the pilot. One variable and one year of land cells fit into memory, avoiding a distributed processing dependency. Store raw and intermediate arrays outside Git.

## Station comparisons

Treat KNMI trace precipitation (−1 in tenths of a millimetre) as zero.
Use the grid cell containing each reported station location. Keep stations
outside the land mask in the diagnostic table and exclude them from medians.
For the full baseline require at least 20 complete paired years per annual
metric or 7,300 paired days per daily metric. For the pilot require three
complete years or 1,095 days. These filters can select different stations.
Report medians across stations. Bias and quantile differences are CHELSA
minus KNMI, and SD ratios are CHELSA divided by KNMI.
