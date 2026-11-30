# Manuscript v11 validation (2026-11-30)

This local revision edits `paper/draft/main_v6.tex` and rebuilds `paper/draft/main_v6.pdf`. No Renode or TACC experiment was run, and raw records were not modified.

## Changes

- Corrected the counter sweep's analytic frequency expressions to `96/D`, `64/D`, and `[64/D, 96/D]` kHz for `D` in seconds. The prior expressions used Hz numerators with kHz labels.
- Distinguished observed legal-clock failures from incomplete legal outcomes. The base and clock-spec groups have 3 and 5 unconfirmed suites, respectively; the manuscript gives missing-aware potential maxima and uses complete-case denominators for the slow-fault statement.
- Replaced same-setting flakiness claims with cross-configuration clock sensitivity, while reporting the six fixed-cell repeatability result.
- Added Berndt et al. (ICSE-SEIP 2026) to related work, distinguishing their nondeterministic database-test flakiness study from this embedded clock-variation study.
- Regenerated the RQ4 quality table from the existing `per_suite.csv` evidence.

## Checks

- `verify_manuscript_v11.py`: PASS; 66 numeric claims checked; 8 original table hashes, 3 readable table hashes, and the counter table hash match; 23 citation keys resolve; no raw-record mutation; no new Renode runs.
- `latexmk -pdf -interaction=nonstopmode -halt-on-error main_v6.tex` in the local TeX Live 2022 container: PASS.
- `pdfinfo`: 6 letter-sized pages. The LaTeX log has no overfull boxes, undefined citations or references, or LaTeX errors.
- Rendered and visually inspected all six PDF pages. After the final title edit, pages 2–6 were pixel-identical to the inspected render; the revised first page was inspected again. No clipping, overlap, or unreadable table was found.
- `git diff --check`: PASS.

## Final SHA-256

- `paper/draft/main_v6.tex`: `f4cdf0c3321cc3e5bc5282f3375fef5d863ecb06e21e8c6a05034d93328a8936`
- `paper/draft/main_v6.pdf`: `4c3f879db25ae9c54e22a15efedfd2f62e5e4a613f08895621137b026daa6350`
- `paper/draft/tables/quality_by_set_v11.tex`: `8ca288258e11381c257c5667ab25b6cfc233f93cc03eb3a0534e61d6c806fea7`

The prior slow-clock control discrepancy and the other limits stated in the paper remain unresolved. This revision changes the interpretation and reporting of existing data; it does not add an experiment.
