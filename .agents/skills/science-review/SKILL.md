---
name: science-review
description: Rules and review for any report, guide or manuscript text the maintainer will read. Use when writing or changing such a text, and always before handing over a version. Covers the readability gate against unnecessary additions, evidence checks, the parameter register, the comparison of methods with code, the independent reader and the feedback log.
---

# Science review

A first reading by the maintainer often finds dense paragraphs, thresholds without a reason, a method description that does not match the code, or questions written after the results. These steps catch such problems first. The `project` skill says where its files live when they differ from the names below.

## Every choice has a reason

Every methodological decision a text reports carries its justification where it is reported: the data, regions, period, products, stations, measures, thresholds, tests and exclusions. One sentence or a link to the decision is enough. Give the real reason: a source, our data, a constraint such as access or disk, or a judgement called so. When the reason was never recorded, say that and ask the maintainer rather than inventing one.

## Parameter register

- Every threshold or choice that can change a result has a row in `docs/parameters.md`: name, value, what it does, where it is set in the code, its anchor, the range tested and what changed.
- The anchor is one of **source** (with citation), **our data** (with the table), or **judgement**. Do not present a judgement as anything else.
- Mark a value chosen only to get work moving as **provisional** until it is anchored.
- A test fails when a registered value differs from the code or a row has no anchor.

## Readability gate

Every addition costs the reader attention. Before adding a sentence, number, analysis, table or figure panel:

1. **Does it change a conclusion or fix an error?** If not, leave it out. Interesting is not enough.
2. **Default to the minimal fix.** Answer a comment in this order: delete, reword, add the one missing number. Propose a new analysis only when a claim would otherwise be wrong or unsupported.
3. **A check is not text.** A quick analysis that answers the maintainer's question goes into the text only if it passes 1.
4. **Delete a weak claim rather than prop it up.** An untested explanation that the data contradict is removed, not replaced by another guess.
5. **Triage before running.** When a feedback round leaves many actions, keep those that fix an error or support a claim, and cut the rest before running any.

## Evidence checks

- **Read the citation.** Check that the source says what the sentence claims, with its own definitions, and that it does not support the opposite. Cite the study that made the finding, not a review or paper that only cites it.
- **Test an explanation against all the numbers,** not only those it was written for.
- **Wording follows the uncertainty,** in both directions. Keep a claim the data support; qualify one that a known artefact, such as measurement error, could produce.
- **Report every comparison that was run,** with group sizes. For a small sample, write "could not detect" rather than "no difference".
- **Describe sites, samples and geography from the data,** not from memory or an earlier draft.
- **Keep a robustness ledger before writing.** List each claim and mark it **holds**, **fragile** or **moved** across every sensitivity variant and check, with the numbers. The wording follows the ledger: a fragile claim is dropped or given as a range. Every claim in the text points to a ledger row or a citation, including claims inherited from an earlier draft.
- **Never make up** a citation, DOI, or ethics, funding or consent statement. When one is missing, leave a visible placeholder and tell the maintainer.
- **Check the references** before each handover: `python3 -I .agents/skills/science-review/scripts/check_references.py <files>` compares every DOI with Crossref (authors, year, volume, pages, title), or checks DOI links and the author and year beside them in a `.md` file. It needs the network. Fix each problem or name it in the handover.
- **Label each analysis as planned or post hoc,** in the Methods or Results and again where the Discussion uses it.
- **Before submission, check the declarations:** data availability, ethics, funding, conflicts of interest and use of AI, against the journal's instructions.

## Methods against code

- Each rule in a methods text names the function that implements it.
- Read that function and compare it with the sentence: inclusive or strict limits, units, order of steps, fallbacks, missing data.
- Record each comparison and its outcome. When the two differ, find out which is wrong before changing either. Changing an agreed result needs the maintainer.

## Section structure

For a manuscript, check each section against its part of
`.agents/skills/science-story/references/article-course.md` before the
independent reader. Fix what fails, or note why it is kept.

## Independent reader

Before a version goes to the maintainer, start one subagent that gets **only the rendered PDF, the checklist below and the writing rules** (`.agents/skills/science-story/references/article-course.md`, copied beside the PDF). Give it no other repository access, summary or intended message. This step is standing permission to use that one subagent.

Checklist, answered with page numbers, each point marked content, error or style:

1. Does each paragraph hold one idea?
2. Is every term and abbreviation explained before it is used?
3. Does every methodological choice (data, regions, period, products, measures, thresholds, tests) have a stated reason, or is it called a judgement?
4. Is each question traceable to text written before the results? Are checks added afterwards labelled so?
5. Can each figure be understood from its title, labels and caption?
6. Does each conclusion follow from the numbers shown? Is anything stated more strongly than they allow?
7. Do numbers, names and definitions agree throughout?
8. What would a careful reader still ask?
9. Which sentences, numbers, tables or panels could go without changing any conclusion?
10. Is each analysis introduced in plain words before its numbers?
11. Does the first paragraph of each Results subsection give its main finding, and does each Results sentence state a finding rather than only describe what was compared?
12. Does each section follow its part of the writing rules? Name the rule for each breach, and write the points as its "Comments and replies" part says.

**The maintainer trusts this reader as the first layer of feedback and always receives the version with its points applied.** Do not ask them about each point, also when it changes wording agreed earlier. Check each point against the results first. If one is wrong, or needs a new analysis or a changed result, leave it out and tell the maintainer why. Repeat with a new reader after a major rewrite. Save the findings and outcomes beside the feedback log.

## Feedback log

The maintainer's reading is logged in `docs/feedback/`, one file per version read. Keep a filtered summary and not a transcript: date, page, the point, the short answer, and any action with its status (open, agreed, done or dropped).

Plan several rounds of slow reading and feedback. A text is final only when the maintainer says so.

While the maintainer is reading a version, answer questions and log actions. Do not change that text or its analyses until they say so.

## Feedback round

A report and a manuscript (`science-story`, "Reports and manuscripts") get different rounds. Sort every point by what it is about, not by where it came from: the document sets only the default.

**Push back when you honestly disagree.** During a feedback round the maintainer wants an honest opinion, not agreement. When a point or proposal seems wrong, weak or out of scope, say so, with the reason and the evidence, and offer the better option. Then follow the maintainer's decision and log it.

### Report round

Feedback on a report goes to the methods and the results behind it, not to the writing style. From reading to the next version, in this order:

1. **Log** the reading (above), and change nothing until the maintainer closes the round.
2. **Sort** each point: a method change (data, definition, threshold, comparison, test), an interpretation, or clarity. Clarity alone does not justify a rewrite; the independent reader covers it.
3. **Plan:** one recommendation per action, triaged by the readability gate. Act only after explicit approval.
4. **Change the pipeline in dependency order** (upstream definitions first). Each method change gets a decision entry and a line in the protocol's changes after scoring, saying whether it fixes an error or is a new choice made after seeing results. When the data show that an agreed method does not work, stop and bring the choice back.
5. **Recalculate** what the changes touch, and checkpoint before any text: what changed, the robustness ledger, any departure from the agreed plan, and the decisions only the maintainer can make.
6. **Write the next version** with a short section on what changed since the last one and why. Polish only as far as the methods can be judged.
7. **Independent reader**, points applied, then the next round.

### Manuscript round

Feedback on a manuscript changes the manuscript itself, unless the maintainer asks for more. From reading to the next version:

1. **Log** the reading, and change nothing until the maintainer closes the round.
2. **Plan:** one recommendation per action, triaged by the readability gate. Act only after explicit approval.
3. **Apply** the agreed points to the text, following `science-story` and its article course.
4. **A point about the methods** goes back to the analysis only with the maintainer's agreement, and then follows the report round's steps 4–5 before the text changes.
5. **Independent reader**, points applied, then the next round.

## What stays human

Scientific judgement, knowledge of the field and authorship belong to the maintainer and co-authors. Passing this review does not replace their reading.
