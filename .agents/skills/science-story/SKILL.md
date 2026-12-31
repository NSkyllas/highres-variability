---
name: science-story
description: Turning results into a clear story with real-life meaning, in text, figures and maps. Use when outlining or writing a report, manuscript, summary or talk, and when making a figure for a reader.
---

# Science story

Start only from results the maintainer has understood. Afterwards, check the text with `science-review`.

## Find the message

- Write the main message in one sentence without jargon. If that fails, the result is not yet understood.
- Say what it means for a real animal, place or decision, and only as far as the evidence reaches.
- Agree the message and outline with the maintainer before writing.

## Build it in layers

1. **Story:** the question, what we found, how sure we are and what it means.
2. **Steps:** how raw data became that conclusion, and what could go wrong.
3. **Record:** tables, checks, failed attempts and code.

Keep everything, but not everything in the story. A limit that changes the conclusion belongs in the story, never only in the record.

## Sections of an article

For a manuscript, follow `.agents/skills/science-story/references/article-course.md`: the maintainer's
writing course and a few writing-centre handouts, as checks for the title,
Abstract, Methods, figures and tables, Results, Introduction, Discussion,
how they fit together, citing and language. Read the part for a section before drafting or revising it,
also for a small edit. The independent reader in `science-review` gets the
same rules, so writer and reader judge by one standard.

## Fit the reader

| Reader | Lead with |
|---|---|
| Nature manager | What to do differently, where, and when not to rely on it |
| Ecologist | Which data and method suit their question, and why |
| Climate or data scientist | Method, validation and uncertainty |

The evidence and its certainty stay the same for everyone. Only the order, detail and words change.

## Write simply

- One idea per paragraph, its main point first. Short sentences and familiar words.
- Explain a term before using it. Use one name for one thing, even when that repeats a word.
- Give a number something to compare with, such as "3 days, about half the usual difference between years". For a slope or ratio, give the simple reference cases (for example "no response" and "full response") or one worked example.
- Introduce every analysis, test or check in one or two plain sentences, saying what it does and why, before its numbers. Readers do not know in advance what was done.
- Follow one real example, such as a station or an animal, from data to meaning. Say whether it is typical.

## Reports and manuscripts

They are two different things, built differently.

- **A report** is an intermediate product for the maintainer to understand the results of a session or iteration, and to discuss them. It is not a draft of the manuscript. It is an A4 portrait PDF that reads as a document: flowing text, real tables, captions under figures. It is not a set of slides. A technical guide is built the same way.
- **A manuscript** comes later and is the final product, for a journal: the article and its supplement, written with `.agents/skills/science-story/references/article-course.md`. It follows the journal's format and author guidelines, usually a .docx for submission, with a PDF of each version for reading. Its figures and tables are numbered and placed as the journal asks, often after the text.
- Make slides only when the maintainer asks for a presentation.

Writing a report. The maintainer's feedback on how to write reports collects here.

- **One opening section explains how to read it.** Before the results, one section says what the report covers and how to read it: the data and regions with their reasons, the products with how ecologists use each kind (a 30-year climatology, a monthly or daily series) and why it is in the study, and each statistical measure in one sentence for a reader with little statistical background, with its formula where that helps and why it was chosen over the usual alternative. Later sections use the names and refer back.
- **Open each section with what the findings mean.** After a section title, before the first table, a paragraph that interprets: the finding in one sentence, what it means for someone using the data, which explanation the report tests (and where) and which is only a possibility, labelled so. More words, not more numbers: the numbers stay in the tables. One such paragraph per section and per analysis.
- **Let the discussion speculate.** A report's discussion may hold reasoned, untested paragraphs (what an error would do to a projection, a threshold or a model) when they help the maintainer think. Label them as reasoning, keep facts in them sourced, and never let them carry a verdict. Strictness belongs to results, not to every paragraph.
- **Name what was measured.** Say "precipitation" for what gauges and products record, rain and snow together, and "rain" only where liquid water is meant. When a study needs rain alone, say where the snow split comes from.

## How a document is built

The same in every science repo. The `project` skill names only the paths and the build commands.

Both kinds:

- **One source.** The text is Markdown in the repo. A script in the repo builds the output from it; the output is never edited by hand.
- **Figures from scripts.** A script draws every figure from the result tables and saves the numbers it plotted beside it as CSV. Change the script, not the picture.
- **Names.** Every built file is named `<project>_<kind>_<scope>_v<N>_<YYYY-MM-DD>.<ext>`, in lower case: underscores between the parts, hyphens inside a part.
  - `project`: the short name in the `project` skill, such as `highres`.
  - `kind`: `report`, `guide`, `plan` or `manuscript`.
  - `scope`: what it covers: `session17` or `iteration2` for a report, `main` or `si` for a manuscript.
  - `v<N>`: the version the maintainer reads, counted per kind and scope; `<YYYY-MM-DD>` is the day it was built.
  - A variant of the same version ends in a suffix: `_tracked` (changes shown), `_accepted` (changes accepted).
  - Example: `highres_report_iteration2_v1_2026-12-30.pdf`, `geesewind_manuscript_si_v6_2026-12-27.docx`.
  - A draft received from co-authors keeps its own name; our PDF of it takes their label in place of the version (`geesewind_manuscript_main_S1-1-NS_2026-12-19.pdf`).
  - The source Markdown has a stable name without version or date. A new version changes the name in the build script, and the links to it.
- **Versions.** Every version the maintainer reads is built anew and kept under its own name, with its own file in the feedback log (`science-review`). Built files stay out of Git when they are large and can be rebuilt.

A report:

- **Figures in the text.** Each results section carries its own figure next to the text it supports, as an image in the Markdown followed by an italic caption paragraph. A report with only tables, or with its figures gathered at the end, is not finished.
- **Printing.** It is printed to A4 by headless Chrome or Chromium from the HTML of its Markdown, so the online text and the PDF show the same pages.

A manuscript:

- **Building.** The .docx is built from the Markdown with a library, so that journal styles, line numbers and tracked changes stay possible. Its PDF is printed from the .docx.
- **Figures** follow the journal's rules (numbering, place, size, format) and the figure rules below.

## Figures and maps

For a manuscript, the figure and table rules of `.agents/skills/science-story/references/article-course.md` apply as well.

- One message per figure, stated in its title. A reader should understand it without the text.
- Label directly, with units. Show the uncertainty and sample size.
- Use colours that colour-blind readers can tell apart.
- Give panels that are compared the same scale. Say so when an axis does not start at zero and that could mislead.
- On a map, mark where data are missing, untested or unreliable. Fine detail must not suggest more accuracy than there is.
- Look at the finished figure at its real size before using it.
