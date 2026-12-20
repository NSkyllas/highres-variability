# Climate distributions for ecology

[Roadmap](roadmap.md) · [Research practice](research-practice.md) · [Thesis connections](thesis-notes.md) · [Quality warnings](session-2.md)

**What conditions occur, how much exposure accumulates, and when can an organism complete a process?** These are three questions about the same weather sequence. The terminology below organises proposed work. It makes no claim of novelty. The [Dutch baseline](results.md) and [matched station analysis](session-2.md) document what has already been measured.

| View | Sampling unit | Frost | Precipitation |
| --- | --- | --- | --- |
| I · Weather climatology | A day at a given time of year | Probability of a freezing night | Wet-day probability and wet-day intensity |
| II · Exposure climatology | A year or season | Number of frost days | Total precipitation and longest dry spell |
| III · Event climatology | An event, interval or sequence | Final frost and frost following warming | Individual dry spells and rain following drought |

Keep the original dates, location and product identifiers across views. Daily frost probabilities determine the expected seasonal count when summed over the season. Its variance also depends on how days covary. Shuffling daily values within a season can preserve both the distribution of temperatures and the frost count while changing the final frost and longest spell. A distribution of annual maxima gives each year one observation. A distribution of individual spells gives more weight to years with more spells.

## First experiment

Start with roughly 10–15 Dutch KNMI sites and the corresponding CHELSA and ERA5 cells, subject to [Session 3 feasibility](roadmap.md). Include coastal and inland settings, north and south, wet and dry climates, and contrasting temperatures. Choose sites for coverage and representativeness before inspecting scores. Use known strong and weak cases for diagnosis and reserve independent sites or years for evaluation. Document any overlap between selection and evaluation.

For each source, use the same calendar, eligible dates, units and ecological definitions. Preserve native spatial support and specify how grid values reach a station. Compare the three views side by side for frost and precipitation. Start with station plots and annual records. Scale up only after checking seasonal bias, sample support, sensitivity to flags and whether local contrasts can be validated.

## Type I weather climatology

At site $x$ and calendar day $d$, estimate the historical probability that a daily value is at most $z$.

$$
F_x(z \\mid d) = P(X_x \\leq z \\mid d).
$$

Start with empirical distributions for daily minimum, maximum and mean air temperature and total precipitation. Pool observations in a centred 31-day seasonal window and compare 15 and 61 days. Wrap the calendar at New Year, align month and day across leap years and document the treatment of 29 February. Plot estimates through the year and check smoothing against independent years. A wide window can blur a rapid spring transition.

- **Temperature.** Report mean, median, SD, interquartile range (IQR), 5th, 10th, 25th, 75th, 90th and 95th percentiles and probabilities at selected physical thresholds. Compare raw daily values with anomalies relative to a smooth seasonal cycle estimated from training years.
- **Precipitation.** With the pilot threshold, estimate the probability of at least 1 mm and the intensity distribution conditional on reaching it. Retain the unconditional mean, trace amounts and absolute exceedance probabilities. Total precipitation includes snow water equivalent.
- **Tails.** A complete 31-day window across 30 years gives 930 nominal observations and roughly nine nominal observations in each 1% tail. Serial dependence and wet-day conditioning further limit support. Show counts, distinct contributing years and ties. Treat 1st and 99th percentiles, skewness and fitted distributions as extensions requiring validation.

A shaded band between the 5th and 95th percentiles describes the central 90% of historical weather. A confidence interval around either percentile describes uncertainty in its estimation. Label these separately.

### Sources of variation

For a fixed seasonal period with consistent weighting, draw a year $Y$ and then a day within that year. The population variance satisfies

$$
\\operatorname{Var}(X) = E_Y[\\operatorname{Var}(X \\mid Y)] + \\operatorname{Var}_Y[E(X \\mid Y)].
$$

Report within-season variation and interannual variation of seasonal means separately. Daily variation can include the seasonal progression. Repeat on anomalies to isolate shorter fluctuations. State the weights and denominator conventions when estimating the components. Sample variances with different degrees of freedom need appropriate weighting.

For persistence, start with lag-one correlation of temperature anomalies and the probabilities of a dry day following a dry or wet day. Estimate these within comparable seasons, excluding transitions with missing observations. Interannual dependence is harder to estimate from only 30 years.

## Type II exposure climatology

Calculate one value for each complete year or season before summarising across years. For example, count days with minimum temperature strictly below 0 °C. Other candidates include annual totals, hottest and coldest days, wettest one- and five-day totals, longest spells, growing degree days, accumulated heat stress and total suitable days.

Retain annual values indexed by year, latitude and longitude, with season, product, units, thresholds, valid-day counts, quality flags and processing version. Keep daily and annual station records linked. Use a multidimensional format for analysis and GeoTIFFs for mapped summaries. Check that summaries regenerated from annual values reproduce the released maps under the same validity rules.

Report means, medians, SD, IQR, empirical 10th and 90th percentiles, observed range, exceedance counts and denominators. Show precipitation SD in millimetres beside CV. Keep raw variability, trend and residual variability distinct. Quantify paired differences between sites with similar long-term means.

With 30 complete years, empirical annual frequencies change in steps of 1/30, about 3.3 percentage points. Zero observed events still allow a nonzero underlying risk. Treat rare return levels and parametric fits as separate research questions. A historical distribution across a warming period describes that period. Detrending answers a different question about fluctuations. For future comparisons, report absolute shifts before dividing by historical local SD, flagging zero or unstable denominators.

## Type III event climatology

Define the event and the population being sampled before estimating probabilities. Preserve site, source, year, onset, end, duration, intensity, event identifier, exposed time, quality flags and whether either boundary is unobserved.

- **Occurrence and timing.** Report the proportion of complete seasons with an event and the distribution of dates conditional on occurrence. Separate event absence, missing observations, misses and false alarms. For the pilot, retain January–June frost dates as offsets from 1 March.
- **Frequency and intensity.** Count distinct events per season and per exposed day. Report peak magnitude and accumulated severity in physical units. Define how brief interruptions split or join events.
- **Duration and persistence.** Estimate the fraction of spells lasting at least a given length. For a spell sampled at onset, the probability of reaching ten days given that it reached five is the fraction reaching ten divided by the fraction reaching five, if the denominator is positive. Sampling spells on a random day favours longer spells.
- **Waiting time and sequence.** Specify the starting cue, such as a warming transition, and count days to the next frost or rain. Mark incomplete follow-up. Preserve cross-year events in the event catalogue even when the annual baseline splits spells at New Year. Missing days cannot establish uninterrupted exposure.

For a fixed date $t$ within a defined season, let $E$ mean any frost in that season and $T$ its final frost date. The unconditional probability of frost strictly after $t$ is

$$
P(E) [1-F_T(t \\mid E)].
$$

If the biological date varies annually, compare the actual transition and subsequent weather in the same site-year. Include complete frost-free seasons in the risk denominator. A retrospective last-frost date cannot serve as a cue available to an organism in real time.

## Climatic opportunity windows

The [thesis](thesis-notes.md) motivates asking how much of a season an organism can use. Choose a process, life stage, habitat, adjustment range and criterion for failure with an ecologist. Compare a fixed calendar window with one defined annually by an independently validated transition.

Define daily suitability from the joint weather record. A purely illustrative rule might require mean temperature above 12 °C, maximum below 30 °C and precipitation below 2 mm. These thresholds have no default biological interpretation. Preserve continuous values so alternative rules can be tested.

For each season report its length, suitable-day count, number and duration of interruptions, first and last qualifying intervals, longest suitable run and number of distinct qualifying spells. Distinguish qualifying spells from overlapping possible start dates. For a required duration $L$, estimate the fraction of complete seasons where the longest run reaches $L$. This measures feasibility under the assumed rule.

For example, two hypothetical 90-day seasons each have 60 suitable days. If their longest runs are 25 and 8 days, only the first accommodates a 14-day uninterrupted process. Where biological evidence supports it, test tolerated interruptions, partial recovery, cumulative development or stage-specific requirements. A feasible interval alone cannot establish behaviour, survival or reproductive success.

## Validation and uncertainty

| Dimension | Question | First checks |
| --- | --- | --- |
| Distributional | Are typical values, spread and tails reproduced? | Empirical cumulative curves, quantile bias, SD ratio and threshold probability error |
| Chronological | Are events and anomalous years correctly identified? | Paired bias, RMSE, temporal correlation, event misses, false alarms and timing error |
| Spatial | Are observed differences between locations recovered? | Paired-site contrasts, sign, magnitude, distance and independent spatial coverage |
| Ecological | Does the choice of product alter the inference? | Exposure classification, timing relative to a transition and probability of a qualifying interval |

A product could reproduce the long-term distribution of final frost dates while assigning them to the wrong years. Conversely, high correlation can coexist with a systematic bias. The [Dutch findings](earthhub.md) motivate testing both properties. Introduce Wasserstein distance only if a single measure of distributional difference in physical units adds information beyond quantile errors.

Keep raw observations and quality flags. Show sensitivity to suspect dates with matched exclusions across products. For example, [Session 2](session-2.md) found that removing 9 March 2007 changed the median CHELSA correlation for annual coldest night from 0.51 to 0.88. Flag affected years and report how exclusions change eligibility, especially when an event could have occurred in the gap.

Resample complete years together across sites and products, preserving daily order and cross-variable dependence. Compare blocks of consecutive years where warranted. Assess contrasts within each replicate and explain limits from trends and short records. Separate sampling uncertainty from observation error, differences among products, sensitivity to definitions and spatial representativeness. ERA5 is a shared input and cannot serve as independent ground truth.

## Joint distributions and future uses

Joint conditions cut across all three views. Begin with empirical frequencies of hot and dry days, warm and dry years, frost after warming, or heavy rain following drought. Retain the actual pairing of variables and dates. Test more elaborate dependence models only when simpler summaries fail a defined application.

Future projections should retain the same definitions and historical reference thresholds. A weather generator should reproduce seasonal distributions, interannual spread, persistence, compound events and opportunities in withheld observations. An explorer could then expose the validated data, thresholds, flags, uncertainty and appropriate spatial scales for particular questions.
