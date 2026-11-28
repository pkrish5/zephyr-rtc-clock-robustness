# Mutation-quality return: Jobs B and C

This is a post-run audit of the preregistered Job B and Job C returns, not a new
experiment. The six-page v5 manuscript has not been changed on the basis of
this analysis. The analysis code and full per-suite results are in `analyze.py`
and `summary.json` in this directory.

## Provenance and completeness

| Job | Slurm ID | State | Elapsed | Archive SHA-256 | Scheduled / recorded |
|---|---:|---|---:|---|---:|
| B, RTC suites | 3605243 | COMPLETED 0:0 | 10:15:03 | `44ec833638c2ad79c607436b358351327e0cc3cce6c49b38a88f31acb0004678` | 18,093 / 18,093 |
| C, counter application | 3605506 | COMPLETED 0:0 | 02:41:18 | `4b7ca35ba876ca7cfcd1855a11b82746fb3398d0cf527cd3b826ecb1a5a58b7d` | 197 / 197 |

Local archive hashes match TACC. Both execution hashes match their sealed
execution files; plan hashes, input checks, and protected-file before/after
checks pass. Every recorded pair matches the job's actual schedule exactly.
All 70 RTC/auxiliary baselines and the Job C counter baseline complete. The
Job B and Job C counter baselines have identical case vectors and UART hashes.
The selected 30 Job B killed-pair replays reproduce the original outcome and
case vector. These 30 are only 0.4% of the 7,396 Job B kills, so this check does
not establish stability of every kill.

Job C ran its baseline alongside mutant runs. Fifteen stored verdicts therefore
say `pending_baseline` although that baseline eventually completed. The
registered analysis rule recomputes all Job C verdicts from raw outcomes
against the in-job baseline: nine of those fifteen are killed, four survive,
and two are harness errors. The raw records remain unchanged.

## Results

The denominator for each score is **killed + survived** among covered,
compiled, non-equivalent, deduplicated mutants. Harness errors stay missing.
The percentages below are from the complete returned schedule, one nominal
32-kHz run per pair. The `explicit-only` sensitivity excludes timeout kills.

| RTC set | Suites | Covered pairs | Killed | Survived | Harness errors | Score | Explicit-only score | Median suite score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Developer upstream | 3 | 773 | 317 | 434 | 22 | 42.2% | 37.6% | 40.1% |
| Base-prompt generated | 34 | 8,914 | 3,660 | 5,016 | 238 | 42.2% | 37.9% | 42.0% |
| Clock-range generated | 32 | 8,406 | 3,419 | 4,759 | 228 | 41.8% | 37.1% | 42.0% |

Across all RTC pairs, 7,396 kills, 10,209 survivals, and 488 harness errors
give a 42.0% pooled score. Of the kills, 6,139 change a case vector, 1,145
reach the virtual-time cap, and 112 reach the wall cap. Removing timeout kills
from numerator and denominator yields 37.6%. The pool counts repeated mutant
IDs tested against different suites; it is not a count of distinct defects.

In 32 matched model/task/replicate base-versus-clock pairs, the clock prompt's
suite score is higher in 10, lower in 18, and equal in four; the median paired
difference is **-0.31 percentage points**. This does not support a general
mutation-quality gain from mentioning the clock range. The three upstream
suite scores are 36.2% (callback), 48.0% (pending), and 40.1% (counting). Their
variation across tasks is larger than the pooled difference between prompts,
so a pooled human-versus-generated advantage would be misleading.

Job A plus Job B's two recovered traces yield median driver line coverage of
74.2% for the three upstream suites, 72.2% for base-prompt suites, and 71.2%
for clock-range suites. Coverage is source-line attribution from optimized
Renode execution traces; it is not evidence that assertions check those lines.

The full upstream counter application covers 197 runnable counter mutants.
Post-baseline scoring gives 78 killed, 117 survived, and two harness errors:
**40.0%** mutation score, or **37.1%** with nine virtual-timeout kills excluded.
Its traced driver line coverage is 156/174 = **89.7%**. The application has
four passing and seven skipped cases at nominal rate. This is a different
driver and a multi-case application, so its score is not directly comparable
with an individual RTC suite score.

## Meaning for the six-page paper

This study addresses the instructor's request for an established test-quality
measure and a comparison with developer tests. It supports a narrow statement:
the evaluated generated RTC suites have **similar measured coverage and
mutation sensitivity** to the three selected developer RTC suites in this
simulator and operator set; the clock-range prompt does not consistently
improve either metric. It does not validate the generated tests as equally
useful in practice, establish repair preservation, or measure real hardware.

The v5 paper's main repair claim concerns selected slow-clock and alarm-offset
faults, while these source mutants challenge many driver behaviors at nominal
rate. The two bodies of evidence answer different questions. For six pages, a
compact supplementary paragraph or small table can report the cohort medians,
the counter application score, and the missing-outcome caveat. A detailed
per-suite table belongs in the supplement. The paper should not describe
this as a mutation score *before versus after repair*: the 33 repair subjects
were not mutation-tested here.

## Limits and follow-up

- The sampled 69 RTC suites and one counter application are selected cases in
  one Renode model. There are only three developer RTC suites and one upstream
  counter application; no population estimate follows.
- The mutation operator set and line-coverage filter shape the scores. Trivial
  compiler equivalence and duplicate elimination remove easy redundancies,
  but surviving mutants may still be semantically equivalent.
- A timeout is scored as a kill under the registered rule, although a timeout
  can reflect simulator behavior. The explicit-only sensitivity keeps that
  source visible.
- 488 RTC and two counter harness errors are not silently treated as survival.
  Missing outcomes could affect the comparison.
- The registered 30-pair replay is a limited stability probe. A larger,
  separately registered replay would strengthen the result if this becomes a
  central claim; no broad rerun is needed to report the present bounded result.
- Repair variants were excluded from Jobs B/C. Testing selected repaired and
  original variants against the same activated mutants would be required to
  claim mutation-score preservation after repair.

## Reproduction

With the returned Job B and Job C tarballs extracted to private local paths,
run `analyze.py` with `--job-b`, `--job-c`, `--job-a-summary`, and `--out`.
The script checks all pair keys, stored verdicts, plan/execution hashes,
protected-file snapshots, baseline completion, and replay agreement before
writing the summary. The raw archives remain on TACC under
`/scratch/10970/pk23377/zephyr-rtc-clock-robustness/jobs/{3605243,3605506}/`
and in a private local temporary directory. They have not been uploaded to a
public release.
