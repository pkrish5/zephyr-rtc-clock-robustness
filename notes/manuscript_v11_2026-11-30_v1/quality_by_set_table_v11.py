"""RQ1-RQ4 summary table: developer vs base-prompt vs clock-spec-prompt suites, same metrics for each set.

No experiment runs; all inputs are existing archived summaries (read-only). Writes
quality_by_set_table.json (values + source hashes) and paper/draft/tables/quality_by_set_v9.tex.
"""
import csv, hashlib, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'notes/final_submission_2026-11-02_v1/phase3_package_v2'
PER_SUITE, FAULTS, YIELD = P / 'per_suite.csv', P / 'original_fault_cells.csv', P / 'yield_cells.csv'
PADDING = ROOT / 'analysis/rtc_padding_audit.csv'
MUT = ROOT / 'notes/mutation_quality_return_2026-11-28_v1/summary.json'
OUT_JSON = Path(__file__).with_name('quality_by_set_table_v11.json')
OUT_TEX = ROOT / 'paper/draft/tables/quality_by_set_v11.tex'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

rows = list(csv.DictReader(PER_SUITE.open()))
gen = [r for r in rows if r['scope'] == 'original_generated']
dev = [r for r in rows if r['scope'] == 'original_isolated_upstream']
pad = {r['suite_id']: r for r in csv.DictReader(PADDING.open())}
faults = {(r['group'], r['operator']): r for r in csv.DictReader(FAULTS.open())}
yields = list(csv.DictReader(YIELD.open()))
summ = json.loads(MUT.read_text())
mut, cov = summ['job_b'], summ['driver_line_coverage']
assert len(gen) == 66 and len(dev) == 3

SETS = [('developer', None), ('base', 'range_absent'), ('spec', 'range_present')]
MODELS = ['luna', 'sol', 'astra']

def fault(group_keys, op):
    d = sum(int(faults[(g, op)]['detected']) for g in group_keys)
    e = sum(int(faults[(g, op)]['evaluable']) for g in group_keys)
    m = sum(int(faults[(g, op)]['missing']) for g in group_keys)
    return d, e, m

out = {}
for name, cond in SETS:
    if cond is None:
        suites, groups, attempts = dev, ['upstream'], None
        mut_key, cov_key = 'upstream', 'upstream'
    else:
        suites = [r for r in gen if r['prompt_condition'] == cond]
        groups = [f'{m}|{cond}' for m in MODELS]
        attempts = sum(int(y['attempts']) for y in yields if y['condition'] == cond)
        mut_key, cov_key = cond.replace('range_absent', 'base').replace('range_present', 'clock'), None
        cov_key = mut_key
    status = [r['clock_status'] for r in suites]
    c = dict(attempts=attempts, usable=len(suites),
             clock_sensitive=sum(r['observed_clock_flip'] == 'True' for r in suites),
             robust_all_102=status.count('survives_observed_schedule'),
             robust_with_missing=status.count('unconfirmed_missing_verdicts'),
             slow=fault(groups, 'slow'), fast=fault(groups, 'fast'), nonarrival=fault(groups, 'nonarrival'),
             mut_median=mut['cohorts'][mut_key]['per_suite']['median'],
             mut_pooled=mut['cohorts'][mut_key]['score'],
             mut_explicit_pooled=mut['cohorts'][mut_key]['explicit_only_score'],
             cov_median=cov[cov_key]['median'])
    if cond is not None:
        coded = [pad[r['suite_id']] for r in suites if pad[r['suite_id']]['over_padded'] in ('yes', 'no')]
        c['over_padded'] = (sum(p['over_padded'] == 'yes' for p in coded), len(coded))
        c['slow_by_model'] = {m: fault([f'{m}|{cond}'], 'slow') for m in MODELS}
        c['usable_by_model'] = {m: sum(r['model'] == m for r in suites) for m in MODELS}
        rob = [r for r in suites if r['observed_clock_flip'] != 'True' and r['slow_evaluable'] == 'True']
        c['slow_robust'] = (sum(r['slow_detected'] == 'True' for r in rob), len(rob))
        complete = [r for r in rob if r['clock_status'] == 'survives_observed_schedule']
        c['slow_complete'] = (sum(r['slow_detected'] == 'True' for r in complete), len(complete))
        c['slow_robust_by_model'] = {m: (sum(r['slow_detected'] == 'True' for r in rob if r['model'] == m),
                                         sum(r['model'] == m for r in rob)) for m in MODELS}
        missed = [r for r in rob if r['slow_detected'] != 'True']
        c['robust_misses'] = dict(total=len(missed),
                                  over_padded=sum(pad[r['suite_id']]['over_padded'] == 'yes' for r in missed),
                                  uncoded=sum(pad[r['suite_id']]['over_padded'] == 'unknown' for r in missed))
    out[name] = c

D, B, R = out['developer'], out['base'], out['spec']
assert (B['attempts'], R['attempts'], B['usable'], R['usable']) == (45, 45, 34, 32)
assert (D['clock_sensitive'], B['clock_sensitive'], R['clock_sensitive']) == (3, 3, 0)
assert (B['robust_all_102'], B['robust_with_missing'], R['robust_all_102'], R['robust_with_missing']) == (28, 3, 27, 5)
assert (D['slow'][:2], B['slow'][:2], R['slow'][:2]) == ((3, 3), (26, 34), (23, 32))
assert (B['nonarrival'], R['nonarrival']) == ((33, 33, 1), (32, 32, 0))
assert (B['over_padded'], R['over_padded']) == ((7, 17), (5, 13))
assert (B['slow_robust'], R['slow_robust']) == ((23, 31), (23, 32))
assert (B['slow_complete'], R['slow_complete']) == ((20, 28), (19, 27))
assert (B['robust_misses'], R['robust_misses']) == (dict(total=8, over_padded=7, uncoded=1), dict(total=9, over_padded=5, uncoded=4))
assert all(c['robust_misses']['total'] == c['robust_misses']['over_padded'] + c['robust_misses']['uncoded'] for c in (B, R))

pct = lambda x: f'{100 * x:.1f}'
frac = lambda t: f'{t[0]}/{t[1]}'
def row(label, f):
    return f'{label} & ' + ' & '.join(f(c) for c in (D, B, R)) + '\\\\'
dash = lambda f: (lambda c: f(c) if c is not D else '--')
lines = ['% Generated by notes/manuscript_v11_2026-11-30_v1/quality_by_set_table_v11.py. Do not edit by hand.',
         '\\begin{tabular}{@{}lrrr@{}}\\toprule',
         'Metric & Developer & Base & Clock\\\\',
         ' & (3 selected) & prompt & spec\\\\\\midrule',
         row('Attempts/usable', lambda c: f"{c['attempts']}/{c['usable']}" if c['attempts'] else f"--/{c['usable']}"),
         row('Observed clock-sensitive', lambda c: f"{c['clock_sensitive']}/{c['usable']}"),
         '\\midrule',
         row('Slow fault, all suites', lambda c: frac(c['slow'])),
         row('Slow, no legal fail', dash(lambda c: frac(c['slow_robust']))),
] + [row(f'\\quad {m.capitalize()}', dash(lambda c, m=m: frac(c['slow_robust_by_model'][m]))) for m in MODELS] + [
         row('Over-padded$^{*}$', dash(lambda c: frac(c['over_padded']))),
         row('Nonarrival detected', lambda c: frac(c['nonarrival'])),
         row('Fast fault detected', lambda c: frac(c['fast'])),
         row('Mutation, median \\%', lambda c: pct(c['mut_median'])),
         row('Mutation, assertion-only \\%', lambda c: pct(c['mut_explicit_pooled'])),
         row('Line coverage, median \\%', lambda c: pct(c['cov_median'])),
         '\\bottomrule\\end{tabular}']
OUT_TEX.write_text('\n'.join(lines) + '\n')
OUT_JSON.write_text(json.dumps(dict(status='PASS', renode_runs=0, sets=out,
    sources={str(p.relative_to(ROOT)): sha(p) for p in (PER_SUITE, FAULTS, YIELD, PADDING, MUT)},
    table_sha256=sha(OUT_TEX)), indent=1, sort_keys=True) + '\n')
print(OUT_TEX.read_text())
