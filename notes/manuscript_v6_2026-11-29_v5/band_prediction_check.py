#!/usr/bin/env python3
"""Post-hoc check: does the arrival-band analysis predict each cohort subject's
10-kHz slow-fault outcome from its frozen, source-coded wait budget?

The cohort target is ten RTC seconds, which ideally takes 320000/f s, so 32 s
at 10 kHz. A latest-arrival budget D accepts the fault (no detection) if
D >= 32 s and detects it otherwise. V1b's ceiling is 20.824 s < 32 s.
Read-only: uses committed records, runs nothing.
"""
import csv, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
IDX = ROOT / "notes/final_submission_2026-11-02_v1/phase3_package_v2/repair_primary_index.csv"
PAD = ROOT / "analysis/rtc_padding_audit.csv"
ARRIVAL_10KHZ = 320000 / 10000
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
det = {}
for r in csv.DictReader(IDX.open()):
    if r["operator"] == "slow":
        det[(r["version_id"].rsplit("--", 1)[0], r["variant"])] = (r["detected"], r["evaluable"])
pad = {r["suite_id"]: r for r in csv.DictReader(PAD.open())}
rows, subjects = [], sorted({s for s, _ in det})
for s in subjects:
    b = pad.get(s, {}).get("clock_only_budget_s", "")
    b = float(b) if b not in ("", "unknown") else None
    v0, v1b = det[(s, "V0")], det.get((s, "V1b"))
    rows.append(dict(subject=s, budget_s=b, predicted_v0_detect=None if b is None else b < ARRIVAL_10KHZ,
                     observed_v0_detect=v0[0] == "True", v0_evaluable=v0[1] == "True",
                     observed_v1b_detect=None if v1b is None or v1b[1] != "True" else v1b[0] == "True"))
scored = [r for r in rows if r["predicted_v0_detect"] is not None and r["v0_evaluable"]]
out = dict(
    rule="V0 detects the 10-kHz fault iff coded budget < 32 s; V1b (20.824 s) detects whenever evaluable",
    scored_v0=len(scored), v0_matches=sum(r["predicted_v0_detect"] == r["observed_v0_detect"] for r in scored),
    v0_accepting=sorted(r["budget_s"] for r in scored if not r["observed_v0_detect"]),
    v0_detecting=sorted(r["budget_s"] for r in scored if r["observed_v0_detect"]),
    v1b_evaluable=sum(r["observed_v1b_detect"] is not None for r in rows),
    v1b_detected=sum(bool(r["observed_v1b_detect"]) for r in rows),
    unscored=[r["subject"] for r in rows if r["predicted_v0_detect"] is None],
    source_sha256={str(IDX.relative_to(ROOT)): sha(IDX), str(PAD.relative_to(ROOT)): sha(PAD)}, rows=rows)
assert out["v0_matches"] == out["scored_v0"] == 30
(Path(__file__).parent / "band_prediction_check.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
