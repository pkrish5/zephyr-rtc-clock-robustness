# Six-page v6 draft validation, v6 (third-review revision)

This revision follows the reviewer's third report (6.5/10, accept, course grade
A). No experiment ran, and no table file or checked number changed.

## Changes

**Cohort check: caveats added (Section 4.3)**
- It is labelled post hoc, in the abstract as well.
- The budgets were coded by one author and committed on 2026-10-16. That is
  before the repair protocol was registered (2026-10-24), and the budgets have
  not changed since.
- The V1b half of the check holds by construction.
- No budget lies between 30 and 40 s, so the check confirms which side of the
  threshold each suite is on, not where the threshold lies.
- The 2x over-padding rule classifies the suites identically.
- Wording: "fit" is now "exceed".

**New Figure 3**
- A dot plot of each generated suite's coded budget against its V0 response
  to the 10-kHz fault, with lines at the 32-s arrival and the V1b ceiling.
- The data are from `../manuscript_v6_2026-11-29_v5/band_prediction_check.json`:
  - detects: 15 s x2, 16, 20 x5, 24, 25, 30 x8;
  - accepts: 40 x4, 45, 60 x7.

**Driver inference (Section 4.2)**
- It now states that `CONFIG_COUNTER_RTC_STM32_SUBSECONDS` is unset in our
  builds. All 20 counter `.config` files checked were unset, so one tick is
  one second.
- It now allows that delivery latency, rather than an early alarm setting,
  could account for the observed arrivals.
- The two phase hedges are merged: Section 3 now points to Section 4.2.

**Figures and tables**
- **Figure 1:** V1 is labelled "V1 (counter)".
- **Figure 2:**
  - x-axis ticks are now 3, 6, 8, 10 and 13, with an unlabelled tick at 7.648;
  - the point label reads "V1b/V2 (7.648 s)".
- **Table 3:** the caption notes that Early and Late are identical in every
  row. The table file is hash-checked and was not edited.

## Not done

- **Reference dates [8] and [14] (2026):** st.com refused automated download,
  so these could not be verified here. Check them by hand.

## Verification

- **Source:** `main_v6.tex`, SHA-256 `ca6dd8fd259295cd07b1e5bce18049c08785807d07a5369d2bf992799b2c17a7`.
- **PDF:** `main_v6.pdf`, SHA-256 `cb8944d8f1025d18c714e3a310beb68205b8b63f4d0120572147c7455ef65b4d`.
- **Build:** six pages including references, within the limit. Page 6 holds
  only the last three references. No overfull boxes and no undefined
  references. All pages were rendered into `rendered/` and inspected.
- **Audit:** the verifier is copied unchanged from v4. It passes all 57 numeric
  checks, 11 table hashes and 19 citations.
