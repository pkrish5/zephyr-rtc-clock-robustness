# Six-page v6 draft validation, v2 (availability wording)

This revision changes only the Code and Data Availability paragraph of
`paper/draft/main_v6.tex`. The earlier text said the public source "includes"
the mutation-quality analysis, but that analysis has not been pushed. The new
text lists it with the v5 raw archives as retained by the authors pending a
public evidence release. No numbers, tables or other sections changed, and no
experiment ran. The v1 validation in `notes/manuscript_v6_2026-11-28_v1/` stays
as it was.

- Source: `paper/draft/main_v6.tex`, SHA-256
  `a04be2bcc8911fe5d0a15fb865df33d8d71d8f49fced1973918e3d475d6e0fb4`.
- PDF: `paper/draft/main_v6.pdf`, SHA-256
  `64d7dcec77e74dfc1ea5f89bcf70e14f6212f7e3747b580248c12529025f02e1`.
- Compilation: the same cached `texlive/texlive:TL2022-historic` image, run with
  `latexmk -pdf` and no network. Six pages including references. The log has
  no overfull boxes, undefined references or errors. Pages were re-rendered
  into `rendered/`; page 6 was inspected.
- Audit: `verify_manuscript_v6.py` is copied unchanged from v1, so its outputs
  land here. It passed all 57 numeric checks, all 8 original table hashes, all
  3 readable table views and all 17 citation keys.
- Raw returns: the Job B and Job C archives were copied from the temporary
  local folder to `artifacts/mutation_return_20261128_raw_v1/`, which is
  private and not committed. Their SHA-256 values match the mutation-quality
  report.
