# Manuscript v8: professor's design, option B

This version follows the professor's verbal guidance. No experiment ran, and every number comes
from archived data.

## Structure
- RQ1 covers developer tests and reports flakiness only.
- RQ2 covers the 45 base-prompt attempts (34 usable) and reports flakiness only.
- RQ3 covers the 45 clock-spec attempts (32 usable) and reports flakiness only.
- RQ4 compares quality across the three sets with the same metrics. Table 2 is
  `tables/quality_by_set_v8.tex`, built by `quality_by_set_table.py`, with source hashes in
  `quality_by_set_table.json`.
- Repairs are now Section 6, after the RQs. It covers the cohort, the counter case, the
  sweep and the band analysis.
- Terms are now consistent: "base prompt" and "clock-spec prompt" throughout.

## Citations
- Two citations were added and checked against Crossref:
  - Andrews, Briand and Labiche, ICSE 2005, doi:10.1145/1062455.1062530. Crossref and OpenAlex
    give only the first page (402), so it prints as "402ff". DBLP served a bot check and was
    not used.
  - Just et al., FSE 2014, doi:10.1145/2635868.2635929, pp. 654-665.
- Mutation testing is now justified in Section 3 with Jia & Harman plus the two new papers.
  The clock and alarm faults are grounded in timeliness mutation (Nilsson et al. 2004).
- New pooled offset numbers come from `phase3_package_v2/original_alarm_offset_cells.csv`:
  - generated suites: -1 s 38/38, +1 s 34/38;
  - developer suites: 0/1 and 1/2.

## Moved or cut
- The v7 per-model table is replaced by the per-model slow-detection row in Table 2 and by text.
- The "where analysis says detection must fail" paragraph and the missing-outcome bounds
  sentence are cut.

## Checks
- Six pages. No overfull boxes and no undefined references.
- `verify_manuscript_v8.py` (the v7 verifier with new checks for the three-set table and 21
  citations) passes 63 checks, all table hashes and 21 citations.
