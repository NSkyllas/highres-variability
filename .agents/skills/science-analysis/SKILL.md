---
name: science-analysis
description: How to design an analysis and how strongly to state its results. Use when choosing variables, statistics, models or comparisons, when judging data or a model against observations, and when explaining why a result looks as it does.
---

# Science analysis

Field-specific preferences are in the `project` skill and the documents it names. They win where they are more specific.

## Design

- Start from the process or decision studied, then choose the measure. Ask what conclusion could change if we knew it.
- Prefer methods the maintainer already uses. Add a new statistic only when a familiar one cannot answer the question. Show both on the same data.
- Keep physical units. Show numerator and denominator beside any ratio, and leave it undefined when the denominator is near zero.
- Fit the method to the sample. Count independent units, not rows.
- Every threshold needs a reason and a tested range, as in "Parameter register" in the `science-review` skill.

## Fair tests

- Compare with a **simple alternative that could plausibly work**, such as the average, last year or a one-variable model. Beating "no difference" alone shows little.
- Keep related observations together when leaving data out or resampling: nearby places, neighbouring years, or the same individual.
- For a rate of detection, report what chance would give.
- Compare all candidates on the same cases.
- Adjust for many tests, or say how many were made.

## Prediction models

- Say first whether the aim is to predict or to explain. A black box may predict, cautiously. It does not explain.
- Prefer the simplest model that does the job. A complex one must clearly beat it on the same unseen data.
- Test on whole places, years or individuals the model has not seen, matching how it will be used. Tune on the training data only, and touch the final test once.
- Say where the model leaves the range of its training data. Do not trust it there without a separate test.
- Check whether its stated certainty is right, not only its average error.

## Uncertainty

- Keep sources apart: limited sample, measurement, choice of data or model, and error shared by all. Do not add up sources that overlap.
- **Agreement is not proof.** Check whether sources share inputs before counting them as independent evidence. Their spread is then a lower bound.
- Separate variation between places, between years and between models.
- Observations have errors too. State what one measurement can represent.

## Explanations

An explanation stays a proposal until the maintainer has understood and agreed with it. The label below says how strong the evidence is, not whether it is agreed.

Say which kind each explanation is:

| Label | Meaning |
|---|---|
| **Confirmed** | A check written beforehand supports it |
| **Consistent but untested** | It fits, but nothing tested it directly, or the check came afterwards |
| **Contradicted** | A check disagrees |
| **Not explained** | The known method or theory does not account for it |

An explanation matched to a finding after the fact, including your own, is a hypothesis until tested: label it consistent but untested, never confirmed.

Read how a dataset or model was made before explaining its errors, and cite the paper and code version.

## Wording

- Give the size of an effect with its uncertainty, not only whether it is significant.
- "No difference shown" is not "no difference". Call a case untested when the sample is too small.
- Limit each claim to the places, times and conditions tested.
- Separate what was measured from what it may mean.
