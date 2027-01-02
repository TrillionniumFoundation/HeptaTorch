#!/usr/bin/env python3
"""Create one fresh d690 request; retain all fixed16 reference algorithms."""
import hashlib,json
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/public-cat-stack-f32-v1')
OLD=D/'variable-parents-v2';O=D/'variable-parents-v3'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def role(p):return dict(path=str(p),content=pin(p.read_bytes()))
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only request')
 need(p.read_bytes()==b,'complete readback')
def main():
 before=(OLD/'NATIVE_REQUEST.v1.json').read_bytes();need(pin(before)['git_blob_sha']=='fefa0788f8c4d552d15c133f554da94e6f8f6531','whole original78890 request');old=json.loads(before);q=json.loads(before)
 bp=O/'native-binding-v1/NATIVE_IMAGE_BINDING.json';binding=json.loads(bp.read_bytes());term=json.loads((O/'native-binding-process-v1/TERMINAL.json').read_bytes())
 need(binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and term['status']=='PASS'and term['exit_code']==0 and term['actual_resources_pass']is True,'actual whole binding before application')
 need(binding['runtime']['content']['sha256']=='d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'and binding['runtime']['content']['bytes']==16112131,'exact d690 source')
 need(binding['profile']['content']['sha256']=='cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'and binding['profile']['content']['bytes']==44213,'exact new source profile')
 for k in ('plan','reference'):need(role(Path(q[k]['path']))==q[k],'same whole original16 '+k)
 ref=json.loads(Path(q['reference']['path']).read_bytes());need(ref['status']=='PASS_ACTUAL_FIXED_TORCH_ALL16_PUBLIC_JOIN_GRAPH_CASES'and ref['completed_cases']==ref['passed_cases']==16 and ref['completed_stages']==46 and ref['observed_original_resource_bounds']is True,'complete original fixed reference without reexecution')
 controls=O/'native-prepared-v1';q['client']=str(O/'client');q['client_manifest']=role(O/'CLIENT14_MANIFEST.json');need(q['client_manifest']['content']==old['client_manifest']['content'],'all14 same client manifest')
 q['image_binding']=role(bp);q['image']=dict(path=binding['image']['path'],content=binding['image']['content']);q['worker']=role(controls/'CHECK_NATIVE_GRAPH16.py');q['output']=str(O/'actual-native16-v1/result');q['worker_report_path']=q['output']+'/REPORT.json';need(not Path(q['output']).exists(),'fresh application identity')
 q['control_inputs']=[role(controls/n)for n in ['CHECK_NATIVE_GRAPH16.py','JOIN_COMMON.py','GRAPH_OBSERVATIONS.py','GRAPH_TRACE_AUDIT.py','RUN_GRAPH_ONCE.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py']]
 relation=json.loads((O/'COMPLETE_NATIVE_CONTROL_RELATIONS.json').read_bytes());machine=relation['actual_MACHINE'];rows={}
 for k in ('report','terminal'):
  p=Path(machine[k+'_path']);need(pin(p.read_bytes())==machine[k],'exact actual MACHINE '+k);rows[k]=role(p);q['control_inputs'].append(rows[k])
 m=json.loads(Path(rows['report']['path']).read_bytes());need(m['native']['sha256']==binding['image']['content']['sha256']and m['native']['bytes']==binding['image']['content']['bytes']and m['source_summary']['source_sha256']==binding['runtime']['content']['sha256'],'same source and image MACHINE join')
 q['actual_new_machine_precondition']=dict(status=m['status'],report=rows['report'],terminal=rows['terminal'],application_qualification_inherited=False)
 q['control_inputs'].extend([role(O/'COMPLETE_NATIVE_CONTROL_RELATIONS.json'),role(O/'COMPLETE_CLIENT_RELATION.json')])
 need(q['limits']==old['limits']and q['cohort']==old['cohort']==dict(cases=16,stages=46)and q['expected_worker_status']==old['expected_worker_status'],'all application scope and budgets unchanged')
 for r in q['control_inputs']+[q[k]for k in ['plan','reference','client_manifest','image_binding','image']]:need(role(Path(r['path']))==r,'whole predeclared role')
 for k in set(q)-{'client','client_manifest','image_binding','image','worker','output','worker_report_path','control_inputs','actual_new_machine_precondition'}:need(q[k]==old[k],'only source/image/client-path/control binding changes')
 after=enc(q);put(O/'NATIVE_REQUEST.v1.json',after)
 r=dict(schema='heptatorch.cat-stack.address-space-native16.full-request-inverse.v3',before_raw=before.decode(),after_raw=after.decode(),before=pin(before),after=pin(after),only_identity_paths_and_exact_current_machine_roles_changed=True,all_original16_case_and46_stage_bytes_unchanged=True,all_original14_client_bytes_unchanged=True,all_original_limits_unchanged=True,old78890_request_and_FAILURE_preserved=True,old_unused_precondition_metadata_points_to787_while_control_inputs_bound99=True,new_precondition_metadata_explicitly_binds_d690_MACHINE=True,new_native_execution=False)
 put(O/'COMPLETE_NATIVE_REQUEST_RELATION.json',enc(r));print(json.dumps(dict(status='PASS_PREPARED_NEW_D690_NATIVE16_REQUEST_ONLY',request=pin(after),worker=q['worker'],image=q['image']),sort_keys=True))
if __name__=='__main__':main()
