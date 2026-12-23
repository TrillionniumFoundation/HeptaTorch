#!/usr/bin/env python3
import base64,gzip,hashlib,json,time
from pathlib import Path
R=Path(__file__).resolve().parent.parent
D=R/'build/full-v24-leaf-selfmul-public'
O=R/'build/full-v24-public-postcheck.json'
IMAGE='0e74f042d3d21aee2a0b9a11c8d7c946cb38bc70cebe7bba796ff814b0b06e50'
PRODUCTS={'image':{'bytes':15032320,'sha256':IMAGE},'runtime':{'bytes':13106665,'sha256':'e57ca5847fb9d2933957cc4711c291e003981176a345020c5a6ddaff2a7a70fb'},'manifest':{'bytes':7986,'sha256':'ef9f21f189388c45eab96c354f83dd9852379eb3379c59706ee3f77db03a886e'}}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def read(p):return json.loads(p.read_bytes())
def pin(p,e=None):
 b=p.read_bytes();v={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 if e:
  assert v['sha256']==e['sha256'] and ('bytes'not in e or v['bytes']==e['bytes']),str(p)
  if 'physical'in e:
   s=p.stat();assert {k:str(getattr(s,k))for k in e['physical']}==e['physical'],str(p)
 return v
start=time.monotonic();d=read(D/'report.json')
assert d['status']=='PASS' and d['source_generation']=='leaf-selfmul-v24'
assert d['whole_pytorch_rewrite_complete']is False and d['torch_executed']is False
assert d['functions']==3964 and d['actual_elf_external_calls']==32067 and d['remaining_external_call_capacity']==701
assert d['expected_supervised_phases']==36 and len(d['phases'])==36
phases=['restore-native-tools','restore-capacity-source','apply-native-v18','apply-complex-native','reverse-complex-native','apply-capacity-native','reverse-capacity-native','apply-tracked-seed-native','reverse-tracked-seed-native','apply-seed-axes-native','reverse-seed-axes-native','apply-view-seed-native','reverse-view-seed-native','apply-leaf-selfmul-native','reverse-leaf-selfmul-native','apply-core-frontend','apply-self-mul-frontend','apply-complex-frontend','reverse-complex-frontend','cold-native-build','restore-capacity-evidence','restore-reference-evidence','original32-multiview8','regression16','reduction6','seed-domain-transition','self-mul16','complex184','tracked-leaf-seed6','tracked-view-seed6','leaf-selfmul16','computed-seed6','seed-axes14','legacy2130-protocol14','paired-client-example','launcher-controls']
assert [p['name']for p in d['phases']]==phases
for p in d['phases']:
 assert p['status']=='PASS' and p['exit_code']==0
 assert set(p['files'])=={'request.json','supervision.json','terminal.json','stdout.bin','stderr.bin'}
 for value in p['files'].values():pin(Path(value['path']),value)
 folder=D/'phases'/p['name'];t=read(folder/'terminal.json');s=read(folder/'supervision.json')
 assert t['status']=='PASS'and t['exit_code']==0 and t['entry_streams_closed']and t['process_stopped']
 assert t['cleanup_complete']and t['all_child_stream_descriptors_closed']and not t['timed_out']
 assert s['status']=='PASS'and s['exit_code']==0 and s['started']and s['cleanup_complete']
 assert s['all_owned_children_reaped']and s['supervisor_reaped']and s['all_child_stream_descriptors_closed']and s['receipt_pipe_eof']
 assert not s['remaining']and not s['errors']
for n,e in d['input_files'].items():assert len(e['physical'])==9;pin(Path(n),e)
for key,filename in [('image','heptatorch'),('runtime','runtime.hepta'),('manifest','manifest.json')]:
 assert {k:d['products'][key][k]for k in('bytes','sha256')}==PRODUCTS[key]
 pin(D/'native'/filename,PRODUCTS[key])
b=read(D/'native/build.json');m=read(D/'native/manifest.json')
assert b['status']=='PASS_NATIVE_BUILD_ONLY'and b['objects_reused']is False and b['all_inputs_unchanged']
assert len(b['units'])==len(m['units'])==42 and len(b['processes'])==43
for p in b['processes']:
 assert p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and not p.get('timed_out',False)
 a,z=('link.request.bin','heptatorch')if p['name']=='link'else(p['name']+'.hepta',p['name']+'.o')
 pin(D/'native'/a,{'bytes':p['input_bytes'],'sha256':p['input_sha256']})
 pin(D/'native'/z,{'bytes':p['stdout_bytes'],'sha256':p['stdout_sha256']})
 pin(D/'native'/(p['name']+'.stderr'),{'bytes':p['stderr_bytes'],'sha256':p['stderr_sha256']})
assert set(d['source_reverse46_by_stage'])=={'complex-native','capacity-native','tracked-seed-native','seed-axes-native','view-seed-native','leaf-selfmul-native'}
for record in d['source_reverse46_by_stage'].values():
 report=read(Path(record['path']));assert report['status']=='PASS'and len(report['outputs'])==46
for key,value in {'original32_passed':32,'lifetime32_passed':32,'multiview8_passed':8,'independent_regression16_passed':16,'lifted_reduction6_passed':6,'self_multiply_controls16_passed':16,'complex_cases_passed':184,'complex_lifetime_cases_passed':184,'complex_wire_replay_cases_passed':184,'tracked_leaf_seed_cases_passed':6,'tracked_leaf_seed_lifetime_passed':6,'tracked_leaf_seed_wire_passed':6,'tracked_view_seed_cases_passed':6,'tracked_view_seed_lifetime_passed':6,'tracked_view_seed_wire_passed':6,'original_leaf_selfmul_cases_passed':16,'original_leaf_selfmul_lifetime_passed':16,'original_leaf_selfmul_wire_passed':16,'computed_seed_cases_passed':6,'computed_seed_lifetime_passed':6,'computed_seed_wire_passed':6,'seed_axes_actual_torch_cases_passed':14,'seed_axes_lifetime_passed':14,'seed_axes_wire_passed':14,'seed_admission_controls6_passed':4,'seed_admission_controls6_failed':2,'original_seed6_passed':4,'original_seed6_failed':2,'original_seed6_lifetime_passed':6,'original_seed6_wire_passed':6,'seed_domain_transition_positive_cases_passed':2,'seed_domain_positive_actual_torch_cases_passed':2,'seed_domain_positive_lifetime_passed':2,'seed_domain_positive_wire_passed':2,'legacy_numerical_cases':2130,'declared_protocol_cases':14,'legacy_numerical_fields':358756,'launcher_positive_sessions_passed':4,'launcher_startup_refusal_controls_passed':2}.items():assert d[key]==value,key
assert d['seed_admission_controls6_status']==d['original_seed6_status']=='FAILURES_PRESERVED'
assert d['seed_admission_controls6_domain_transition_verified']is True and d['original_seed6_expectations_changed']is False
assert d['all_accepted_input_bytes_and_physical_fields_unchanged']is True
old=read(D/'seed-domain-transition/original-seed6/report.json')
assert old['status']=='FAILURES_PRESERVED'and old['passed']==4 and old['failed']==2
assert {r['id']for r in old['results']if r['status']=='FAIL'}=={'external-seed-rank5-noncontiguous_three_axes','external-seed-rank64-noncontiguous_three_axes'}
assert all(r['lifetime']['status']=='PASS'and r['wire_replay']for r in old['results'])
q=read(D/'tracked-view-seed6/report.json');assert q['status']=='PASS'and q['cases']==q['passed']==q['lifetime_passed']==q['wire_replay_passed']==6 and q['failed']==0 and q['all_inputs_unchanged']
q=read(D/'leaf-selfmul16/report.json');assert q['status']=='PASS'and q['cases']==q['passed']==q['lifetime_passed']==q['wire_replay_passed']==16 and q['failed']==0 and q['all_inputs_unchanged']
q=read(D/'computed-seed6/report.json');assert q['status']=='PASS'and q['cases']==q['passed']==q['lifetime_passed']==q['wire_replay_passed']==6 and q['failed']==0 and q['all_inputs_unchanged']
q=read(D/'seed-axes14/report.json');assert q['status']=='PASS'and q['passed']==q['lifetime_passed']==q['wire_replay_passed']==14
q=read(D/'seed-domain-transition/report.json');assert q['status']=='PASS_DOMAIN_TRANSITION'and q['positive_passed']==q['positive_lifetime_passed']==q['positive_wire_replay_passed']==2
q=read(D/'launcher-controls/report.json');assert q['status']=='PASS'and q['cases_passed']==6 and q['ordinary_native_sessions_passed']==4 and q['single_byte_refusals_before_native_start']==2
result={'status':'PASS_COMPLETED_V24_PUBLIC_ENTRY_36_PHASES_ACTUAL_STREAMS_AND_NINE_FIELDS','new_native_execution_by_postcheck':False,'report':pin(D/'report.json'),'image':PRODUCTS['image'],'accepted_inputs_rehashed_with_nine_fields':len(d['input_files']),'ordered_successful_outer_phases':phases,'cold_units':42,'cold_processes_with_actual_streams_rehashed':43,'source_reverse_stages':6,'source_reverse_files_per_stage':46,'original_seed6_result_preserved':{'status':old['status'],'passed':4,'failed':2,'lifetime_passed':6,'wire_replay_passed':6},'independent_positive_transition_cases':2,'new_actual_torch_seed_axis_cases':14,'original_tracked_view_seed_cases':6,'original_leaf_selfmul_cases':16,'original_computed_seed_cases':6,'all_original_legacy_2130_and_14_acceptance_checks_retained':True,'unchanged_original_launcher_cases':6,'all_accepted_input_bytes_and_nine_fields_unchanged':True,'elapsed_seconds':time.monotonic()-start}
with O.open('x')as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps(result,sort_keys=True),flush=True)
raw=(D/'report.json').read_bytes();compressed=gzip.compress(raw,mtime=0);z=R/'build/full-v24-public-report.json.gz'
with z.open('xb')as f:f.write(compressed)
print(json.dumps({'decoded':pin(D/'report.json'),'complete_report_gzip':pin(z),'path':str(z)},sort_keys=True),flush=True)
