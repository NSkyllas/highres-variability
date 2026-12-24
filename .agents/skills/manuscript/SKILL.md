---
name: manuscript
description: How to write, revise and review manuscript text in this repo (main text, SI, reports for the maintainer) — the readability gate against unnecessary additions, plain explanation of every analysis, numbers behind every claim, checked citations and justified thresholds. Read it before writing or changing any manuscript text, before incorporating the maintainer's feedback, and before handing a version to the maintainer (fresh-eyes review).
---

# Manuscript

Rules learned from the maintainer's reading of the first drafts. A human
reviewer caught at once what the drafts got wrong: dense paragraphs,
thresholds without a reason, claims without numbers, explanations nobody
had tested, and a habit of answering every comment with more text.
Where the `project` skill says more, it wins.

## The readability gate

Apply it before adding anything: a sentence, a number, an analysis, an SI
table or a figure panel.

1. **Does it change a conclusion or fix an error?** If not, leave it out.
   Interesting is not enough; every addition costs the reader attention.
2. **Default to the minimal fix.** For a comment on a passage, try in this
   order: delete it, reword it, add the one missing number. Propose a new
   analysis only when a claim would otherwise be wrong or unsupported.
3. **Checks are not text.** A quick analysis that answers the maintainer's
   question is fine; it goes into the paper only if it passes 1.
4. **Prefer deleting a weak claim to propping it up.** An untested
   explanation that the data contradict is removed, not replaced by
   another speculation.
5. **Count the cost.** When the actions from a feedback round pile up,
   triage them before running any: keep those that fix an error or support
   a claim, cut the rest.

## Writing

- **Explain every analysis before its numbers.** Readers do not know what
  was done. One or two plain sentences: what the test does and why (for a
  robustness check, the question it answers, e.g. "what if the flight
  height was badly wrong?").
- **Give reference points.** A slope or ratio means little alone: say what
  it would be under the simple cases (e.g. no compensation vs. full
  compensation), or give one worked example ("in a 5 m/s headwind, …").
- **One statistic per sentence.** Do not mix means and medians, model
  estimates and raw values, in one comparison. Secondary numbers go to the
  SI.
- **Every claim gets its numbers**, and the numbers must show where an
  overall claim is carried by one group.
- **Plain words over jargon.** Define a term before using it; one name per
  concept throughout.
- **One idea per paragraph.** A paragraph listing exceptions starts with
  what held, then gives each exception with what it means in practice.
- **Say exactly what the data show.** Geography, sample sizes and site
  descriptions come from the data, not from memory or an earlier draft
  ("winter at similar latitudes", not "share wintering regions").

## Evidence

- **Every threshold is justified**: anchored on a source, on our data, or
  stated as judgement, with the range tested.
- **Read the citation** before relying on it: check that the source says
  what the sentence claims, with its definitions (what "snowmelt" means
  there), and that it does not support the opposite.
- **Check the logic of an explanation against all the numbers**, not only
  the ones it was written for (a "strongest constraint" group must not be
  the most selective one).
- **Research questions are written from the motivation, not from the
  results.** Do not retrofit a question to a finding.
- **Report all comparisons you ran**, with group sizes; "could not detect"
  rather than "no difference" for small samples.
- **Wording follows the uncertainty, not the wish to sound strong or
  modest.** Keep a claim the data support; qualify one that a known
  artefact (e.g. measurement error) could produce.

## Fresh-eyes review

Before a version goes to the maintainer, review it as a reader who has
only the PDF:

1. Run the readability gate over every change since the last version.
2. Read each paragraph against "Writing" and "Evidence" above, and list
   the failures with line numbers.
3. Check each Methods rule against the code that implements it.
4. Fix what is mechanical; list the rest for the maintainer. Scientific
   judgement and authorship stay with the maintainer.
