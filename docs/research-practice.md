# How we choose climate variables and statistics

Working preferences for this project, grounded in [chapters 1, 4, 5 and 6](thesis-notes.md) and the author's request to keep the methods familiar. These guide new analyses. Values used in an Arctic case study need a fresh ecological justification elsewhere.

## Begin with the constraint

Write one sentence naming the organism or system, the process, when and where it happens, and the adjustment available to it. When no species or observations have been chosen, label the calculation a climate diagnostic. Keep environmental exposure, behavioural flexibility and demographic consequences distinct.

Before adding a predictor, ask what ecological conclusion could change if we knew it. Prefer one interpretable example that tests an assumption over a longer list of indices.

## Default variables and summaries

| Question | Preferred representation | Interpretation to retain |
| --- | --- | --- |
| What conditions occur? | Near-surface air temperature in °C, precipitation in mm, daily minima and maxima, annual or seasonal means and totals | Separate rainfall and snowfall when phase matters and the inputs allow it. Total precipitation is insufficient for that distinction. |
| When is an opportunity available? | Day of year of onset and end, duration in days and the annual distribution of those dates | Define the window from an observed or physically justified transition. Show the calendar reference beside a moving window. |
| How consistent is it? | Local interannual SD in the original units alongside the mean, annual values and distribution | Calculate within each site over years. Report spread across sites, products or models separately. Keep the underlying trend visible. |
| How unusual is a change? | Shift in days, °C or mm, then the signed shift divided by the historical local SD when two meaningful periods exist | Show both numerator and denominator. Leave the ratio undefined for zero SD and flag unstable small denominators. A ratio of one describes scale, not a significance threshold or a limit to adaptation. |
| When do extremes matter? | Fixed reference percentiles by month or season, exceedance frequency, day of year, intensity, persistence and clustering | Show absolute thresholds and counts with the number of exposed days. Keep the original threshold fixed across comparisons. Use an empirical return period only when the record supports it. |
| Where does the result hold? | Habitat masks, mapped differences, area-weighted regional means and contrasts between regions with different baseline climates | State the mask, support and aggregation order. Distinguish variability of the regional mean from the average of local variability. |
| Is the result credible? | Observations beside estimates, signed bias, RMSE, temporal correlation, spatial agreement and held-out comparisons where possible | Evaluate the derived date, event or window itself. Carry product choice and sample uncertainty into the ecological conclusion. |

## Application to the Dutch pilot

- Present precipitation SD in millimetres beside CV. CV is useful for relative contrasts across wet and dry regimes. Temperature stays in °C. Show raw and detrended variability together when separating long-term change from year-to-year variation matters.
- Use annual frost counts as the starting diagnostic. Before adding another index, examine the dates of frost, how those dates vary among years and whether ERA5, CHELSA and KNMI agree on the years and locations affected.
- For precipitation, place daily extremes in the seasonal cycle. Report empirical magnitudes and dates. A local monthly 99th percentile from 30 years has only about nine nominal exceedances per calendar month across the entire record. Show the sample size and ties. Avoid century-scale return levels.
- Keep the chapter 4 nutrient-peak proxy, flexibility ranges and chapter 5 snow-cover thresholds tied to their original questions. A growing-degree threshold or fixed April–September season is a sensitivity assumption until supported by process-specific evidence.
- Keep the existing rank correlations, block resampling and alternate thresholds available as supporting checks. The main narrative should lead with physical magnitudes, timing and interannual variation.

## Adding a method

Introduce a new measure when an existing one cannot answer a stated question. Explain the missing information, demonstrate the method alongside the familiar statistic on the same observations, and record whether it changes the interpretation. Keep it secondary until that contribution is clear. Document assumptions in the [decision log](decisions.md).
