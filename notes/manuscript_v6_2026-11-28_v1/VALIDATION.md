# Local six-page v6 draft validation

This draft adds a compact nominal-rate driver mutation and line-coverage
comparison to the generated-test context. It is based only on the verified
returns from TACC Jobs 3605243 and 3605506; no new experiment ran. The v5
`paper/draft/main.tex` and `paper/draft/main.pdf` remain unchanged.

- Source: `paper/draft/main_v6.tex`, SHA-256
  `1af4c69ba85b1956e84881e36077d1a59435c51d3c617e302db8295626fa1530`.
- PDF: `paper/draft/main_v6.pdf`, SHA-256
  `8e7ddba7f1e64c80fbce367fcfccd0952d60799af1a0a220af3950b9bb2b5ddd`.
- Compilation: cached `texlive/texlive:TL2022-historic` image, `latexmk -pdf`.
  Six letter-size pages, including references. All six page renders were
  inspected; no clipping, overlap, illegible text or truncated references.
  The final log has no overfull boxes, unresolved citations or LaTeX errors.
- Numerical and table audit: `verify_manuscript_v6.py` passed 57 source-linked
  numeric checks, all eight original table hashes, three readable table views,
  and 17 citation keys. It did not run Renode or change raw records.
- New quality paragraph reports medians per suite, because the three selected
  developer suites have different task coverage. It states that 488 harness
  errors are missing and that repair variants were not mutation-tested. The
  detailed denominators and sensitivity scores remain in the separate
  mutation-quality report.

Publication status: this is a **local draft**, not a public release. The v5
source tag exists, but the v5 release upload of its exact raw TACC archive was
rejected by automatic approval review pending explicit user authorization.
The new mutation-quality commit is also local; automatic approval review
rejected pushing this TACC-derived summary publicly without explicit user
authorization. The v6 availability paragraph is worded to avoid claiming
that either artifact has already been published. No raw archive was uploaded.

Before a final public v6 release, rerun the audit on the exact final source,
package its tables and permitted evidence, and verify that the availability
paragraph matches the artifacts actually published.
