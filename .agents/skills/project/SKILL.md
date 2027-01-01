---
name: project
description: What this project is and how it's built — its commands (install, checks, run, updates, audit), its security questions, how it's released, and its gotchas. Read it with the guidelines skill before any work in this repo; the other skills point here for the project's own details.
---

# highres-variability

The research plan is in `docs/roadmap.md`. See `docs/results.md` for the Dutch baseline and `docs/era5.md` for the forcing comparison.

## How work goes here

Use the solo workflow in this section where it differs from the guidelines.

- Track follow-ups in `docs/roadmap.md` and record decisions affecting results
  in `docs/decisions.md`. Create these files when needed. Skip issues and PRs.
- Small requested changes go directly to `main`. For larger analysis changes,
  use `git worktree add .worktrees/<branch> -b <branch> main` and merge
  after the maintainer has reviewed the results.
- Run the checks before committing. Ask before rewriting history, overwriting
  work, committing data, or changing agreed results.
- The remote is `git@github.com:NSkyllas/highres-variability.git`.

## Research sessions

Start with the `science-session` skill. It says when to load the other `science-*` skills. The field skill here is `science-climate-ecology`. This project adds:

- **Science skills come from the maintainer's fork** (`NSkyllas/agent-baseline`) since 29 December 2026, synced by a daily PR to `main`; merge `main` into `pilot` to get them. Do not edit them here. Note what helps, gets in the way or is missing in `docs/feedback/skills.md`, one line each; a change goes to the fork.
- **Core set.** Start from `docs/core-set.md`. Other measures are extensions of it.
- **Plan.** The official 18-session plan is `docs/roadmap.md`. Read it before a session, and follow its "Required review after every session" afterwards. Log the review in `docs/log.md` and decisions in `docs/decisions.md`. Tell the user how the session fits the plan and what the next numbered objective is.
- **Scope.** Analysis, calculation and validation of existing climate products. Do not develop or improve downscaling methods.
- **Protocols** are `docs/session-<n>-protocol.md`.
- **Methods of the products.** Read `docs/chelsa-method.md` before planning. State what the method predicts before scoring, and add a short “Why?” section with evidence labels to the session guide. Cite the original papers and code.
- **Preferences.** Read `docs/research-practice.md` for choices specific to this project. Start from the author's thesis methods. Keep physical units, timing and variation between years explicit.
- **2016.** From Session 16 on, leave it out in every region and product, because of a fault in CHELSA. The original results of Sessions 7–15 stand, but use `docs/without-2016.md` for Swiss temperature.
- **Reports.** `science-review` applies from Session 17 onward, including the independent reader before handover.
- **Documents** are built as `science-story` says ("How a document is built"). Here: the source is `docs/<name>.md`, the PDF goes to `reports/`, named as `science-story` says with the project name `highres` (for example `highres_report_iteration2_v1_2026-12-30.pdf`), printed through `src/highres_variability/a4.py` (`from_markdown`, `write`) by a module per document, for example `python -m src.highres_variability.iteration2_report`; the result figures come from `iteration2_results.py`.
- **Printing on the VPS** needs Chrome: put a `chromium` link to the headless shell (`~/.t3/tools/chrome-headless-shell/linux64/*/chrome-headless-shell`) first on `PATH`.

## Data

- **The Storage Box is the central storage** (maintainer, 1 January 2027): every data file and output of this project lives there; laptops and the VPS hold no copy anyone relies on. Iteration 1's cache from the ThinkPad is archived at `hetzner:projects/highres-climate/archive/thinkpad-cache-2027-01-01` (read-only; copy what an analysis needs into `data/` and log it).
- **Master copy** on the Hetzner Storage Box: `hetzner:projects/highres-climate/data` (mounted at `/mnt/research/projects/highres-climate/data`; `~/data/highres` links there). Reading through the mount is too slow for analysis: loading two regions' daily data did not finish in 5 minutes (1 January 2027).
- **Local copy only for an analysis** (maintainer, 1 January 2027). No standing copy. When a session runs an analysis, copy the folders it needs to `~/work/highres-data` with `rclone copy hetzner:projects/highres-climate/data/<folder> ~/work/highres-data/<folder>`, run with `HIGHRES_DATA=~/work/highres-data` (read by `download.py`'s `ROOT`), write new results back with `rclone copy --update ~/work/highres-data/<folder> hetzner:projects/highres-climate/data/<folder>`, check them there, then delete the local copy. Never `rclone sync`, which deletes. Documents, logs and reading need no local copy.
- New raw datasets go under `hetzner:datasets/`, with a row in `/mnt/research/catalogue/README.md` and a `README.md` in the folder; station extracts and outputs go in the project folder. Datasets under `datasets/` are read-only.

## Setup

The checks use Git, a POSIX shell, jq and Mike Farah’s yq. Notebook validation uses Python 3.

## Checks

Run from the repository root.

- `sh .agents/skills/project/check.sh` checks the 50 MiB file limit, notebook
  JSON and format version, and excludes raw .nc, .grib and .grb files.
- `sh .agents/skills/guidelines/check-settings.sh` validates the settings.
- `sh .agents/skills/housekeeping/check-skill-refs.sh --references` checks links
  between skill documents.
- Before handing over a report or guide:
  `python -m src.highres_variability.check_references docs/*.md` (network
  needed) checks that every DOI link resolves and matches the author and
  year cited next to it. A formatted reference list (one reference per
  line, `doi:` at the end) gets the full check of authors, volume, pages
  and title.

## Run

Run the Python 3.12 modules from the repository root as documented in the README. Use `python -m pytest -q` for the offline tests.

## Upkeep

Python dependency versions are pinned in `requirements.txt`.

## Security

Keep credentials, raw data and unpublished exports out of Git.

## Architecture

Shared skills live under `.agents/skills/`. Edit project-specific instructions
in the project skill. Document the analysis structure as it develops.

## Gotchas

The Claude skills directory is a symlink. Edit the original files.

This server has 8 GB of RAM (about 7 GB usable). Run every script that opens the large archives, quick checks included, under
`systemd-run --user --scope -p MemoryMax=1500M -p MemorySwapMax=0`. Without it, systemd-oomd can kill the whole agent session.
