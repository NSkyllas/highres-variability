# How we choose climate variables and statistics here

The general preferences are now in two skills, so that other projects can use them: [science-climate-ecology](../.agents/skills/science-climate-ecology/SKILL.md) for variables, climate data and ecological meaning, and [science-analysis](../.agents/skills/science-analysis/SKILL.md) for tests, uncertainty and new methods. They grew out of [chapters 1, 4, 5 and 6 of the thesis](thesis-notes.md). This page keeps the choices specific to this project. Values used in an Arctic case study need a fresh ecological justification here.

## Default tests in this project

- Report signed bias, RMSE or mean absolute error, correlation over time and spatial agreement, with stations beside estimates.
- Use fixed reference percentiles by month or season. Use an empirical return period only when the record supports it.
- State the mask, support and order of averaging. Variability of a regional mean differs from the average of local variability.
- Flag ratios with a small denominator, and leave them undefined for zero SD.

## Application to the Dutch pilot

- Present precipitation SD in millimetres beside CV. CV is useful for relative contrasts across wet and dry regimes. Temperature stays in °C. Show raw and detrended variability together when separating long-term change from year-to-year variation matters.
- Use annual frost counts as the starting diagnostic. Before adding another index, examine the dates of frost, how those dates vary among years and whether ERA5, CHELSA and KNMI agree on the years and locations affected.
- For precipitation, place daily extremes in the seasonal cycle. Report empirical magnitudes and dates. A local monthly 99th percentile from 30 years has only about nine nominal exceedances per calendar month across the entire record. Show the sample size and ties. Avoid century-scale return levels.
- Keep the chapter 4 nutrient-peak proxy, flexibility ranges and chapter 5 snow-cover thresholds tied to their original questions. A growing-degree threshold or fixed April–September season is a sensitivity assumption until supported by process-specific evidence.
- Keep the existing rank correlations, block resampling and alternate thresholds available as supporting checks. The main narrative should lead with physical magnitudes, timing and interannual variation.

Record assumptions in the [decision log](decisions.md).
