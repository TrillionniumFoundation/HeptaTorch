import json,hashlib,zipfile
from pathlib import Path
root=Path('/workspace/heptatorch-capacity-success-review-v1')
ci='/home/runner/work/_temp/heptatorch-current110-capacity-52890534942-1'
head='e87b1aa09c82c3008b2cc6cc9624d9a6e54caed8'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in ('bytes','sha256')}
inventory=json.loads((root/'COMPLETE_ARTIFACT.json').read_bytes());members={r['path']:r for r in inventory['members']}
def captured(name):
 raw=(root/'actual'/name).read_bytes();assert pin(raw)==ident(members[name]);return json.loads(raw)
recorded=captured('_capacity-collection/COMPLETE_ARTIFACT_INVENTORY.json')
closed={n:r for n,r in members.items()if not n.startswith('_capacity-collection/')}
assert len(members)==883 and len(closed)==842 and set(recorded['files'])==set(closed)
for name,row in recorded['files'].items():assert ident(row)==ident(closed[name])and row['EOF']and row['version_before']==row['version_after']
collector=captured('_capacity-collection/REPORT.json')
assert collector['status']=='PASS_COMPLETE_QUIESCENT_ARTIFACT_CUSTODY_ONLY'and collector['service_observation_errors_before']==collector['service_observation_errors_after']==[]
stages=('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback')
for phase in ('BEFORE','AFTER'):
 rows=captured('_capacity-collection/SERVICE_OBSERVATIONS_'+phase+'.json')
 assert len(rows)==9 and {r['stage']for r in rows}==set(stages)
 assert all(r['quiescent']and all(g['quiescent']for g in r['groups'])for r in rows)
results=[];inputs=0
for stage in stages:
 report=captured(stage+'/REPORT.json');limits=captured(stage+'/OBSERVED_LIMITS.json');process=captured(stage+'/CHILD.json')
 assert report['stage']==stage and report['head']==head and report['status'].startswith('PASS_')
 assert report['all_watched_inputs_unchanged']and report['limits']==limits and report['process']==process
 assert limits['aggregate_memory_max_bytes']==4294967296 and limits['runtime_max_seconds']==600 and limits['service_CPU_quota']is None
 assert limits['nice']==(0 if stage in ('source','native','capacity-native')else 19)and limits['service']=='heptatorch-current110-'+stage+'-52890534942-1'
 assert process['exit_code']==0 and process['child_reaped']and process['stdout_EOF']and process['stderr_EOF']and process['all_child_processes_terminated']and process['child_cgroups']==[]and process['stderr']['bytes']==0
 for key in ('stdout','stderr'):
  rel=stage+'/child.'+key;assert process[key]['path']==ci+'/'+rel and ident(process[key])==ident(members[rel])
 for row in report['input_files']:
  if row['path'].startswith(ci+'/'):
   assert ident(row)==ident(members[row['path'][len(ci)+1:]]);inputs+=1
 results.append(dict(stage=stage,status=report['status'],original_limits_and_complete_terminal_checked=True))
final=captured('capacity-readback/result/REPORT.json');old=captured('native/result/cold/build.json');new=captured('capacity-native/result/cold/build.json')
assert len(old['units'])==len(new['units'])==64 and len(old['processes'])==len(new['processes'])==65
assert old['limits']==new['limits']==final['original14_limits']and len(old['limits'])==14
assert old['objects_reused']is False and new['objects_reused']is False
same=[];different=[]
with zipfile.ZipFile('/tmp/heptatorch-capacity-success-52890534942/complete.zip')as archive:
 for a,b in zip(old['units'],new['units']):
  assert a['name']==b['name'];name=a['name']
  x=archive.read('native/result/cold/'+name+'.o');y=archive.read('capacity-native/result/cold/'+name+'.o')
  assert pin(x)==dict(bytes=a['object_bytes'],sha256=a['object_sha256'])and pin(y)==dict(bytes=b['object_bytes'],sha256=b['object_sha256'])
  if x==y:same.append(name)
  else:different.append(dict(name=name,before=pin(x),after=pin(y),object_bytes_saved=len(x)-len(y)))
 assert len(same)==63 and different==[final['changed_object']]
 for key in ('baseline_native','candidate_native'):
  row=final[key];assert pin(archive.read(row['path'][len(ci)+1:]))==ident(row)
assert final['image_bytes_saved']==final['baseline_native']['bytes']-final['candidate_native']['bytes']==8192
assert final['image_headroom_bytes']==16777216-final['candidate_native']['bytes']==28672
assert final['native_execution']is False and final['native_numerical_regression']is None and final['full_SOURCE_admission']is None
result=dict(schema='heptatorch.root.capacity-success-complete-custody-and-bytes-review.v1',status='PASS_COMPLETE_RECORDED_NINE_STAGES_AND_ALL128_OBJECT_BYTES',run=52890534942,head=head,all883_artifact_members_checked=True,all842_recorded_files_match=True,bound_same_run_input_records=inputs,stage_results=results,all128_complete_objects_read=True,unchanged_objects=same,changed_objects=different,image_bytes_saved=8192,image_headroom_bytes=28672,candidate_native=final['candidate_native'],baseline_native=final['baseline_native'],new_native_execution=False,candidate_numerical_qualification=None,full_SOURCE_admission=None,active_PROFILE_modified=False)
out=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();target=root/'ROOT_COMPLETE_VERIFICATION.json'
assert not target.exists()
target.write_bytes(out)
print(json.dumps(dict(status=result['status'],report=pin(out),files=883,unchanged_objects=63,same_run_inputs=inputs,image_bytes_saved=8192,image_headroom_bytes=28672)))
