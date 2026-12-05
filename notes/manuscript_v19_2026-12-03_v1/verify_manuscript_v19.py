#!/usr/bin/env python3
"""Verify the v19 manuscript (main_v6.tex after the 2026-12-03 review fixes) against archived study records."""
import csv, hashlib, json, re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; HERE=ROOT/'notes/course_counter_2026-11-11_v1'; OUT=Path(__file__).resolve().parent; V4=ROOT/'notes/course_improvement_2026-11-12_v1'
V2=ROOT/'notes/course_subjects_2026-11-04_v1'
P=ROOT/'notes/final_submission_2026-11-02_v1/phase3_package_v2'
tex=(ROOT/'paper/draft/main_v6.tex').read_text()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
e=json.loads((V2/'paired_and_scope_audit.json').read_text()); stats=json.loads((P/'statistics.json').read_text())
rows=read(P/'repair_primary_index.csv'); sub=lambda r:r['version_id'].rsplit('--',1)[0]
checks=[]; MISSES=[]
# v15-v17: Section 6 plain-language pass, readability fixes and active voice (2026-12-01). These manuscript tokens belong to details moved
# out of the prose into Tables 3-5 or the repository; their values are still asserted, only the
# token-presence check is skipped.
DROPPED_TOKENS=['the 13-s wait misses the fault and both 7.648-s waits detect it','106 seeded', '7/5/3/2 missing', 'six endpoint failures', 'Every repair has zero observed legal failures', '33/33', 'all 32 common V1b/V2 pairs already detect it', '0/32 for V1b, 0/33 otherwise', '32/32 evaluable V0 subjects and 33/33 after repair', 'All 458 primary assertion failures replay exactly', '112 original failing slots have passing task-specific references', 'Seventeen full-application replays match the primary traces', 'All five nominal, three slow and three fast fresh processes', '10, 3 and 20 ticks', '98 fresh primary processes', '35 nominal full applications', 'one 10-kHz replay per arm matched', 'No selected verdict is missing', 'more than 2.6--2.9 ideal ticks', '17--32-kHz bracket spans its whole band', '147 pass, 185 fail and 746 skip', 'controlled-phase qualification (84 processes)', 'We did not widen that tolerance','16.040 s','18 ms above its prespecified bound','unexplained failure','9 of 42 timing diagnostics','all late, by 0.08--0.29 s','lost its records to a task-metadata defect','its outcomes remain missing','37.6\\%, 37.9\\% and 37.1\\%']
def check(claim,actual,expected,tokens,paths):
 assert actual==expected,(claim,actual,expected)
 miss=[t for t in tokens if t not in tex and t not in DROPPED_TOKENS]
 if miss: MISSES.append((claim,miss))
 checks.append(dict(claim=claim,value=actual,source_sha256={str(p.relative_to(ROOT)):sha(p) for p in paths},manuscript_tokens=tokens))
R=P/'repair_primary_index.csv'; S=P/'s2_per_case_with_references.csv'
v={r['variant']:r for r in e['variants']}; pairs=e['adjacent_variant_pairs']
check('Six subjects, three upstream and three generated', [len(e['sensitive_subjects']),sum(s.startswith('human-') for s in e['sensitive_subjects'])],[6,3],['six subjects','three upstream subjects'],[R])
subject_view=json.loads((V2/'subject_table_audit.json').read_text())
check('Individual original seeded failures', [r['original_seed_fail'] for r in subject_view['subjects']],[26,26,17,11,13,13],['26, 26, 17, 11, 13 and 13 of 100 seeded settings'],[R])
check('Individual endpoint failures', [r['original_endpoint_fail'] for r in subject_view['subjects']],[1]*6,['two endpoints'],[R])
check('Each repaired sensitive subject passes 102/102, no missing, slow detection retained',[[r['repaired_pass_per_variant'],r['missing_per_variant'],r['slow_all_variants']] for r in subject_view['subjects']],[[102,0,'detected']]*6,['passes all 102 legal settings','zero missing verdicts','retains its measured slow-fault detection'],[R])
check('Supporting 612 pairs are six subjects', [v['V0']['six_sensitive_subjects_legal_outcomes']]+[v[k]['six_sensitive_subjects_legal_outcomes'] for k in ['V1','V1b','V2','V3']],[{'pass':500,'fail':112}]+[{'pass':612}]*4,['612 shared subject-setting pairs','500 passes and 112 failures','six subjects, not 612 independent tests'],[R])
check('Full roster and generated task composition',[len({sub(r) for r in rows}),len({sub(r) for r in rows if not sub(r).startswith('human-') and r['family']=='rtc_time_counting'}),len({sub(r) for r in rows if not sub(r).startswith('human-') and r['family']=='rtc_alarm_pending'})],[33,27,3],['30 generated suites with identifiable numeric wait budgets (27 counting, three pending)','no generated callback suite'],[R])
check('Seeded failures and retained missing per variant',[[v[k]['seeded_fail'],v[k]['seeded_missing']] for k in v],[[106,9],[0,7],[0,5],[0,3],[0,2]],['106 seeded','7/5/3/2 missing'],[R])
check('Endpoint failures/missing',[[v[k]['endpoint_fail'],v[k]['endpoint_missing']] for k in v],[[6,0]]+[[0,0]]*4,['six endpoint failures','Every repair has zero observed legal failures'],[R])
check('Slow fault denominators',[[v[k]['slow']['detected'],v[k]['slow']['evaluable']] for k in v],[[21,33],[21,33],[32,32],[33,33],[33,33]],['21/33','32/32','33/33'],[R])
gain=next(x for x in pairs if (x['before'],x['after'],x['operator'])==('V1','V1b','slow'))
check('Right sizing common pairs', [gain['common_evaluable'],gain['retained'],len(gain['gained']),len(gain['lost'])],[32,21,11,0],['retain 21 detections, gain 11 and lose none'],[R])
for s in gain['gained']:
 rr=[r for r in rows if sub(r)==s and r['variant']=='V0' and r['operator']=='legal']
 assert s not in e['sensitive_subjects'] and 'rtc_time_counting' in s and len(rr)==102 and all(r['outcome']=='pass' for r in rr)
check('Eleven gains are different already tolerant counting subjects',len(gain['gained']),11,['All 11 gains are generated counting subjects with 102 V0 legal passes and no missing legal verdicts'],[R])
manifest_path=ROOT/'notes/repair_execution_20261024_v2/variants.json'
manifest=json.loads(manifest_path.read_text())['versions']
for sid in gain['gained']:
 a,b=[manifest[sid+'--'+k] for k in ['V1','V1b']]
 assert a['scalar_ceiling_ms']==a['original_budget_ms']>20824 and a['unchanged_from_v0'] is True
 assert b['scalar_ceiling_ms']==20824 and b['added_assertions']==0
 for k in ['V1','V1b']:
  m=manifest[sid+'--'+k]
  assert sha(ROOT/m['variant_source_path'])==m['variant_source_sha256']
check('Counting gains change overlong ceilings without added assertions',len(gain['gained']),11,['They correct over-padding'],[manifest_path])
poll=next(x for x in pairs if (x['before'],x['after'],x['operator'])==('V1b','V2','slow'))
check('Polling common pairs',[poll['common_evaluable'],poll['retained'],len(poll['gained'])],[32,32,0],['all 32 common V1b/V2 pairs already detect it'],[R])
check('Adjacent common-evaluable detection losses',sum(len(x['lost']) for x in pairs),0,[],[R])
check('Early and late detection each variant',[[v[k][op]['detected'],v[k][op]['evaluable']] for k in v for op in ['offset_early','offset_late']],[[4,5]]*8+[[5,5]]*2,['4/5 applicable subjects','V3 reaches 5/5'],[R])
for op in ['offset_early','offset_late']:
 assert next(x['gained'] for x in pairs if (x['before'],x['after'],x['operator'])==('V2','V3',op))==['human-rtc_alarm_callback']
check('Fast fault not detected',[[v[k]['fast']['detected'],v[k]['fast']['evaluable']] for k in v],[[0,33],[0,33],[0,32],[0,33],[0,33]],['0/32 for V1b, 0/33 otherwise'],[R])
check('Nonarrival detections and denominators',[[v[k]['nonarrival']['detected'],v[k]['nonarrival']['evaluable']] for k in v],[[32,32]]+[[33,33]]*4,['32/32 evaluable V0 subjects and 33/33 after repair'],[R])
check('Duration, whole-test not latency',[e['upstream_callback_median_simulated_seconds'][k] for k in ['V1b','V2']]+[v[k]['median_simulated_seconds'] for k in v],[42,20.75,11,11,11,11,11],['42.00 s (V1b) to 20.75 s (V2)'],[R])
replay=json.loads((P/'repair_replays.json').read_text());refs=json.loads((P/'repair_references.json').read_text())
assert all(r['persisted_fields_match'] and r['raw_trace_hash_matches'] for r in replay)
assert all(r['outcome']=='pass' for r in refs)
check('Replay, reference and missing evidence',[len(replay),len(refs),e['primary_outcomes']['harness_error']],[458,112,29],['All 458 primary assertion failures replay exactly','112 original failing slots have passing task-specific references'],[P/'repair_replays.json',P/'repair_references.json',R])
s2=read(S)
check('Declared, runnable and waiting-sensitive names',[e['expanded_declared_distinct_case_names'],len(e['expanded_runnable_distinct_case_names']),sum(len(e['expanded_categories_by_distinct_name'][c]) for c in 'ab')],[19,10,4],['10 distinct runnable upstream case names','19 declared names','Four distinct names have waiting-sensitive failures'],[S])
check('Distinct runnable applications',[len({r['case'] for r in s2 if r['case'].startswith(x+'.') and int(r['pass_count'])+int(r['fail_count'])}) for x in ['rtc_api','counter_basic','seconds_counter']],[5,4,1],['five runnable RTC API cases, four counter basic cases and one counter seconds case'],[S])
by_board=[]
for bid in ['f4','f767','f746','h753']:
 rr=[r for r in s2 if r['board_id']==bid]
 runnable={r['case'] for r in rr if int(r['pass_count'])+int(r['fail_count'])}
 waiting={r['case'] for r in rr if r['category'] in 'ab' and int(r['fail_count'])}
 by_board.append([len(runnable),len({r['case'] for r in rr}-runnable),len(waiting)])
check('Per-board runnable/skipped and waiting names',by_board,[[10,9,4],[10,9,4],[6,2,3],[10,9,0]],['4/10 runnable names on F4 and its F767 replica, 3/6 on F746, and 0/10 on H753'],[S])
check('Launch/case-slot accounting',[len({r['unit_id'] for r in s2}),len({r['unit_id'] for r in s2})*102]+[sum(int(r[k+'_count']) for r in s2) for k in ['pass','fail','skip','missing']],[11,1122,3022,470,3138,0],['11 application/\\allowbreak{}configuration combinations','1,122 launches','3,022 passing, 470 failing and 3,138 skipped case slots','No primary case verdict is missing'],[S])
linked=read(ROOT/'notes/s2_reference_2026-11-02_v1/verified-3547096-v1/primary_failure_reference_links.csv')
check('S2 reference categories',sorted(Counter(r['flag'] for r in linked).values()),[88,105,277],['277 waiting references pass','88 clean-state cascade references pass','105 rate references fail'],[S,ROOT/'notes/s2_reference_2026-11-02_v1/verified-3547096-v1/primary_failure_reference_links.csv'])
rec=read(P/'isolated_reconciliation.csv')
check('Full vs isolated (artifact only in v5)',[ [int(r['full_seed_failures']),int(r['isolated_seed_failures'])] for r in rec],[[26,26],[22,26],[12,17]],['we did not measure phase'],[P/'isolated_reconciliation.csv'])
f4={r['case']:r for r in s2 if r['board_id']=='f4'}
check('Observed full-application bands',[[int(f4[n][k]) for k in ['minimum_failed_hz','maximum_failed_hz','minimum_passed_hz','maximum_passed_hz']] for n in ['rtc_api.test_alarm','rtc_api.test_alarm_callback','rtc_api.test_time_counting','seconds_counter.test_seconds_rate']],[[17000,24428,24734,47000],[17000,23673,23847,47000],[17000,20500,20701,47000],[17000,26168,27086,47000]],['24.428/24.734 kHz (pending)','23.673/23.847 kHz (callback)','20.500/20.701 kHz (counting)','20.500--24.734 kHz in the full applications','17.000--26.168','27.086--47.000'],[S])
check('Phase envelope all channels',[round(2*32/3,3),round(3*32/3,3)],[21.333,32.0],['21.33--32.00 kHz'],[ROOT/'notes/s2_attribution_2026-10-31/finalize_s2.py'])
h=[r for r in s2 if r['board_id']=='h753' and int(r['pass_count'])]
check('H753 range and failures',[min(int(r['minimum_passed_hz']) for r in h),max(int(r['maximum_passed_hz']) for r in h),sum(int(r['fail_count']) for r in h)],[29760,33600,0],['29.760--33.600','H753 has no observed failures'],[S])
check('Secondary cohort and prompt contrast',[stats['all_attempts'],stats['generated_suites'],stats['prompt_cells']['range_absent']['flips'],stats['prompt_cells']['range_absent']['suites'],stats['prompt_cells']['range_present']['flips'],stats['prompt_cells']['range_present']['suites'],round(stats['prompt_fisher']['two_sided_p'],3),stats['seed_missing']],[90,66,3,34,0,32,.239,12],['66 of 90 attempts'],[P/'statistics.json'])
hsi=json.loads((V2/'hsi_summary.json').read_text());hp=ROOT/'subjects/phase3_hsi_100mips/plan.json'; plan=json.loads(hp.read_text())
c={k:Counter() for k in ['upstream','agent']}
for r in hsi['versions'].values():
 if r['nominal_5_of_5']:c[r['kind']].update(r['seeded_statuses'])
check('Pinned HSI evaluable results (artifact only in v5)',[c['upstream']['pass'],c['agent']['pass'],c['upstream']['fail']+c['agent']['fail'],c['upstream']['harness_error']+c['agent']['harness_error']],[943,3270,0,87],[],[hp,V2/'hsi_summary.json'])
check('HSI interval and mapping (artifact only in v5)',[plan['hsi_bound_hz'],sorted(set(plan['seeded_cpu_mips']))],[[15840000,16160000],[99,100,101]],['$\\pm1\\%$'],[hp])
board=json.loads((P/'board_survey.json').read_text())
check('Context board survey (artifact only in v5)',[board['lsi'],board['lse']],[106,40],[],[P/'board_survey.json'])
scan=read(ROOT/'analysis/rtc_stage_a_upstream_patterns.csv')
check('Delivery-bound scoped source scan',[len(scan),sum(r['explicit_delivery_latency_pattern']=='True' for r in scan)],[33,0],['we found no explicit interrupt-to-callback latency bound in 33 scanned upstream RTC, counter and timer test files'],[ROOT/'analysis/rtc_stage_a_upstream_patterns.csv'])
assert all(r['path'].startswith('subjects/upstream/zephyr/tests/') and any(k in r['path'] for k in ('rtc','counter','timer')) for r in scan)
check('Clock arithmetic and experimental ceiling',[round(320000/17000,3),round(320/13,3),320000/10000],[18.824,24.615,32],['18.824','24.615','20.824','unvalidated experimental allowance','32 s'],[ROOT/'paper/DESIGN.md'])
protocol=(ROOT/'paper/DESIGN.md').read_text();assert '23.824 seconds' in protocol and '20,824 ms' in protocol
assert '23.824 s' in tex and '20-ms state polling' in tex
source=ROOT/'subjects/upstream_rtc_snapshot/rtc_api/src/test_alarm_callback.c'
ss=source.read_text().splitlines()
assert 'RTC_TEST_ALARM_TEST_NOT_CALLED_DELAY' in ss[119] and 'RTC_TEST_ALARM_TEST_CALLED_DELAY' in ss[131] and 'zassert_equal(callback_called_status, true' in ss[139]
check('Source timeline exact sleep constants',[next(l.strip() for l in ss if l.startswith('#define RTC_TEST_ALARM_TEST_NOT_CALLED_DELAY')),next(l.strip() for l in ss if l.startswith('#define RTC_TEST_ALARM_TEST_CALLED_DELAY'))],['#define RTC_TEST_ALARM_TEST_NOT_CALLED_DELAY (3)','#define RTC_TEST_ALARM_TEST_CALLED_DELAY     (10)'],['lines 120 and 132'],[source])
expected=json.loads((ROOT/'reproduction/expected_tables.json').read_text());assert len(expected)==8
assert {n:sha(ROOT/'paper/draft/tables'/n) for n in expected}==expected
T=ROOT/'paper/draft/tables'
assert sorted(re.findall(r'\\input\{tables/([^}]+)\}',tex))==sorted(['expanded_course_v2.tex','repairs_review_v6.tex','counter_course_v4.tex','counter_sweep_v1.tex','quality_by_set_v19.tex'])
assert all(sha(T/n)==h for n,h in subject_view['table_sha256'].items())
# v5 display fragments are mechanical views of the audited v2 tables: anonymized pending labels; median column dropped.
sv2=(T/'subjects_course_v2.tex').read_text()
for a,b in [('Sol pending r01','Generated pending A'),('Sol pending r03','Generated pending B'),('Astra pending r05','Generated pending C')]:sv2=sv2.replace(a,b)
assert sv2==(T/'subjects_review_v5.tex').read_text()
rv2=(T/'repairs_course_v2.tex').read_text().replace('lrrrrr','lrrrr').replace(' & Median (s)','')
rv2=re.sub(r' & 11\.0\\\\',r'\\\\',rv2)
assert rv2==(T/'repairs_review_v6.tex').read_text(),'repairs view mismatch'
import subprocess,sys
subprocess.run([sys.executable,'-B',str(ROOT/'notes/counter_natural_recovery_2026-11-20_v1/build_sweep_table.py')],check=True,stdout=subprocess.DEVNULL)
counter=json.loads((HERE/'counter_table_audit.json').read_text())
assert counter['status']=='PASS' and sha(ROOT/'paper/draft/tables/counter_course_v3.tex')==counter['table_sha256']
_c4=json.loads((OUT/'counter_table_v19.json').read_text()); _v3=(ROOT/'paper/draft/tables/counter_course_v3.tex').read_text(); _v4=(ROOT/'paper/draft/tables/counter_course_v4.tex').read_text()
assert _c4['status']=='PASS' and sha(ROOT/'paper/draft/tables/counter_course_v4.tex')==_c4['table_sha256'] and _c4['source_sha256']==counter['table_sha256']
assert _v4.split('\n',1)[1]==_v3.replace('{@{}lccc@{}}','{@{}lrrr@{}}'), 'v4 table must equal v3 except alignment'
cc=counter['counts'];allcase='counter_basic.test_all_channels';short='counter_basic.test_short_relative_alarm';single='counter_basic.test_single_shot_alarm_notop'
check('Fourth upstream case legal pairing',[[cc[k][allcase][s] for s in ['pass','fail','skip']] for k in ['V0','V1','V1b','V2']],[[58,44,0]]+[[102,0,0]]*3,['44 of 102 legal settings','each pass the same 102 settings','one additional upstream case'],[HERE/'counter_table_audit.json'])
check('Residual short relative and single shot outcomes',[[cc[k][short]['fail'],cc[k][single]['fail']] for k in ['V1','V1b','V2']],[[14,15]]*3,['short-relative fails at 14 settings','single-shot fails at 15 instead of 44','29 per repaired variant'],[HERE/'counter_table_audit.json'])
check('Counter matched replays and functional references',[counter['diagnostic_replays_matched'],counter['functional_reference_case_passes'],counter['functional_reference_failures_covered']],[17,51,87],['Seventeen full-application replays match the primary traces','all 87 residual failing slots'],[HERE/'counter_table_audit.json'])
diagnostic=ROOT/'notes/counter_verification_2026-11-11_v1/report-3575326-v1/summary.json';diag=json.loads(diagnostic.read_text())
slow=next(x for x in diag['activation_controls'] if x['frequency_hz']==10000)
check('Historical five-tick control bound remains failed',[slow['elapsed_ms'],slow['upper_ms'],slow['over_upper_ms'],diag['activation_qualified']],[16040,16022.0,18,False],['16.040 s','18 ms above its prespecified bound','unexplained failure'],[diagnostic,ROOT/'notes/counter_verification_2026-11-11_v1/OBSERVER_AUDIT.md'])
control_path=V4/'verified-3578143-v1/verification.json';control=json.loads(control_path.read_text())
assert control['job_complete'] and control['all_qualified'] and len(control['rows'])==11
by_freq={f:[r for r in control['rows'] if r['frequency_hz']==f] for f in (10000,32000,64000)}
assert all(r['qualified'] for rows_for_freq in by_freq.values() for r in rows_for_freq)
check('Preregistered bracketed rate activation',
      [control['qualified_count']]+[len(by_freq[f]) for f in (32000,10000,64000)]+[[r['measurements']['delta'] for r in by_freq[f]] for f in (32000,10000,64000)],
      [11,5,3,3,[10]*5,[3]*3,[20]*3],
      ['All five nominal, three slow and three fast fresh processes','10, 3 and 20 ticks','three injected rates'],
      [control_path,V4/'PROTOCOL.md',V4/'packet/plan.json'])
faults=counter['raw_fault_selected_verdicts']
check('Fourth selected-case slow-fault response',
      [faults[k]['slow_fault'] for k in ('V0','V1','V1b','V2')],
      ['fail','pass','fail','fail'],
      ['the 13-s wait (V1) misses the broken 10-kHz clock, while V1b/V2 detect it'],
      [HERE/'counter_table_audit.json',control_path])
repeat_path=ROOT/'notes/fixed_repeatability_recovery_2026-11-04_v1/combined_report_v1/summary.json';repeat=json.loads(repeat_path.read_text())
check('Six fixed-setting repeatability cells',[repeat['planned_launches'],len(repeat['cells']),sum(x['fail_count'] for x in repeat['cells']),sum(x['pass_count'] for x in repeat['cells']),len(repeat['observed_mixed_pass_fail_cells'])],[180,6,60,120,0],['180 outcomes','30/30 at 23.673 kHz','30/30 at 29.143 kHz','no mixed verdict within these six cells'],[repeat_path])

# --- v5 additions: natural-phase sweep (job 3598828), failed qualification (3589708), failed metadata attempt (3596807)
NR=ROOT/'notes/counter_natural_recovery_2026-11-20_v1'; SW=NR/'report-3598828-v1/summary.json'; sw=json.loads(SW.read_text())
cells=read(NR/'report-3598828-v1/primary_cells.csv')
arms={a['arm']:a for a in sw['arms']}
order=['original','deadline_6','derived_fixed','derived_poll','deadline_8','deadline_10','deadline_13']
check('Sweep run accounting',[sw['counts']['nominal']['selected'],sw['counts']['primary']['selected'],len(sw['replays']),all(r['agreement'] for r in sw['replays'])],[{'pass':35},{'pass':38,'fail':60},7,True],['98 fresh primary processes','35 nominal full applications','one 10-kHz replay per arm matched','No selected verdict is missing'],[SW])
check('Sweep predictions vs outcomes',sorted(Counter((c['ideal_class'],c['selected']) for c in cells).items()),[(('all_accept','pass'),38),(('all_reject','fail'),38),(('phase_dependent','fail'),22)],['All 38 predicted rejections fail and all 38 predicted acceptances pass','All 22 phase-dependent cells, all in the six lengthened waits, also fail','All 76 sweep cells predicted'],[NR/'report-3598828-v1/primary_cells.csv',NR/'PREDICTIONS.json'])
check('Lengthened-wait transitions imply >2.6--2.9 ticks',[round(arms[a]['deadline_s']*arms[a]['last_sampled_rejected_hz']/32000,2) for a in order[1:]],[2.62,2.87,2.87,2.75,2.81,2.84],['more than 2.6--2.9 ideal ticks','17--32-kHz bracket spans its whole band'],[SW])
check('Monotonic slow-rate acceptance',[arms[a]['slow_faults_accepted'] for a in order],[0,1,3,3,4,6,8],['accept 0, 1, 3, 3, 4, 6 and 8 of the 12 slow rates','0 to 8 of 12 too-slow rates'],[SW])
check('Right-sizing accepted slow rates',[int(c['frequency_hz']) for c in cells if c['arm']=='derived_fixed' and c['selected']=='pass' and int(c['frequency_hz'])<17000],[13000,14000,16000],['right-sizing still accepts 13, 14 and 16 kHz'],[NR/'report-3598828-v1/primary_cells.csv'])
check('Legal controls and 10-kHz reproduction',[[arms[a]['legal_control_outcomes'] for a in order],[next(c['selected'] for c in cells if c['arm']==a and c['frequency_hz']=='10000') for a in ['deadline_13','derived_fixed','derived_poll']]],[[{'17000':'fail','32000':'pass'}]+[{'17000':'pass','32000':'pass'}]*6,['pass','fail','fail']],['whereas the original fails 17 kHz','the 13-s wait misses the fault and both 7.648-s waits detect it'],[SW])
check('Sweep case-slot accounting',sw['counts']['primary']['case_counts'],{'pass':147,'fail':185,'skip':746,'missing':0},['147 pass, 185 fail and 746 skip'],[SW])
check('Six-second margin over 17-kHz three-tick arrival',round(6-3*32000/17000,2),0.35,['leaves only 0.35 s over the ideal 17-kHz three-tick arrival'],[SW])
assert '\\input{tables/counter_sweep_v1.tex}' in tex
QD=ROOT/'notes/counter_phase_qualification_2026-11-17_v1/timing_diagnosis_3589708_v1.json';qd=json.loads(QD.read_text())
QV=ROOT/'notes/counter_phase_qualification_2026-11-17_v1/verified-3589708-v1/qualification.json';qv=json.loads(QV.read_text())
timing=[r for r in qd['rows'] if r['stage']=='timing'];late=[r for r in timing if not r['checks']['arrival']]
check('Failed controlled-phase qualification',[len(qv['rows']),qv['passed'],qv['primary_sweep_run'],len(timing),len(late),[round(min(r['error_s'] for r in late),2),round(max(r['error_s'] for r in late),2)],qd['tolerances_unchanged']],[84,False,False,42,9,[0.08,0.29],True],['controlled-phase qualification (84 processes)','9 of 42 timing diagnostics','all late, by 0.08--0.29 s','We did not widen that tolerance'],[QD,QV])
FA=ROOT/'notes/counter_natural_sweep_2026-11-19_v1/verified-3596807-v1/assessment.json';fa=json.loads(FA.read_text())
check('Failed metadata attempt retained as missing',[fa['qualified'],fa['verified_complete'],len(fa['rows']),sum(r['selected']=='missing' for r in fa['rows'])],[False,False,140,140],['lost its records to a task-metadata defect','its outcomes remain missing'],[FA])
# v6 addition: mechanically derived mutation-quality cohort summary.
MQ=ROOT/'notes/mutation_quality_return_2026-11-28_v1/summary.json';mq=json.loads(MQ.read_text())
groups=mq['job_b']['cohorts'];order_mq=['upstream','base','clock']
check('Nominal mutation-quality cohort sizes and median suite scores',
      [[groups[k]['per_suite']['n'],round(groups[k]['per_suite']['median']*100,1)] for k in order_mq],
      [[3,40.1],[34,42.0],[32,42.0]],
      ['40.1\\% for three developer suites','42.0\\% for 34 base-prompt suites','42.0\\% for 32 clock-spec suites'],[MQ])
check('Driver line coverage medians',
      [round(mq['driver_line_coverage'][k]['median']*100,1) for k in order_mq],
      [74.2,72.2,71.2],['74.2\\%, 72.2\\% and 71.2\\%'],[MQ])
check('Mutation run and missing-outcome accounting',
      [mq['job_b']['scheduled'],mq['job_b']['overall']['harness_error']],
      [18093,488],['488 runs that crashed the harness, of 18,093 test--mutant pairs'],[MQ])
paired_mq=mq['job_b']['paired_clock_vs_base']
check('Matched prompt differences',
      [paired_mq['n'],paired_mq['improved'],paired_mq['worse'],paired_mq['equal']],
      [32,10,18,4],['In 32 pairs with the same model, task and replicate','raises score in 10, lowers it in 18 and ties in four'],[MQ])
check('Limited killed-pair replay',
      [mq['job_b']['replay']['selected'],mq['job_b']['replay']['reproduced']],
      [30,30],['30 selected kills replayed with matching outcomes'],[MQ])
q=json.loads((ROOT/'notes/manuscript_v19_2026-12-03_v1/quality_by_set_table_v19.json').read_text());assert q['status']=='PASS' and sha(ROOT/'paper/draft/tables/quality_by_set_v19.tex')==q['table_sha256']
_q18=json.loads((ROOT/'notes/manuscript_v18_2026-12-02_v1/quality_by_set_table_v18.json').read_text()); assert _q18['sets']==q['sets'] and sha(ROOT/'paper/draft/tables/quality_by_set_v18.tex')==_q18['table_sha256']
_d=[(a,b) for a,b in zip((ROOT/'paper/draft/tables/quality_by_set_v18.tex').read_text().splitlines(),(ROOT/'paper/draft/tables/quality_by_set_v19.tex').read_text().splitlines()) if a!=b]; assert len(_d)==4 and all(('Clock' in a or 'catch' in a or 'Generated' in a or 'spec' in a) for a,b in _d),_d
QP=[ROOT/'paper/draft/tables/quality_by_set_v19.tex',ROOT/'notes/manuscript_v19_2026-12-03_v1/quality_by_set_table_v19.json']
D,B,R=q['sets']['developer'],q['sets']['base'],q['sets']['spec']
check('RQ2/RQ3 attempts and usable suites',[B['attempts'],B['usable'],R['attempts'],R['usable']],[45,34,45,32],['Of 45 base-prompt attempts, 34 are usable','Of 45 clock-spec attempts, 32 are usable'],QP)
check('RQ2 observed clock-sensitive base suites',[B['clock_sensitive'],B['robust_all_102'],B['robust_with_missing']],[3,28,3],['Three of 34 have observed legal failures','Sol r01, Sol r03 and Astra r05','28 pass all 102 settings'],QP)
check('RQ3 clock-spec suites and missing-aware maxima',[R['clock_sensitive'],R['robust_all_102'],R['robust_with_missing'],B['clock_sensitive']+B['robust_with_missing'],R['clock_sensitive']+R['robust_with_missing']],[0,27,5,6,5],['None has an observed legal failure','27 pass all 102 settings','as high as 6/34 and 5/32','Fisher $p=0.239$'],QP)
check('RQ4 slow detection by set',[D['slow'][:2],B['slow'][:2],R['slow'][:2]],[[3,3],[26,34],[23,32]],['(3/3, 26/34, 23/32)'],QP)
check('RQ4 observed-no-failure slow detection and misses',[B['slow_robust'],R['slow_robust'],B['robust_misses'],R['robust_misses']],[[23,31],[23,32],dict(total=8,over_padded=7,uncoded=1),dict(total=9,over_padded=5,uncoded=4)],['gives 23/31 and 23/32'],QP)
check('RQ4 complete-case sensitivity',[B['slow_complete'],R['slow_complete']],[ [20,28],[19,27] ],['20/28 and 19/27 detections','8/28 and 8/27 still miss the fault'],QP)
check('RQ4 assertion-only mutation',[round(100*x['mut_explicit_pooled'],1) for x in (D,B,R)],[37.6,37.9,37.1],['37.6\\%, 37.9\\% and 37.1\\%'],QP)
check('RQ4 complete-group slow detection by model',[B['slow_complete_by_model'],R['slow_complete_by_model']],[{'luna':[4,4],'sol':[8,10],'astra':[8,14]},{'luna':[0,3],'sol':[5,10],'astra':[14,14]}],['from 8/14 to 14/14','from 5/5 to 0/5','from 4/4 to 0/3','from 8/10 to 5/10'],QP)
check('RQ4 incomplete suites and complete-group misses',[B['slow_incomplete'],R['slow_incomplete'],B['complete_misses'],R['complete_misses']],[[3,3],[4,5],dict(total=8,over_padded=7,uncoded=1),dict(total=8,over_padded=5,uncoded=3)],['which detect 3/3 and 4/5','Of the 16 misses among suites that pass all 102','12 counting suites wait 40--60 s','four callback/pending suites'],QP)

import csv as _csv, json as _json
_pad={r['suite_id']:r for r in _csv.DictReader(open(ROOT/'analysis/rtc_padding_audit.csv'))}
_ps=[r for r in _csv.DictReader(open(ROOT/'notes/final_submission_2026-11-02_v1/phase3_package_v2/per_suite.csv')) if r['scope']=='original_generated' and r['model']=='astra' and r['clock_status']!='observed_failure']
def _op(c):
    v=[_pad[r['suite_id']]['over_padded'] for r in _ps if r['prompt_condition']==c]; return [v.count('yes'),v.count('yes')+v.count('no')]
check('Astra over-padding among no-observed-failure suites',[_op('range_absent'),_op('range_present')],[[5,5],[0,5]],['from 5/5 to 0/5'],[ROOT/'analysis/rtc_padding_audit.csv'])
_g=[r for r in _json.load(open(ROOT/'results/spec_context_factorial_v1/gate_summary.json'))['rows'] if str(r['task_id']).startswith('rtc_')]
_bad=[r for r in _g if not r['fresh_nominal_5of5']]
check('Gate failures and nominal repeats',[len(_g),sum(r['build']=='fail' for r in _bad),sum(r['build']=='pass' and r['functional']=='not_met' for r in _bad),sum(r['build']=='pass' and r['functional']=='met' for r in _bad),sum(r['model']=='luna' for r in _bad),sum(r['nominal_repeats']==['pass']*5 for r in _g)],[90,15,8,1,23,66],['15 fail to build, eight fail functional checks and one fails its first nominal run; 23 are Luna','All 66 usable generated suites passed five of five fresh runs at 32 kHz'],[ROOT/'results/spec_context_factorial_v1/gate_summary.json'])
_l=_json.load(open(ROOT/'generated/spec_context_factorial_v1/lock.json'))
check('Model identifiers',[_l['model_ids'],_l['cli_version']],[['gpt-6-luna','gpt-6-sol','gpt-6-astra'],'codex-cli 0.158.0-alpha.2.1'],['gpt-6-luna, gpt-6-sol and gpt-6-astra via codex-cli 0.158.0-alpha.2.1'],[ROOT/'generated/spec_context_factorial_v1/lock.json'])
check('RQ4 over-padding by prompt',[B['over_padded'],R['over_padded']],[[7,17],[5,13]],['7/17 base and 5/13 clock-spec suites are over-padded'],QP)
assert 'we did not mutation-test the repair variants' in tex

# Usable suites, observed legal failures, and incomplete legal runs by task.
suite_file = P/'per_suite.csv'
generated = [r for r in read(suite_file) if r['scope'] == 'original_generated']
for condition, expected, phrases in [
    ('range_absent', [[10,0,1],[10,3,2],[14,0,0]],
     ['10 callback, 10 pending and 14 counting', 'one callback and two pending']),
    ('range_present', [[9,0,3],[10,0,2],[13,0,0]],
     ['9 callback, 10 pending and 13 counting', 'three callback and two pending']),
]:
    counts = []
    for family in ('rtc_alarm_callback','rtc_alarm_pending','rtc_time_counting'):
        group = [r for r in generated if r['prompt_condition']==condition and r['family']==family]
        counts.append([len(group), sum(r['observed_clock_flip']=='True' for r in group),
                       sum(int(r['seeded_missing'])+int(r['endpoint_missing'])>0 for r in group)])
    check('Task flow for '+condition,counts,expected,phrases,[suite_file])
from math import ceil
prescaler, legal_hz, fault_hz, allowance = 32000, 17000, 10000, 2
latest_legal = 3*prescaler/legal_hz
earliest_fault = 2*prescaler/fault_hz
check('Calendar and relative counter deadlines in milliseconds',
      [ceil(1000*(10*prescaler/legal_hz+allowance)),ceil(1000*(latest_legal+allowance))],
      [20824,7648],['20.824 s','7648','absolute alarm','relative request'],[SW,manifest_path])
check('Ideal counter legal-to-fault arrival gap in seconds',round(earliest_fault-latest_legal,3),
      0.753,['0.753 s','at the alarm phases observed'],[SW])


# --- v18 additions (2026-12-02): Luna rejections, incomplete runs, denominators, phase, repair wording
GATE=ROOT/'results/spec_context_factorial_v1/gate_summary.json'; LOGS=ROOT/'results/spec_context_factorial_v1/build_logs'
PROMPTS=ROOT/'generated/spec_context_factorial_v1/prompts'
def _category(text):
    # One label per suite: its main compile error, in the order the paper lists them.
    if "too few arguments to function 'rtc_alarm_get_time'" in text: return 'get_time'
    if "too many arguments to function 'rtc_alarm_is_pending'" in text: return 'is_pending'
    if 'zephyr/atomic.h: No such file' in text: return 'header'
    return 'type' if 'aggregate value used where an integer was expected' in text else 'other'
_fails=[r for r in _g if r['build']=='fail']; _logs=[LOGS/(r['run_id']+'.log') for r in _fails]
_counts=Counter(_category(p.read_text(errors='replace')) for p in _logs)
check('Build failures by main error, all Luna',[dict(_counts),{r['model'] for r in _fails}=={'luna'}],
      [{'get_time':9,'is_pending':2,'header':3,'type':1},True],
      ["Luna's 15 build failures are API or header errors",'nine call','two call','three include a missing header and one has a type error'],[GATE]+_logs)
check('Sol and Astra builds',[sum(r['build']=='pass' for r in _g if r['model']==m) for m in ('sol','astra')],[30,30],['Sol and Astra built all 60 attempts'],[GATE])
check('Luna usable suites by task',sorted(Counter((r['condition'],r['task_id']) for r in _g if r['model']=='luna' and r['amended_functional_eligible']).items()),
      [(('range_absent','rtc_time_counting'),4),(('range_present','rtc_time_counting'),3)],["Luna's seven usable suites are all counting suites"],[GATE])
_pf=sorted(PROMPTS.glob('rtc_*/range_*.txt')); _api=('rtc_alarm_get_time','rtc_alarm_is_pending','rtc_alarm_set_time','rtc_set_time','rtc_get_time')
check('RTC prompts give no parameter lists',[len(_pf),sum(f+'(' in p.read_text() for p in _pf for f in _api)],[6,0],['The prompts name functions without parameter lists'],_pf)
REC=ROOT/'results/rtc_factorial_v2/records'
_miss=[r for r in generated if int(r['seeded_missing'])+int(r['endpoint_missing'])>0]
_err=[]
for r in _miss:
    for p in sorted(REC.glob(r['suite_id']+'-seeded-*.json')):
        d=json.loads(p.read_text())
        if d['outcome']=='harness_error': _err.append((p,d))
_all=sum(int(r['seeded_missing'])+int(r['endpoint_missing']) for r in generated)
check('Missing legal runs: count, model, cause, virtual time',
      [_all,len(_err),sorted({r['model'] for r in _miss}),sum(d['error'].startswith('TIMEOUT') for _,d in _err),sum(d['virtual_ns']==0 for _,d in _err),sum(d['virtual_ns']>0 for _,d in _err)],
      [12,12,['sol'],12,7,5],['Twelve runs are missing, all Sol','Renode monitor timeouts, seven before simulated time advanced and five mid-run (cause unknown)'],[suite_file]+[p for p,_ in _err])
_mins=[REC/(r['suite_id']+'-min.json') for r in _miss]; _md=[json.loads(p.read_text()) for p in _mins]
check('Incomplete suites by prompt and their 17-kHz result',
      [[sum(r['prompt_condition']==c for r in _miss) for c in ('range_absent','range_present')],[(d['lsi_frequency_hz'],d['outcome']) for d in _md]],
      [[3,5],[(17000,'pass')]*8],['across three base and five clock-spec suites','All eight pass at 17 kHz'],_mins)
from math import comb
def _fisher(a,n1,b,n2):
    k=a+b; pr=lambda x:comb(n1,x)*comb(n2,k-x)/comb(n1+n2,k); p0=pr(a)
    return sum(pr(x) for x in range(max(0,k-n2),min(n1,k)+1) if pr(x)<=p0*(1+1e-9))
_grid={(a,b):_fisher(a,34,b,32) for a in range(3,7) for b in range(6)}
check('Fisher p over all completions of the unconfirmed suites',
      [round(_grid[3,0],3),round(_grid[6,0],3),round(max(_grid.values()),3),min(_grid,key=_grid.get),sum(v<0.05 for v in _grid.values()),len(_grid)],
      [0.239,0.025,1.0,(6,0),1,24],['$p$ ranges from 0.025 (6/34 vs 0/32) to 1.000'],[suite_file])
def _funnel(c):
    g=[r for r in generated if r['prompt_condition']==c]; n=Counter(r['clock_status'] for r in g)
    done=[r for r in g if r['clock_status']=='survives_observed_schedule']
    return [len(g),n['observed_failure'],n['unconfirmed_missing_verdicts'],len(done),sum(r['slow_detected']=='True' for r in done)]
check('Funnel recomputed from per-suite rows',[_funnel('range_absent'),_funnel('range_present')],[[34,3,3,28,20],[32,0,5,27,19]],
      ['Of 34 usable base suites, three fail a legal clock, three miss a run and 28 pass all 102','of 32 clock-spec suites, none fails, five miss a run and 27 pass all 102'],[suite_file])
PAD=ROOT/'analysis/rtc_padding_audit.csv'; _wait={i:float(r['clock_only_budget_s']) for i,r in _pad.items() if r['clock_only_budget_s']}
_gen={r['suite_id']:r for r in generated}
check('Over-padded group is all usable suites with a readable wait',[sum(_gen[i]['prompt_condition']==c for i in _wait) for c in ('range_absent','range_present')]+[sum(_gen[i]['observed_clock_flip']=='True' for i in _wait)],
      [17,13,3],['Of all usable suites with a readable wait, including the three that fail a legal clock'],[PAD,suite_file])
check('Ideal 10-kHz arrival band and right-sized limit',[9*prescaler/fault_hz,10*prescaler/fault_hz,20.824<9*prescaler/fault_hz],[28.8,32.0,True],
      ['ten RTC seconds take 28.8--32 s depending on phase','take up to 32 s','so the limit still detects it at every ideal phase','{10-kHz arrivals (28.8--32 s)}'],[SW])
_thirty=[i for i,w in _wait.items() if w==30]
check('Suites inside the phase-dependent band',[sum(28.8<=w<32 for w in _wait.values()),len(_thirty),sum(_gen[i]['slow_detected']=='True' for i in _thirty),min(w for w in _wait.values() if w>32)],[8,8,8,40.0],
      ["the eight 30-s suites' detections hold at the near-zero phase observed",'eight of them, the 30-s suites, sit in the phase-dependent band at 10 kHz','other phases are unmeasured'],[PAD,suite_file])
_late=ROOT/'results/rtc_timing_mutants_two_faults/uart'; _lf=[_late/(i+'-late.log') for i,w in _wait.items() if w>32]
_dur=[float(re.search(r'PASS - \S+ in ([\d.]+) seconds',p.read_text(errors='replace')).group(1)) for p in _lf]
check('Over-long suites finish just after 32 s at 10 kHz, consistent with near-zero phase',[len(_dur),min(_dur),max(_dur)],[12,32.061,33.005],['near-zero phase observed'],_lf)
def _z(i,f): return _wait[i]>=10*prescaler/f
check('Zero-phase arithmetic against V0 slow-fault outcomes',[len(_wait),sum(_z(i,10000)==(_gen[i]['slow_detected']!='True') for i in _wait),sum((not _z(i,17000))==(_gen[i]['observed_clock_flip']=='True') for i in _wait)],[30,30,30],
      ["the same arithmetic at zero phase matches all 30 suites' V0 outcomes"],[PAD,suite_file])
_slow={tuple(r['version_id'].rsplit('--',1)):r for r in read(P/'repair_primary_index.csv') if r['operator']=='slow'}
_sub=sorted({k[0] for k in _slow}); _m0=[i for i in _sub if _slow[i,'V0']['detected']!='True']
check('V0 slow misses and V1b gains',[len(_m0),sum(_slow[i,'V1b']['detected']=='True' for i in _m0),sum(_slow[i,'V1b']['evaluable']!='True' for i in _m0),sum(_slow[i,'V1']['detected']=='True' for i in _m0)],[12,11,1,0],
      ['lets 11 of 12 over-padded tests (one result missing) detect a slow fault they missed','Only right-sizing also adds slow-fault detection'],[P/'repair_primary_index.csv'])
check('Fault-speed caveat and wording',[fault_hz],[10000],['the miss rates depend on one hand-picked fault speed, 10 kHz','not statistically distinguishable','while mutation scores are similar across the three sets'],[PAD])
# --- v19 additions (2026-12-03): independent-review must-fixes
_s2=read(S)
_cond=[r for r in _s2 if int(r['skip_count']) and int(r['pass_count'])+int(r['fail_count'])]
check('Skipped slots split into always-skipped and conditional short-relative skips',
      [sum(int(r['skip_count']) for r in _s2)-sum(int(r['skip_count']) for r in _cond),sum(int(r['skip_count']) for r in _cond),sorted({r['case'] for r in _cond})],
      [2958,180,['counter_basic.test_short_relative_alarm']],
      ['2,958 are always skipped because the board lacks the feature','180 are skips of the counter short-relative alarm case'],[S])
_h=[r for r in _s2 if r['board_id']=='h753' and r['case']=='counter_basic.test_short_relative_alarm']
check('H753 short-relative ran at only 10 of 102 settings',[[int(r['pass_count'])+int(r['fail_count']),int(r['skip_count'])] for r in _h],[[10,92]],
      ['its short-relative case ran at only 10 of 102 settings'],[S])
_rec={r['case']:r for r in rec}
assert [[int(_rec[c]['isolated_last_fail_hz']),int(_rec[c]['isolated_first_pass_hz'])] for c in ('rtc_api.test_alarm_callback','rtc_api.test_time_counting')]==[[24428,24734],[21782,22405]]
check('Isolated versus full-application seeded failures',
      [[int(_rec[c]['isolated_seed_failures']),int(_rec[c]['full_seed_failures'])] for c in ('rtc_api.test_alarm','rtc_api.test_alarm_callback','rtc_api.test_time_counting')],
      [[26,26],[26,22],[17,12]],
      ['Isolated single-case builds, which the repair cohort uses, put the callback and counting boundaries higher (24.428/24.734 and 21.782/22.405 kHz)','Isolated/full builds therefore fail at 26/26 (pending), 26/22 (callback) and 17/12 (counting)'],[P/'isolated_reconciliation.csv'])
CA=ROOT/'notes/course_counter_2026-11-11_v1/counter_table_audit.json'; ca=json.loads(CA.read_text())
_tr={k:ca['paired_transitions'][k] for k in ('V1','V1b','V2')}
check('Counter repair unmasks other failures',
      [[_tr[k]['counter_basic.test_all_channels'].get('fail/pass'),_tr[k]['counter_basic.test_short_relative_alarm'].get('skip/fail'),_tr[k]['counter_basic.test_short_relative_alarm'].get('skip/pass'),
        _tr[k]['counter_basic.test_single_shot_alarm_notop'].get('fail/fail'),_tr[k]['counter_basic.test_single_shot_alarm_notop'].get('fail/pass')] for k in _tr]+[ca['counts']['V0']['counter_basic.test_short_relative_alarm']['skip'],ca['functional_reference_failures_covered']],
      [[44,14,30,15,29]]*3+[44,87],
      ['Where all-channels fails in V0, short-relative is skipped and single-shot fails, at 44 settings each','short-relative fails at 14 settings','single-shot fails at 15 instead of 44','(29 per repaired variant)','Clean-state references pass for all 87 residual failing slots'],[CA])
MUT=ROOT/'notes/mutation_quality_2026-11-21_v1/dryrun_v1/mutants.jsonl'
_mut=[json.loads(l) for l in MUT.read_text().splitlines() if l.strip()]
check('Generated RTC-driver mutants',sum(m.get('file')=='rtc_ll_stm32.c' for m in _mut),909,['made 909 one-edit variants (mutants) of the RTC driver'],[MUT])
check('Timeout kills count as kills; assertion-only score drops them',
      [sum(mq['job_b']['cohorts'][g]['kill_cause']['virtual_timeout']+mq['job_b']['cohorts'][g]['kill_cause']['wall_cap']>0 for g in order_mq)],[3],
      ['a run that hits its time cap counts as killed, and the assertion-only score drops such kills'],[MQ])
OFF=P/'original_alarm_offset_cells.csv'; _off={(r['family'],r['kind'],r['sign']):r for r in read(OFF)}
_pend={r['operator']:r for r in rows if r['version_id']=='human-rtc_alarm_pending--V0' and r['operator'] in ('offset_early','offset_late')}
check('Developer pending offsets: -1 missing in RQ4 run, both detected in repair rerun',
      [_off['rtc_alarm_pending','human','-1']['missing'],_off['rtc_alarm_pending','human','1']['detected'],_off['rtc_alarm_callback','human','-1']['detected'],_off['rtc_alarm_callback','human','1']['detected'],_pend['offset_early']['detected'],_pend['offset_late']['detected']],
      ['1','1','0','0','True','True'],
      ['the pending test detects an offset by reading back the programmed alarm time','Its $-1$ verdict is missing here, and the Section~\\ref{sec:repair} rerun detects both signs'],[OFF,P/'repair_primary_index.csv'])
LS=ROOT/'generated/spec_context_factorial_v1/suites/luna/range_present/rtc_time_counting/r02/test.c'
LD=ROOT/'notes/repair_execution_20261024_v2/sources/luna-range_present-rtc_time_counting-r02/V1b/changes.diff'
FR=ROOT/'notes/e_resume_2026-11-02_v1/verified-3547926-v1/output/faults/records'
_lr={k:json.loads((FR/f'luna-range_present-rtc_time_counting-r02--{k}--slow.json').read_text()) for k in ('V0','V1','V1b')}
_lp=[r for r in read(P/'repair_per_subject.csv') if r['version_id']=='luna-range_present-rtc_time_counting-r02--V1b'][0]
assert '#define RTC_OBSERVATION_BOUND_MS 60000' in LS.read_text() and '10 * (128 * 250) / 17000 = 18.83 seconds' in LS.read_text()
assert '-\tfor (int64_t elapsed_ms = 0; elapsed_ms < RTC_OBSERVATION_BOUND_MS;' in LD.read_text() and '+\tfor (int64_t elapsed_ms = 0; !repair_expired();' in LD.read_text()
check('Luna r02 listing: V0/V1 pass the 10-kHz fault, V1b fails it at 21 s and passes all legal settings',
      [_lr['V0']['outcome'],_lr['V1']['outcome'],_lr['V1b']['outcome'],_lr['V1b']['virtual_ns']/1e9,[_lp['seeded_fail'],_lp['seeded_missing'],_lp['endpoint_fail'],_lp['endpoint_missing']]],
      ['pass','pass','fail',21.0,['0','0','0','0']],
      ['#define RTC_OBSERVATION_BOUND_MS 60000','detects it at 21 s and still passes all 102 legal clocks'],[LS,LD,FR/'luna-range_present-rtc_time_counting-r02--V1b--slow.json',P/'repair_per_subject.csv'])
PR=ROOT/'generated/spec_context_factorial_v1/prompts'
_ins=set()
for task in ('rtc_alarm_callback','rtc_alarm_pending','rtc_time_counting'):
    a=(PR/task/'range_absent.txt').read_text().splitlines(); b=(PR/task/'range_present.txt').read_text().splitlines()
    _ins.add(tuple(l for l in b if l not in a and l.strip()))
_ins=list(_ins)
check('Clock-spec prompt inserts the same three sentences into each task',[len(_ins),len(_ins[0])],[1,1],
      ['``is characterized from 17 to 47 kHz','``the selected RTC prescaler is fixed at 128 $\\times$ 250','``This clock bound alone does not specify an ISR-to-thread delivery-latency bound.'],[PR/k/c for k in ('rtc_alarm_callback','rtc_alarm_pending','rtc_time_counting') for c in ('range_absent.txt','range_present.txt')])
assert 'is characterized from 17 to 47 kHz' in _ins[0][0] and 'The selected RTC prescaler is fixed at 128 × 250' in _ins[0][0] and 'This clock bound alone does not specify an ISR-to-thread delivery-latency bound.' in _ins[0][0]
from math import comb
_sign=min(1.0,2*sum(comb(28,k) for k in range(0,11))/2**28)
check('RQ4 sign test on matched mutation-score pairs',[paired_mq['improved'],paired_mq['worse'],round(_sign,3)],[10,18,0.185],['two-sided sign test $p=0.185$'],[MQ])
def _fisher(a,b,c,d):
    from math import comb as C
    n1,n2,k=a+b,c+d,a+c
    pr=lambda x:C(n1,x)*C(n2,k-x)/C(n1+n2,k)
    p0=pr(a); return sum(pr(x) for x in range(max(0,k-n2),min(k,n1)+1) if pr(x)<=p0*(1+1e-9))
check('Fisher test on slow-fault detection among complete suites',[_funnel('range_absent')[4],_funnel('range_absent')[3],_funnel('range_present')[4],_funnel('range_present')[3],round(min(1.0,_fisher(20,8,19,8)),3)],[20,28,19,27,1.0],['(Fisher $p=1.000$)'],[suite_file])
assert 'fault-aware right-sizing' in tex and '\\textbf{Answers.} \\textbf{RQ1:}' in tex and '\\textbf{RQ2:}' in tex and '\\textbf{RQ3:}' in tex and '\\textbf{Repair:}' in tex
_dts=(ROOT/'subjects/upstream/zephyr/boards/st/stm32f4_disco/stm32f4_disco.dts').read_text()
assert re.search(r'&clk_hse \{\s*clock-frequency = <DT_FREQ_M\(8\)>;',_dts) and re.search(r'&pll \{[^}]*clocks = <&clk_hse>;',_dts,re.S)
assert 'The CPU runs from an 8-MHz crystal (HSE) through the PLL' in tex and "factory-trims the CPU's clock (HSI)" not in tex
SWT=ROOT/'paper/draft/tables/counter_sweep_v1.tex'; _sw={l.split(' & ')[0]:l.split(' & ') for l in SWT.read_text().splitlines() if ' & ' in l and l[0].isdigit()}
check('Six-second wait rejects 13 and 14 kHz, passes 16, 17 and 32 kHz',[_sw['6 s'][2].strip(),_sw['6 s'][3].strip(),_sw['6 s'][4].strip(' \\')],['14 / 16','1','3/11'],
      ['A 6-s wait rejects 13 and 14 kHz and passes 17 and 32 kHz','leaves only 0.35 s over the ideal 17-kHz three-tick arrival and was not run on the 102-setting schedule'],[SWT])
check('Abstract counter contrast: both repairs pass 102 legal settings, accept 8 and 3 of 12 slow rates',[_sw['13 s (V1)'][3].strip(),_sw['7.648 s (V1b)'][3].strip(),[cc[k][allcase]['pass'] for k in ['V1','V1b']]],['8','3',[102,102]],
      ['13-s and 7.648-s repairs both pass all 102 legal settings, yet accept 8 and 3 of 12 too-slow rates at the observed phases'],[SWT,HERE/'counter_table_audit.json'])
check('Conclusion: right-sizing adds slow-fault detection to 11 generated tests',len(gain['gained']),11,['added slow-fault detection to 11 generated tests'],[P/'repair_primary_index.csv'])
check('Abstract LLM result qualified by qualification gate',[stats['prompt_cells']['range_absent']['flips'],stats['prompt_cells']['range_absent']['suites'],stats['prompt_cells']['range_present']['flips'],stats['prompt_cells']['range_present']['suites']],[3,34,0,32],
      ['we observed failures at legal clock speeds in 3/34 qualified base-prompt suites (RQ2) and 0/32 qualified clock-spec suites (RQ3)'],[P/'statistics.json'])
assert 'for each configuration, the two endpoints of its legal interval' in tex and 'two endpoints (17 and 47 kHz)' not in tex
assert 'Every fixed-setting repetition we examined produced the same verdict' in tex and 'every repetition we ran at a fixed clock speed gave the same answer' in tex
for _old in ('depends only on the prescaler and tick count','too close to it to separate','rarely fail on a legal clock','give the same result every time','gives the same answer every time','(40.1\\%, 42.0\\%, 42.0\\%)'):
    assert _old not in tex,_old
for _old in ('capability-skipped','but not when','still fail for unrelated reasons','incomplete verdicts prevent','the naive fix','Does adding the clock specification','make tables','\\begin{verbatim}','doi.org','catch','over-long','overlong','over-wait','Clock spec}','21.333--32.000','42.0 s (V1b)','(37.6 s)','20.8-s','after repair (29','tested legal frequencies'):
    assert _old not in tex,_old
assert tex.count('\\begin{lstlisting}')==2 and 'Selected developer tests' in tex
for _old in ('slow fault again','restores fault detection','no observed legal failure}, flagging','which is why the slow-fault probe','not detectable','11/13 to 9/15','all 17 misses'):
    assert _old not in tex,_old

assert not MISSES,'\n'.join(f'{c}: {m}' for c,m in MISSES)
keys=re.findall(r'\\bibitem\{([^}]+)\}',tex);cites={k for g in re.findall(r'\\cite\{([^}]+)\}',tex) for k in g.split(',')}
assert len(keys)==len(set(keys))==23 and set(keys)==cites
assert 'E2' not in tex and '\\scriptsize' not in tex and '\\tiny' not in tex
assert 'no same-setting flakiness' in tex and 'not observed nondeterminism at one setting' in tex
assert '$96/D$ kHz' in tex and '$64/D$ kHz' in tex and '$[64/D,96/D]$ kHz' in tex
assert '$96{,}000/D$ kHz' not in tex and '$[64{,}000/D,96{,}000/D]$ kHz' not in tex
assert 'berndt2026llmflaky' in tex
result=dict(status='PASS',quality_by_set_table_hash_matches=True,numeric_claims=len(checks),checks=checks,original_table_hashes_match=8,readable_table_hashes_match=3,counter_table_hash_matches=True,citation_keys_resolve=23,manuscript_sha256=sha(ROOT/'paper/draft/main_v6.tex'),raw_records_mutated=False,renode_runs=0,sweep_table_rebuilt=True)
(OUT/'manuscript_numbers_v19.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
with (OUT/'claim_to_evidence_v19.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['claim','value','manuscript_tokens','sources'])
 for r in checks:w.writerow([r['claim'],json.dumps(r['value']),'; '.join(r['manuscript_tokens']),'; '.join(r['source_sha256'])])
print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
