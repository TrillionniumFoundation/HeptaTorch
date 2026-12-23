#!/usr/bin/env python3
import base64,gzip,hashlib,json,time
from pathlib import Path
R=Path(__file__).resolve().parent.parent
D=R/'build/full-v25-error-grad-r2-public/legacy2130'
O=R/'build/full-v25r2-public-legacy-postcheck.json'
IMAGE='5d75eeff6dd88fabc25b2bf68b72024a59e852f9c170494721a95122543f2592'
def read(p):return json.loads(p.read_bytes())
def pin(p,e=None):
 b=p.read_bytes();v={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 if e:
  assert v['bytes']==e['bytes'] and v['sha256']==e['sha256'],str(p)
  if 'physical' in e:
   s=p.stat();assert {k:str(getattr(s,k)) for k in e['physical']}==e['physical'],str(p)
 return v
start=time.monotonic();d=read(D/'report.json')
assert d['status']=='PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_42_UNIT_BINDING'
assert d['original_numerical_cases']==2130 and d['declared_protocol_cases']==14 and d['numerical_fields']==358756
assert d['native_sessions']==2134 and d['complete_saved_frame_replay_for_cases']==2114 and len(d['phases'])==23
assert d['actual_elf_external_calls']==32087 and d['remaining_external_call_capacity']==681
assert not d['original_expected_fields_dropped'] and d['float_tolerance'] is None and not d['NaN_or_signed_zero_normalization']
for k in ['original_execution_suffix_whole_inverse','all_input_product_bytes_and_nine_fields_unchanged','all_accepted_result_bytes_nine_fields_membership_unchanged','all_actual_phase_requests_terminals_and_streams_unchanged']:assert d[k] is True
assert d['products']['image']['sha256']==IMAGE
assert d['products']['runtime']['sha256']=='243b65c551def304e8de563097a2d5dea13277b2bca1b0dcad0b8a878cd76d41'
assert d['products']['manifest']['sha256']=='7222bb986820e8725852a586e9ca35d3d71536c2d6c4f83515b47d243df73721'
ci=R/'tools/current_runtime/rankn_f64_complex_joint_r41_v1/frontend-after-index.json'
assert pin(ci)['sha256']=='749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813'
assert d['modules']==read(ci) and len(d['modules'])==13
before,after=read(D/'inputs-before.json'),read(D/'inputs-after.json')
assert before==after
products=read(D/'accepted-products-after.json')
for group in [after,products]:
 for n,e in group.items():assert len(e['physical'])==9;pin(Path(n),e)
trees=read(D/'accepted-result-trees.json')
for n,e in trees.items():
 p=Path(n);assert sorted(str(q.relative_to(p)) for q in p.rglob('*') if q.is_file())==e,n

for p in d['phases']:
 assert p['started'] and p['exit_code']==0 and p['process_exited'] and p['stream_files_closed']
 assert not p['interrupted'] and not p['timed_out'];s=p['supervision']
 assert s['status']=='PASS' and s['exit_code']==0 and s['all_owned_children_reaped']
 assert s['all_child_stream_descriptors_closed'] and s['cleanup_complete'] and s['receipt_pipe_eof']
 assert not s['remaining'] and not s['errors']
s=d['process_supervisor']
assert s['selection']=='native' and s['executed_supervisor_source_is_original_bytes'] is True
assert s['original_source']=={'bytes':29904,'sha256':'6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39'}
assert not(D/'supervisor-adapter-controls').exists()
ts=sorted(D.rglob('transport.json'));assert len(ts)==2134;frames=0
for p in ts:
 t=read(p);assert t['binary_before']['sha256']==IMAGE==t['binary_after']['sha256'] and t['binary_before']==t['binary_after']
 assert t['clean_eof'] and t['process_stopped'] and t['exit_code']==0 and not t['cleanup_errors'] and t['error'] is None
 assert t['attempted_frames']==t['completed_frames'] and not t['automatic_request_retry']
 for n,k in [('frames.jsonl','frames.jsonl'),('requests.frames.bin','requests.frames.bin'),('responses.frames.bin','responses.frames.bin'),('stderr.bin','stderr'),('stdout-after-responses.bin','stdout_after_responses')]:pin(p.parent/n,t[k])
 count=0
 with (p.parent/'frames.jsonl').open('rb') as rows,(p.parent/'requests.frames.bin').open('rb') as req,(p.parent/'responses.frames.bin').open('rb') as resp:
  for line in rows:
   row=json.loads(line);count+=1;assert row['frame']==count
   for stream,k in [(req,'request'),(resp,'response')]:
    b=stream.read(row[k]['bytes']);assert len(b)==row[k]['bytes'] and hashlib.sha256(b).hexdigest()==row[k]['sha256']
  assert not req.read(1) and not resp.read(1)
 assert count==t['completed_frames'];frames+=count
assert frames==d['native_frames']
result={'status':'PASS_COMPLETED_V25R2_PUBLIC_LEGACY_BYTES_NINE_FIELDS_AND_RAW_FRAMES','error_retained_gradient_v2_extension':True,'new_native_execution_by_postcheck':False,'legacy_report':pin(D/'report.json'),'image':{'bytes':d['products']['image']['bytes'],'sha256':IMAGE},'inputs_rechecked_bytes_and_nine_fields':len(after),'accepted_products_rechecked_bytes_and_nine_fields':len(products),'accepted_tree_memberships_rechecked':len(trees),'original_phases':23,'explicit_proc_stat_controls':0,'supervisor_selection':'native','executed_original_supervisor_source_bytes':True,'all_owned_children_cleanup_verified':True,'transports_rechecked':len(ts),'frames_rehashed_from_raw_files':frames,'saved_frame_replay_cases':2114,'actual_external_calls':32087,'remaining_call_capacity':681,'original_numerical_cases':2130,'protocol_cases':14,'numerical_fields':358756,'all_case_values_and_tolerances_unchanged':True,'elapsed_seconds':time.monotonic()-start}
print(json.dumps(result,sort_keys=True),flush=True)
with O.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
raw=(D/'report.json').read_bytes()
z=R/'build/full-v25r2-public-legacy-report.json.gz'
with z.open('xb')as f:f.write(gzip.compress(raw,mtime=0))
print(json.dumps({'complete_legacy_report_gzip':pin(z),'decoded':pin(D/'report.json'),'path':str(z)},sort_keys=True),flush=True)
