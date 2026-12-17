import base64,collections,gzip,hashlib,json,sys
from pathlib import Path
V1=Path('/data/heptatorch-26f138-rankn-f64math2449-v1');V2=Path('/data/heptatorch-26f138-rankn-f64math2449-v2')
V3=Path('/data/heptatorch-26f138-rankn-f64math2449-replay-v3')
OUT=Path('/data/heptatorch-26f138-rankn-f64math2449-complete-export-v1');OUT.mkdir(exist_ok=False)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
paths={
 'native-v1-original-failure':V1/'execution-v1/native/report.json',
 'pipeline-v1-original-failure':V1/'execution-v1/report.json',
 'native-v2-complete':V2/'execution-v2/native/report.json',
 'pipeline-v2-original-open':V2/'execution-v2/report.json',
 'pure-v2-original-failure':V2/'execution-v2/pure/report.json',
 'actual-reference-v2':V2/'reference-v1/reference/report.json',
 'reference-suite-v2':V2/'reference-v1/report.json',
 'pure-v3-complete':V3/'pure-v1/report.json',
 'pure-v3-pipeline':V3/'report.json',
 'pure-v3-negative-controls':V3/'source-preflight.json',
}
raws={name:path.read_bytes() for name,path in paths.items()};reports={name:json.loads(raw) for name,raw in raws.items()}
n=reports['native-v2-complete'];pure=reports['pure-v3-complete'];ref=reports['actual-reference-v2'];suite=reports['reference-suite-v2']
assert n['status']=='PASS_COMPLETE_RANKN_F64_MATH285' and n['cases']==n['admitted_cases']==len(n['results'])==285 and not n['failures']
assert n['operations']==1995 and n['new_math_calls']==1140 and n['legacy_calls']==855 and n['constructor_boundaries']==[]
assert n['source_sha256']=='76a718ad65646b20dc175be2cc4d06cfb8ad72046e9493123446ccb61499e211'
assert n['native_sha256']=='e31b4c73f980315ad342a4a531d3c403f2c3e5d755dae843b2e315216a015697'
assert pure['status']=='PASS_COMPLETE_RANKN_F64_MATH285_AND_ALL_INITIAL_OWNER_PHYSICAL_REPLAY' and pure['admitted_numerical_qualified'] is True
assert pure['counts']==n['counts']==dict(frames=3911,owner_observations=11741,rollback_bytes=204814032,readonly_bytes=0)
assert pure['original_report']==identity(raws['native-v2-complete']) and pure['original_native_status']==n['status'] and not pure['failures']
assert pure['operations']==1995 and pure['constructor_boundaries']==[] and pure['complete_files_read']==10385
assert len(pure['initialization_owner_admission']['observations'])==351
assert n['all_inputs_unchanged'] and pure['all_inputs_unchanged'] and suite['private_before_after_equal'] and suite['all_inputs_unchanged']
assert suite['reference_report']==n['reference_report']==identity(raws['actual-reference-v2'])
assert ref['cases']==len(ref['rows'])==285 and not ref['failures'] and ref['rng_unchanged']
assert len(reports['pure-v3-negative-controls']['negative'])==8 and all(x['status']=='REJECTED' for x in reports['pure-v3-negative-controls']['negative'])
assert reports['native-v1-original-failure']['status']=='FAIL' and reports['native-v1-original-failure']['failures']==['case-0282','case-0283','case-0284']
assert reports['pipeline-v1-original-failure']['status']=='OPEN_INCOMPLETE_NATIVE'
assert reports['pipeline-v2-original-open']['status']=='OPEN_WITH_ORIGINAL_FAILURES' and reports['pure-v2-original-failure']['status']=='FAIL'
math={}
for action in (1,2,3,12,13,14,15):
 values=[next(c for c in row['result']['numerical'] if c['action']==action) for row in n['results']]
 assert len(values)==285 and all(c['accepted'] for c in values)
 entry=dict(calls=len(values),elements=sum(c['elements'] for c in values),failures=sum(len(c['mismatches']) for c in values))
 if action>=12:
  for name in ('ulp_histogram','bitwise_histogram','reason_histogram'):
   counts=collections.Counter()
   for c in values:counts.update(c[name])
   entry[name]=dict(counts)
  for name in ('NaN_sign_differences','NaN_payload_differences','NaN_quiet_bit_differences'):entry[name]=sum(c[name] for c in values)
 else:entry['legacy_bitwise_exact']=True
 math[str(action)]=entry
exports=[]
for name,path in paths.items():
 raw=raws[name];assert path.read_bytes()==raw;compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 assert gzip.decompress(compressed)==raw
 filename=name+'.json.gz.base64';encoded=base64.b64encode(compressed)+b'\n';(OUT/filename).write_bytes(encoded)
 exports.append(dict(name=name,filename=filename,source_path=str(path),original=identity(raw),compressed=identity(compressed),transport=identity(encoded),original_status=reports[name].get('status')))
for name,path in paths.items():assert path.read_bytes()==raws[name]
index=dict(schema='heptatorch.rankn-f64math2449.complete-qualification-export.v1',status='PASS_COMPLETE_ALL285_REFERENCE_NATIVE_AND_PHYSICAL_REPLAY',
 source_sha256=n['source_sha256'],native_sha256=n['native_sha256'],cases=285,operations=1995,new_math_calls=1140,legacy_calls=855,
 baseline_ranks=65,baseline_refusals=260,controls=n['controls']['result'],counts=n['counts'],mathematical=math,
 comparison_contract=n['comparison_contract'],complete_files_read=pure['complete_files_read'],complete_file_bytes=pure['complete_file_bytes'],
 complete_Owner_observation_bytes=pure['complete_Owner_observation_bytes'],unique_complete_Owners=pure['unique_complete_Owners'],unique_complete_raw_blocks=pure['unique_complete_raw_blocks'],
 actual_private_environment=suite['private_environment'],complete_private_before_after_equal=True,
 initialization_Owner_sessions=351,initialization_negative_controls=reports['pure-v3-negative-controls']['negative'],
 original_v1_failure_preserved=True,original_v2_reader_failure_preserved=True,original_pipeline_reports_preserved=True,
 complete_reports=exports,raw_native_evidence_path=str(V2/'execution-v2/native'),raw_original_failed_evidence_path=str(V1/'execution-v1/native'),
 noAD_only=True,full_pytorch_rewrite_complete=False,whole_raw_evidence_Library_archive_complete=False)
dump(OUT/'qualification-index.json',index)
print(json.dumps({k:index[k] for k in ('status','cases','operations','counts','complete_files_read','complete_Owner_observation_bytes','unique_complete_Owners','unique_complete_raw_blocks')}),flush=True)
print(json.dumps(dict(exports=[dict(name=r['name'],original_bytes=r['original']['bytes'],encoded_bytes=r['transport']['bytes']) for r in exports])),flush=True)
