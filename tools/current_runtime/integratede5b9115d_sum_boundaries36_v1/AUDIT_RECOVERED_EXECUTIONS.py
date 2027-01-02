#!/usr/bin/env python3
"""Independently bind recovered complete raw frames to all six unchanged reports."""
import importlib.util,json
from pathlib import Path
S=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-sum-boundary-v1')
R=Path('/tmp/heptatorch-sum36-recovered-prefix-v1/complete-members')
def module(name,file):
 sp=importlib.util.spec_from_file_location(name,S/file);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 C=module('sum_c','SUM_COMMON.py');P=module('sum_p','PROC_EXIT_NATIVE_HELPERS.v2.py');W=module('sum_w','CHECK_SUM_BOUNDARY.py');proof=json.loads((S/'SURVIVING_PREFIX_READBACK.json').read_bytes());members={x['member']:x for x in proof['rows']};assert len(members)==350
 for name,w in members.items():assert C.pin((R/name).read_bytes())=={k:w[k]for k in ('bytes','sha256','git_blob_sha')}
 plan=json.loads((S/'PLAN36.json').read_bytes());rows=[];frames=audits=fields=0;diffs=[];natives=passed=0
 for cohort,n in (('short',20),('layout',12),('long',4)):
  reports={}
  for role in ('reference','native'):
   key=role+'-'+cohort+'-v1';root=R/'executions'/key;raw=(S/key/'REPORT.json').read_bytes();assert raw==(root/'persistent-REPORT.json').read_bytes()==(root/'result/REPORT.json').read_bytes();j=json.loads(raw);reports[role]=j
   traw=(S/key/'process/TERMINAL.json').read_bytes();assert traw==(root/'process/TERMINAL.json').read_bytes();term=json.loads(traw);qraw=(S/(key+'.REQUEST.json')).read_bytes();assert qraw==(root/'original-request.json').read_bytes()
   assert j['completed_cases']==n and j['completed_stages']==3*n and term['completed_cases']==n and term['completed_stages']==3*n and term['stdout_EOF']is True and term['stderr_EOF']is True and term['cleanup_complete']is True
   expected=not(role=='native'and cohort=='layout');assert term['exit_code']==(0 if expected else 1)and j['passed_cases']==(n if expected else 10)
   for case in j['cases']:
    cr=json.loads((root/'result'/('case-%02d.RESULT.json'%case['case'])).read_bytes());assert C.enc(cr)==C.enc(case);assert case['spec']==next(x for x in plan['cases']if x['case']==case['case']);assert len(case['stages'])==3
    if role=='native':
     path=root/'result'/('case-%02d'%case['case']);actual={p.name:C.pin(p.read_bytes())for p in path.iterdir()if p.is_file()};assert actual==case['complete_saved_files'];w=W.audit_wire(C,P,path,case,case['spec']);assert C.enc(w)==C.enc(case['wire']);frames+=w['frames'];audits+=len(w['actual_public53']);natives+=1;passed+=case['status']=='PASS_COMPLETE_NATIVE_CASE'
   rows.append(dict(identity=key,report=C.pin(raw),terminal=C.pin(traw),request=C.pin(qraw),status=j['status'],complete_cases=n,complete_stages=3*n,original_execution_exit_code=term['exit_code'],actual_CPU_seconds=term['actual_child_CPU_seconds'],actual_wall_seconds=term['elapsed_seconds']))
  for a,e in zip(reports['native']['cases'],reports['reference']['cases']):
   assert a['case']==e['case']and a['spec']==e['spec']
   for va,ve,c in zip(a['stages'],e['stages'],a['comparisons']):
    d=C.differences(va,ve);assert d==c['differences'];fields+=1
    if d:diffs.append(dict(case=a['case'],label=va['label'],differences=d))
   assert len(a['stages'])==len(e['stages'])==len(a['comparisons'])==3
 assert natives==36 and passed==34 and fields==108 and frames==3572 and audits==108 and sum(len(x['differences'])for x in diffs)==5
 report=dict(schema='heptatorch.D5.sum36.complete-execution-prefix-join.v1',status='PASS_ALL_SIX_REPORTS_AND_ALL36_RAW_STREAMS_RECOVERED_EXACT',prefix_proof=C.pin((S/'SURVIVING_PREFIX_READBACK.json').read_bytes()),complete_prefix_members=350,complete_prefix_bytes=proof['complete_member_bytes'],executions=rows,native_cases=36,native_complete_PASS=34,native_complete_FAIL=2,complete_observation_stages=108,complete_raw_frames=frames,actual_successful_public53=audits,raw_streams_and_per_case_result_files_complete=True,all_report_copies_equal=True,all_raw_protocol_and_whole_transport_replayed_readonly=True,all_original_differences_recomputed_equal=True,differences=diffs,original_full_ZIP_and_missing_input_suffix_not_recovered=True,missing_suffix_starts=proof['incomplete_next_member'],old_physical_identities_not_inherited=True,no_Torch_native_or_VM_execution=True)
 C.put(S/'RECOVERED_EXECUTIONS_JOIN.json',C.enc(report));print(json.dumps({k:report[k]for k in ('status','native_cases','native_complete_PASS','native_complete_FAIL','complete_observation_stages','complete_raw_frames','actual_successful_public53')}))
if __name__=='__main__':main()
