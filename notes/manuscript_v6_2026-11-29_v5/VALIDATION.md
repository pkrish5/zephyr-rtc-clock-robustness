# Six-page v6 draft validation, v5 (second-review revision)

This revision follows the reviewer's second report (6/10, course grade A). No
experiment ran, and no table file or checked number changed.

## Changes

**Overclaims qualified**
- The abstract, contribution (3), the RQ3 answer and the conclusion now say:
  - the 7.648-s result holds at the one boot phase tested;
  - outcomes fall within the predicted band, at its detection-favorable edge;
  - landing on that edge was observed, not predicted.

**Phase mechanism (from driver code)**
- For relative alarms, `counter_ll_stm32_rtc.c` lines 531–536 add the extra
  tick unconditionally (`ticks += now + 1`).
- Arrival is therefore n+1 ticks minus the elapsed fraction of the current
  second.
- The observed arrivals (more than 2.6–2.9 ticks) imply each alarm was set
  within the first 10–40% of a second. Why it was set that early remains open.

**Cohort prediction (new, post hoc, read-only)**
- `band_prediction_check.py` applies the analysis to each generated suite's
  frozen, source-coded budget (`analysis/rtc_padding_audit.csv`) and compares it
  with the recorded 10-kHz outcomes (`repair_primary_index.csv`).
- **Rule:** V0 detects the fault if and only if its budget is under the ideal
  32-s arrival.
- **Result:** 30 of 30 predictions match.
  - 12 suites with budgets of 40–60 s accept the fault.
  - 18 suites with budgets of 15–30 s reject it.
- V1b (20.824 s) detects the fault in all 32 evaluable subjects.
- The 3 upstream subjects have no coded budget and are not scored.
- Output: `band_prediction_check.json`, which records the source hashes.

**Smaller fixes**
- **Figure 2:** the legend names both predicted edges, the 8-s tick is
  labelled, and the V1b/V2 label no longer overlaps the band.
- **Figure 1:** the caption says V1 is the counter's 13-s wait.
- **Wording:**
  - the 64-kHz polarity is made explicit ("the test passes");
  - the allowance comparison names the 7.648-s wait (A = 2 s);
  - the determinism inference now says "presumably";
  - the uncited claim attributed to Luo et al. is removed;
  - a bridging sentence explains why nominal-clock mutants cannot exercise
    wait sizing.

**Not changed, and why**
- **Merging Early/Late (Table 3):** not done, because table files are
  hash-checked; their values are identical in every row.
- **Dropping "Sel." from Table 2:** not done, for the same reason.
- **Clock fault-injection and virtual-platform citations:** not added, because
  none could be verified here.

## Verification

- **Source:** `main_v6.tex`, SHA-256 `d49fb9490e7911d9ad71cded2a736a29931836cedeeab261229b2f1b553e010c`.
- **PDF:** `main_v6.pdf`, SHA-256 `db7dae4655ed993ad3e7abff261a957ce57ec6bc2c632b66d0745fcef117fe0d`.
- **Build:** five pages, no overfull boxes, no undefined references.
- **Audit:** the verifier is copied unchanged from v4. It passes all 57 numeric
  checks, 11 table hashes and 19 citations.
