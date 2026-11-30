# Manuscript v9: fourth-review fixes (edit-only)

The fourth review scored v8 6/10 (weak accept, course grade A-). No experiment ran, and every
number comes from archived data.

## Changes
- **W1 (RQ4 confound):** raw slow-fault detection (3/3, 26/34, 23/32) is confounded with
  flakiness, because a too-short wait also "detects" 10 kHz. RQ4 now says so and compares
  only robust suites: 23/31 base vs. 23/32 clock-spec. The developer set has no robust tests.
  - All 17 robust misses are either over-padded (12; 7 base, 5 spec) or uncoded (5).
  - The abstract, Findings, RQ4 answer and conclusion were rewritten to match.
- **W3 (RQ3 wording):** now reads "no detectable difference" in the abstract, Findings, RQ3,
  Answers and conclusion.
- **W4 (timeout kills):** an assertion-only pooled mutation score is now in the text and in
  Table 2: 37.6 / 37.9 / 37.1%.
- **W5 (related work):** added Schäfer, Nadi, Eghbali and Tip, TSE 50(1):85-105, 2024,
  doi:10.1109/TSE.2023.3334955, checked against Crossref.
- **Wording:**
  - "only because they wait 40-60 s" now reads "budget exceeds the 32-s arrival".
  - The title and short title say "LLM-Generated".
  - Table 2's column is labelled "Developer (3 selected)".
  - The abstract adds "the sets are compared, not ranked".
- **Table 2 (`tables/quality_by_set_v9.tex`):**
  - It is placed `[b]` and now lands in the RQ4 column.
  - New robust-only rows, with per-model rows split out (Luna 4/4->0/3, Sol 11/13->9/15,
    Astra 8/14->14/14).
  - The over-padding denominator is footnoted, and the assertion-only mutation row is added.
- **Figure 1:** circles mark base-prompt suites and triangles mark clock-spec suites, with
  explicit per-budget counts and a one-line legend.
- **Section 6:** Table 5 (the sweep table) moved to the artifact. Its file hash is still
  verified, and the sweep text and Figure 3 remain.

## Not done
- These need new runs or a decision:
  - mutation-scoring the full upstream set and the repair variants;
  - hardware checks;
  - a public release of the mutation and sweep data.
- Section 6 was trimmed by one table, not to the reviewer's suggested one page.

## Checks
- Six pages. No overfull boxes and no undefined references.
- `verify_manuscript_v9.py` passes 65 checks, all table hashes and 22 citations.
