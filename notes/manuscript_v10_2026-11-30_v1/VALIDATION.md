# Manuscript v10: sweep table restored to Section 6

- Table 5 (the counter sweep, `tables/counter_sweep_v1.tex`, unchanged and hash-checked) is
  back in Section 6 and cited from the sweep paragraph.
- To stay within six pages:
  - The introduction's Findings paragraph is condensed. It repeated the abstract and the
    Discussion answers.
  - Figure 3 is shorter (4.1 cm to 3.5 cm).
- No result was removed.
- Also tried: the missing-outcome bounds sentence and the "where detection must fail"
  paragraph. Either one pushes the paper to seven pages, so both stay out.
- Checks:
  - Six pages. No overfull boxes and no undefined references.
  - `verify_manuscript_v10.py` (v9 with the sweep-table input restored) passes 65 checks,
    all table hashes and 22 citations.
