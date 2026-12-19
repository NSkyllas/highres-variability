# Analysis decisions

## 19 December 2026

- Use the CHELSA grid without resampling. Select pixel centres inside the Natural Earth 1:10m Netherlands polygon and outside mapped lakes. Retain islands within the European window. Small waterways and coastal cells remain uncertain at this scale.
- Cache raw unsigned integers with source URL and ETag. Convert tenths of kelvin to °C and tenths of mm to mm after masking 65535. Use bias-corrected precipitation only.
- Require complete daily records per annual metric and complete annual series for maps. Restrict station comparisons to common observations and compute annual metrics on complete paired years.
- Split spells and five-day precipitation windows at year boundaries. Dry means below 1 mm and frost means below 0 °C. Calculate sample SD with one degree of freedom lost and linear residual SD with two. Report precipitation CV only for positive means.
- Use annual NumPy arrays for the pilot. One variable and one year of land cells fit into memory, avoiding a distributed processing dependency. Store raw and intermediate arrays outside Git.
