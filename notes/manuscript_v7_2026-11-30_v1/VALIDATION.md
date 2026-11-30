# Manuscript v7 restructure: the professor's four research questions

No experiment ran. Every new number comes from archived data.

## What changed
- The paper is reorganized around the four RQs from the professor's design:
  RQ1 developer tests, RQ2 AI-generated tests, RQ3 the clock-spec prompt, RQ4 repairs.
- New Section 2 gives background for software engineers: oscillator, RTC, prescaler,
  alarm, interrupt, and the 13-s callback running example (320000/f; fails below 24.615 kHz).
- The introduction says early that every run is a Renode simulation with no hardware,
  and that the developer tests were chosen purposively and the generated specs were stronger.
- New Table 2 (`paper/draft/tables/generated_quality_v7.tex`) shows, by model and prompt,
  the clock-sensitive count, slow-fault detection, over-padding and median mutation score,
  plus a developer row. It is built by `generated_quality_table.py` from:
  - `phase3_package_v2/per_suite.csv`
  - `analysis/rtc_padding_audit.csv`
  - `mutation_quality_return_2026-11-28_v1/summary.json`
  Source hashes are recorded in `generated_quality_table.json`.
- New derived numbers:
  - Of 17 generated slow-fault misses, 12 are over-padded counting suites that pass every legal rate.
  - Prompt slow-fault detection is 26/34 vs. 23/32 (Fisher p = 0.78).
  - Over-padding is 7/17 vs. 5/13.
  - Results differ by model: Astra improves; Luna (60-s waits) and Sol do not.
- RQ4 now leads with the 11-gain cohort result. The counter case and the sweep follow as illustration.
- RQ answers open the Discussion, and the four waiting-sensitive cases are named.
- Correction: six of ten runnable upstream names fail somewhere; four of those are waiting defects.
- Nothing was cut. The existing findings were moved, not removed.

## Checks
- Six pages, with page 6 nearly full. No overfull boxes and no undefined references.
- `verify_manuscript_v7.py` (the v6 verifier plus checks on the new table) passes 61 numeric
  checks, all table hashes and 19 citations.
