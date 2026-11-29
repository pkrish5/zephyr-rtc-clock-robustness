# Six-page v6 draft validation, v4 (independent-review revision)

This revision follows an independent reviewer's report (overall 5/10, course
grade A-) and the earlier self-review. No experiment ran, no numbers changed
and no table file changed. v1 to v3 stay as they were.

## Changes

**Framing**
- The introduction now opens with configuration-dependent (fleet-level)
  flakiness and asynchronous-wait fixes.
- The arrival-band analysis is now contribution 1.

**Abstract**
- It is rewritten to lead with the measured thresholds: 13 s accepts slow
  rates from 8 kHz up, and 7.648 s rejects rates up to 12 kHz.
- The mutation-score sentence is removed from the abstract. It stays in
  Section 4.5.

**Analysis (Section 2.1)**
- It now defines the always-accept, phase-dependent and always-reject bands.
- It states the band-edge rule.
- It explains that kernel uptime is the measuring clock.

**Variants and setup**
- The counter's V1 is explained as one inherited, generous choice, and the
  sweep is named as the check on it.
- The pending-flag latching and the 23.824-s service stage are explained.
- A terms paragraph defines subject, setting, slot, arm and cell.
- Phase is stated as one boot-determined phase per cell, citing the
  repeatability result.

**Results**
- The ten subsections are now five: counter case, sweep, band analysis across
  the cohort, polling and checks, and context.
- A new Figure 2 plots the sweep against the exact predicted step-function
  band. It was checked against the source-derived band counts:
  0/0, 1–5, 3–7, 4–8, 6–9 and 8–11.
- The six-subject table is replaced by its per-subject counts in the text.
- The structural explanation (compensating tick) is stated as a hypothesis.
- Two counts are now derived in the text:
  - 458 = 173 + 62 + 73 + 74 + 76 assertion failures across V0–V3.
  - 112–121, because V0 has nine missing outcomes.

**Discussion**
- It now begins with the RQ answers.
- The guidance on fast-clock checks is labelled a hypothesis.
- Disclaimers are consolidated into one threats paragraph: model fidelity,
  phase, selection, clock range, practice and coding.

**Captions**
- Table 2 says its brackets include the legal controls.
- Table 3 points to the text for fast-clock and nonarrival results.
- Table 4 says F767 is not independent.

**Related work**
- Adds Lam et al. (ICSE 2020) and Nilsson, Offutt and Andler (COMPSAC 2004),
  both checked against Crossref.
- Contrasts each prior approach with this work.

**References**
- Link text now prints the DOI or host.
- The Bridle author is given as "GitHub user rexut".

## Verification

- **Source:** `paper/draft/main_v6.tex`, SHA-256
  `c41b4c834b37d9817911e8e54c186fc44ebd65847a39e232d876990ac2985023`.
- **Build:** five pages including references, so within the six-page limit,
  using the same TeX image with no network. No overfull boxes and no undefined
  references. Every page was rendered into `rendered/` and inspected.
- **Audit:** `verify_manuscript_v6.py` passes all 57 numeric checks, 11 table
  hashes and 19 citation keys. It differs from v1 in exactly four lines:
  1. The six-subject failure-count check now looks for its text phrase,
     "26, 26, 17, 11, 13 and 13 of 100 seeded settings", instead of the
     removed table reference. The expected values [26, 26, 17, 11, 13, 13]
     are unchanged.
  2. The required `\input` list no longer includes `subjects_review_v5.tex`.
     That file's hash is still checked.
  3. The citation count is 19 instead of 17 (two assertions).
- **PDF:** `paper/draft/main_v6.pdf`, SHA-256 `4d761c470bb162592edeaf54fd8a1b1f94808fa1463a90e9f733abf82da4492a`.
