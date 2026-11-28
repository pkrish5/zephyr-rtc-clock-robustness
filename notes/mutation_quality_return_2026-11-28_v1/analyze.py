#!/usr/bin/env python3
"""Audit the sealed Job B/C returns and summarize mutation quality.

This reads only returned JSON and the Job A coverage summary. It never runs
firmware or changes the archived records. Job C's early pending verdicts are
recomputed against its completed, in-job baseline.
"""

import argparse
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def percentile(values, fraction):
    values = sorted(values)
    pos = (len(values) - 1) * fraction
    lo = int(pos)
    return values[lo] + (values[min(lo + 1, len(values) - 1)] - values[lo]) * (pos - lo)


def verdict(record, baseline):
    outcome = record["outcome"]
    if outcome in {"harness_error", "build_failure"}:
        return outcome
    if outcome == baseline["outcome"] and record["cases"] == baseline["cases"]:
        return "survived"
    return "killed"


def audit_job(output, job_id):
    meta = output / "job_metadata"
    plan = read(meta / "plan.json")
    execution = read(meta / "execution.json")
    assert sha(meta / "execution.json") == (meta / "execution.sha256").read_text().split()[0]
    assert sha(meta / "plan.json") == execution["plan_sha256"]
    assert read(meta / "protected_before.json") == read(meta / "protected_after.json")
    assert read(meta / "input_after.json")["passed"] is True
    apps = {a["id"]: a for a in plan["apps"]}
    baselines = {a: read(output / "records" / f"{a}-baseline.json") for a in apps}
    assert all(b["outcome"] == "complete" for b in baselines.values())
    assert all(all(c["status"] in {"pass", "skip"} for c in b["cases"]) for b in baselines.values())
    chunks = read(meta / "mutant_chunks.json")
    schedule = read(meta / "mutant_schedule.json")
    expected = {(chunk.rsplit("#", 1)[0], mutant)
                for chunk in schedule["order"] for mutant in chunks[chunk]}
    records = {}
    premature = Counter()
    for path in (output / "mutants").rglob("*.json"):
        row = read(path)
        key = (row["app_id"], row["mutant_id"])
        assert key not in records
        assert key in expected
        assert row["slurm_job_id"] == job_id
        assert row["plan_sha256"] == execution["plan_sha256"]
        final = verdict(row, baselines[key[0]])
        stored = row["verdict"]
        if stored == "pending_baseline":
            premature[final] += 1
        else:
            assert stored == final, (key, stored, final)
        row["final_verdict"] = final
        records[key] = row
    assert set(records) == expected
    return dict(plan=plan, apps=apps, baselines=baselines, records=records,
                premature=dict(premature), scheduled=len(expected))


def score(rows):
    counts = Counter(r["final_verdict"] for r in rows)
    causes = Counter(r.get("kill_cause") or
                     (r["outcome"] if r["outcome"] in {"wall_cap", "virtual_timeout"} else "case_vector")
                     for r in rows if r["final_verdict"] == "killed")
    evaluable = counts["killed"] + counts["survived"]
    assert evaluable > 0
    explicit = counts["killed"] - causes["wall_cap"] - causes["virtual_timeout"]
    return dict(planned=len(rows), killed=counts["killed"], survived=counts["survived"],
                harness_error=counts["harness_error"], build_failure=counts["build_failure"],
                score=counts["killed"] / evaluable,
                explicit_only_score=explicit / (explicit + counts["survived"]),
                kill_cause=dict(causes))


def distribution(values):
    return dict(n=len(values), median=statistics.median(values), q1=percentile(values, .25),
                q3=percentile(values, .75), min=min(values), max=max(values))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job-b", type=Path, required=True, help="extracted output/ directory")
    ap.add_argument("--job-c", type=Path, required=True, help="extracted output/ directory")
    ap.add_argument("--job-a-summary", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    b = audit_job(args.job_b, "3605243")
    c = audit_job(args.job_c, "3605506")
    by_app = defaultdict(list)
    for (app, _), row in b["records"].items():
        by_app[app].append(row)
    suites = {a: score(rows) for a, rows in by_app.items()}
    cohorts = {}
    for set_name in ("upstream", "base", "clock"):
        ids = [a for a in suites if b["apps"][a]["set"] == set_name]
        rows = [r for a in ids for r in by_app[a]]
        cohorts[set_name] = dict(**score(rows), per_suite=distribution([suites[a]["score"] for a in ids]),
                                 explicit_only_per_suite=distribution([suites[a]["explicit_only_score"] for a in ids]))
    family = {}
    for name in sorted({a["family"] for a in b["apps"].values() if a["set"] != "counter"}):
        family[name] = {}
        for set_name in ("upstream", "base", "clock"):
            ids = [a for a in suites if b["apps"][a]["family"] == name and b["apps"][a]["set"] == set_name]
            family[name][set_name] = distribution([suites[a]["score"] for a in ids])
    paired = []
    for a in suites:
        if "range_present" not in a:
            continue
        partner = a.replace("range_present", "range_absent")
        if partner in suites:
            paired.append(dict(clock=a, base=partner, clock_score=suites[a]["score"],
                               base_score=suites[partner]["score"],
                               difference=suites[a]["score"] - suites[partner]["score"]))
    diffs = [x["difference"] for x in paired]
    a_summary = read(args.job_a_summary)
    coverage = {}
    for app, row in a_summary["per_app"].items():
        if row["coverage"] is not None:
            coverage[app] = row["coverage"]
    for app in b["apps"]:
        path = args.job_b / "records" / f"{app}-traced.json"
        if path.exists():
            coverage[app] = read(path)["driver_line_coverage"]
    assert all(a in coverage for a in b["apps"])
    coverage_by_set = {name: distribution([coverage[a] for a in b["apps"] if b["apps"][a]["set"] == name])
                       for name in ("upstream", "base", "clock", "counter")}
    replay = [read(p) for p in (args.job_b / "replays").glob("*.json")]
    assert len(replay) == 30
    assert all(r["reproduced"] is True and r["original_verdict"] == "killed" for r in replay)
    counter_app = next(iter(c["apps"]))
    b_counter = b["baselines"][counter_app]
    c_counter = c["baselines"][counter_app]
    assert (b_counter["outcome"], b_counter["cases"], b_counter["uart_sha256"]) == (
        c_counter["outcome"], c_counter["cases"], c_counter["uart_sha256"])
    result = dict(job_b=dict(scheduled=b["scheduled"], overall=score(list(b["records"].values())),
                             cohorts=cohorts, families=family, suites=suites,
                             paired_clock_vs_base=dict(n=len(diffs), distribution=distribution(diffs),
                                                       improved=sum(x > 0 for x in diffs),
                                                       worse=sum(x < 0 for x in diffs), equal=sum(x == 0 for x in diffs)),
                             replay=dict(selected=len(replay), reproduced=sum(r["reproduced"] for r in replay))),
                  job_c=dict(scheduled=c["scheduled"], overall=score(list(c["records"].values())),
                             premature_stored_verdicts=c["premature"],
                             baseline_matches_job_b=True),
                  driver_line_coverage=coverage_by_set,
                  integrity=dict(job_b_execution_sha256=sha(args.job_b / "job_metadata/execution.json"),
                                 job_c_execution_sha256=sha(args.job_c / "job_metadata/execution.json"),
                                 job_b_protected_unchanged=True, job_c_protected_unchanged=True,
                                 job_b_inputs_passed=True, job_c_inputs_passed=True))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"job_b": {k: v for k, v in result["job_b"].items() if k != "suites"},
                      "job_c": result["job_c"], "driver_line_coverage": coverage_by_set},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
