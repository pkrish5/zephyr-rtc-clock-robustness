# Six-page v6 draft validation, v3 (review fixes)

These are review fixes applied to `paper/draft/main_v6.tex`. No numbers or
table files changed, and no experiment ran. The v1 and v2 validations stay as
they were.

Changes:
1. **Abstract:** adds one sentence on the nominal-rate mutation score and line
   coverage results from Section 4.8.
2. **HSI:** explains the HSI context study where it is mentioned in Section 5.
3. **Over-padding:** defines it in Section 4.5 as a wait budget above twice the
   ideal 17-kHz arrival, and Section 5 now refers to that "2x over-padding
   cutoff".
4. **Table 4 caption:** defines Slow (10-kHz oscillator) and Early/Late (-1/+1-s
   alarm-compare offsets).
5. **Figure 1:**
   - Tick labels sit in one row with the variant names directly below them.
   - The time axis is labelled, and the arrival bars are labelled and centered.
   - A dashed leader marks where 7.648 s crosses the 10-kHz bar.
   - The code diff names its file and line. Every position was checked against
     the 16 pt per second scale.
6. **Table 2 caption:** uses the column's own name, "Last rej./first acc.".
7. **Section 3:** says where the 30 generated suites come from and points to
   Section 4.8, which now has a label.
8. **Structure:** "Answers to the research questions" is now its own
   subsection (4.10) instead of a paragraph inside 4.9.
9. **References:**
   - TRaf is updated to its TOSEM 34(2) 2025 publication and the Parry survey to
     31(1), both checked against Crossref.
   - FlakeSync gains pages 1--12.
   - The Bridle issue dates are checked against GitHub.
   - Trailing periods after links are made consistent.
   - The AI-use statement now says "reviewed".

To stay at six pages, the text was trimmed with no checked token removed:
- the worst-case missingness paragraph, the 6-s wait sentence and the
  conclusion are condensed;
- a Section 4.4 sentence that repeated the Figure 1 caption is removed;
- the CI-incidence sentence is shortened.

Verification:
- **Source:** `paper/draft/main_v6.tex`, SHA-256
  `dfed92e33cc57ced17b4932d9ab1d45651e4a93e8ee5debaf4235e54cc876bf4`.
- **PDF:** `paper/draft/main_v6.pdf`, SHA-256
  `bef587df251f2a833ab08c9389313f9651427b239a12cb248b8210b7e4ea4bf8`.
- **Build:** six pages including references, built with the same TeX image and
  no network. The log has no overfull boxes and no undefined references. All
  six pages were rendered into `rendered/` and inspected.
- **Audit:** `verify_manuscript_v6.py`, copied unchanged from v1, passes all 57
  numeric checks, all 11 table hashes and all 17 citation keys.
