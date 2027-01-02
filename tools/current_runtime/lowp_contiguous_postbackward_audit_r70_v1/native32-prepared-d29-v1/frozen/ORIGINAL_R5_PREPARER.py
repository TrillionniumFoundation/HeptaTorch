#!/usr/bin/env python3
"""Prepare only: complete lawful contiguous32 reference and isolated client on exact R5."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
R=Path('/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/client-v1/client')
MANIFEST=CLIENT.parent/'CLIENT16_MANIFEST.json'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
FROZEN={
  "PLAN32.json": {
    "bytes": 25472,
    "sha256": "39938b4c3ab076181ea2807591ed587f9fe91e64103a13d64164d603ae533664",
    "git_blob_sha": "4fc6166d2d50e57d4b7aba05814b2fdcaa49faa3"
  },
  "CONTIGUOUS32_WORKER.v1.py": {
    "bytes": 23263,
    "sha256": "3eb8edebdeae4b58057576aad298a5044304fbefe8d4a3cf19586d821a4e5fb8",
    "git_blob_sha": "e216092f4be295acca0bbd9fdfea3b5f2ae32063"
  },
  "RUN_CONTIGUOUS32_ONCE.v1.py": {
    "bytes": 4588,
    "sha256": "2e6267abb8bc445b758815bf5bf56e6ce9561367deda7ed8df109776331a1a20",
    "git_blob_sha": "158fe519f9c4f7aabd49fec9f74e8a39bad9ae81"
  },
  "COMPLETE_CONTROL_INVERSE.json": {
    "bytes": 48658,
    "sha256": "da36531cafabb83b92fe52e99e05c1faefe84e427051b95dc375cad95d9ad85f",
    "git_blob_sha": "c13a45748e296480247341cb4711a0c2d9c3a9e2"
  },
  "COMPLETE_CLIENT_INVERSE.json": {
    "bytes": 3941,
    "sha256": "070c1df44748d38da5a4141576ef1477db797fe6929ee0975f686f5150660363",
    "git_blob_sha": "2e21cc3423383c4e1d746351ef54447daa1a9b76"
  },
  "SUM_COMMON.py": {
    "bytes": 4826,
    "sha256": "39f3d5d163822a40bbc0a2cace5e9333f8b7a2e558c30d7fb1c0a44af6f3ef30",
    "git_blob_sha": "d9512067820a78a4d6912281986686a679829ad5"
  },
  "PROC_EXIT_NATIVE_HELPERS.v2.py": {
    "bytes": 43508,
    "sha256": "1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13",
    "git_blob_sha": "3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73"
  },
  "PROC_EXIT_PIPE_SUPERVISOR.v3.py": {
    "bytes": 15445,
    "sha256": "26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0",
    "git_blob_sha": "2669a64343eb0250bd0f12b32675a33fb62853d5"
  },
  "ORIGINAL_R5_CAST_WORKER.py": {
    "bytes": 19370,
    "sha256": "a64bfa9b78ffaece9096adb8c141b43a3b8283474b69acb3778ca9133fb37fe6",
    "git_blob_sha": "91333097fd2424d8a373695bd8ea56b86144b9ec"
  },
  "REFERENCE_CONTIGUOUS32.json": {
    "bytes": 399897,
    "sha256": "895675e402b110a2644fd9c724495b88f4773145e896b95f92f8d9e985fb9430",
    "git_blob_sha": "08204169ecd29af76714cfacbbb170b559038358"
  },
  "REFERENCE_TERMINAL.json": {
    "bytes": 2966,
    "sha256": "4cf3d74bfe51d391335da45e1f9bfb2f79f5027bd660cada979c4ae1870439f6",
    "git_blob_sha": "6ff86a86b6618417e0c30130e439f2fe7bbf190e"
  },
  "REFERENCE_REQUEST.json": {
    "bytes": 4983,
    "sha256": "d30f9f725ec4ba22ed17092668c289a8be0de4772579faf344f4ed70aa2aa174",
    "git_blob_sha": "df6fb3274135028803ca586e9bcc790e5ca49734"
  }
}
BINDING=(265333,'686cfc665a873a7e81502bd21675cb8ca65f4588c11aebc97ff1688e21af6ce2')
MACHINE=(152370,'ab04a74085d248737a3f60ee3a8ff6b1132e6bb5bce9b6ba343c8fc884f7f2ae')
IMAGE=(16535552,'3b116ae68566479827faffa4eb06b7cef6b22f33369eba2fc7de2e79f35d10fa')
SOURCE=(16395548,'3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b')
PROFILE=(25160,'367c5e72f88925a79afb05f649e9d01830ccda57eea2266a7177b0e12cbf905d')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only prepared output')
 need(p.read_bytes()==b,'whole prepared output readback')
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check_reference(raws):
 ref=json.loads(raws['REFERENCE_CONTIGUOUS32.json']);terminal=json.loads(raws['REFERENCE_TERMINAL.json']);q=json.loads(raws['REFERENCE_REQUEST.json']);plan=json.loads(raws['PLAN32.json'])
 need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_CAST_COHORT'and ref['completed_cases']==ref['passed_cases']==32 and ref['completed_stages']==96,'full actual new memory-format reference')
 need(ref['cohort']==q['cohort_name']==plan['cohort_name']=='lowprecision-contiguous32-four-formats','exact new memory-format cohort')
 need(q['kind']=='reference'and q['limits']==LIMITS and q['cohort']==dict(cases=32,stages=96),'original finite limits')
 need(q['worker']['content']==FROZEN['CONTIGUOUS32_WORKER.v1.py']and q['plan']['content']==FROZEN['PLAN32.json'],'fixed actual reference worker and plan')
 need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['kind']=='reference'and terminal['exit_code']==0 and terminal['retry_count']==0,'strict actual reference terminal')
 for k in ('child_reaped','protocol_pass','stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','whole_worker_after_equal','whole_request_after_equal','whole_supervisor_after_equal','whole_controls_after_equal','whole_worker_result_pass','final_readback_within_original_outer_bound'):
  need(terminal[k]is True,'strict true reference terminal '+k)
 need(terminal['worker_report']==FROZEN['REFERENCE_CONTIGUOUS32.json']and terminal['request']==FROZEN['REFERENCE_REQUEST.json'],'whole terminal/request/report binding')
 need(terminal['actual_child_CPU_seconds']<=90 and terminal['elapsed_seconds']<=150 and terminal['complete_final_readback_elapsed_seconds']<=150,'original reference resource bounds')
 need(ref['limits']==LIMITS and ref['Torch_executed']is True and ref['native_HIA_executed']is False and ref['source_VM_executed']is False,'actual reference role')
 need(ref['reference']['version']=='2.15.0+cpu'and ref['reference']['git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and ref['reference']['capability']=='AVX2'and ref['reference']['threads']==ref['reference']['interop_threads']==1,'fixed Torch provider')
 need(enc(ref['input_bindings_before'])==enc(ref['input_bindings_after']),'all actual reference input identities stable')
 need(ref['site_before']==ref['site_after']and ref['site_before']['files']==15400 and ref['site_before']['bytes']==794430212 and ref['site_before']['manifest']==q['site_manifest']['content'],'whole two fixed site audits')
 need(len(plan['cases'])==len(ref['cases'])==32 and [x['case']for x in plan['cases']]==list(range(1,33)),'exact full case order')
 need(sum(x['dtype']in(5,6)for x in plan['cases'])==28 and sum(x['requires_grad']for x in plan['cases'])==18,'exact low precision and gradient population')
 for spec,row in zip(plan['cases'],ref['cases']):
  need(spec['dtype']in(0,4,5,6)and enc(spec)==enc(row['spec'])and row['status']=='PASS_COMPLETE_REFERENCE_CASE'and row['finish_ok']is True,'actual complete reference case')
  need([x['label']for x in row['stages']]==['initial','forward','backward']and len(row['stages'][1]['layout_results'])==8,'all complete original observations')
 return ref,plan
def worker_inverse(raws):
 rel=json.loads(raws['COMPLETE_CONTROL_INVERSE.json']);before=raws['ORIGINAL_R5_CAST_WORKER.py'].decode();after=raws['CONTIGUOUS32_WORKER.v1.py'].decode()
 need(rel['parent_worker']==pin(before.encode())and rel['candidate_worker']==pin(after.encode()),'complete fixed parent and new worker')
 need([x['function']for x in rel['complete_function_replacements']]==['audit_wire','run_case','main'],'only three replaced controller functions')
 cur=before.replace('"""Observe the fourteen public conversion methods against a fixed Torch build."""','"""Observe ordinary Half/BF16 memory-format APIs against the complete fixed Torch build."""')
 for edit in rel['complete_function_replacements']:
  need(cur.count(edit['before'])==1,'unique complete old function');cur=cur.replace(edit['before'],edit['after'],1)
 need(cur==after,'whole forward controller derivation')
 for edit in reversed(rel['complete_function_replacements']):
  need(cur.count(edit['after'])==1,'unique complete new function');cur=cur.replace(edit['after'],edit['before'],1)
 cur=cur.replace('"""Observe ordinary Half/BF16 memory-format APIs against the complete fixed Torch build."""','"""Observe the fourteen public conversion methods against a fixed Torch build."""')
 need(cur==before,'whole reverse controller derivation')
 oldtree=ast.parse(before);newtree=ast.parse(after)
 def funcs(code,tree):return{n.name:ast.get_source_segment(code,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 oldf,newf=funcs(before,oldtree),funcs(after,newtree);need(set(oldf)==set(newf),'same complete controller function population')
 for name in ('load','site_audit','snapshot','caught'):need(oldf[name]==newf[name],'whole original observation/input function '+name)
 need(raws['RUN_CONTIGUOUS32_ONCE.v1.py'].decode()==rel['outer']['after']and pin(rel['outer']['before'].encode())==rel['outer']['parent'],'whole old and new outer controls')
 return dict(complete_forward_reverse=True,complete_functions_changed=['audit_wire','run_case','main'],unchanged_complete_functions=['load','site_audit','snapshot','caught'],before=pin(before.encode()),after=pin(after.encode()),native_execution=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--frozen',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=(time.monotonic(),time.process_time())
 a.output.mkdir(parents=True,exist_ok=False);raws={}
 for name,want in FROZEN.items():
  raw=(a.frozen/name).read_bytes();need(pin(raw)==want,'complete frozen input '+name);raws[name]=raw
 ref,plan=check_reference(raws);inverse=worker_inverse(raws)
 P=load(a.frozen/'PROC_EXIT_NATIVE_HELPERS.v2.py','fixed_cast_native_helper')
 binding_path=R/'native-binding-v1/NATIVE_IMAGE_BINDING.json';machine_path=R/'machine-v1/controls/result/REPORT.json'
 br_raw=binding_path.read_bytes();mr_raw=machine_path.read_bytes();manifest_raw=MANIFEST.read_bytes()
 need((len(br_raw),pin(br_raw)['sha256'])==BINDING and(len(mr_raw),pin(mr_raw)['sha256'])==MACHINE,'fixed complete R5 source/native/MACHINE documents')
 need((len(manifest_raw),pin(manifest_raw)['sha256'])==(3088,'c83b17da24e2add394783be0719157b5e2bec066805a05c9528b14515e668bc6'),'same whole unified client manifest')
 br=json.loads(br_raw);machine=json.loads(mr_raw);manifest=json.loads(manifest_raw)
 need(br['schema']=='heptatorch.integrated3c6fc5a6.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'new source binding and original14')
 need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE,'fixed complete R5 source image profile')
 need(br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False and len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64,'original complete native populations')
 need(br['source_counts']==dict(functions=4715,blocks=45700,instructions=217090,units_planned=64),'actual R5 counts')
 checked=[]
 for row in br['checked_inputs']:
  got=P.binding(Path(row['path']));need(got['content']==row['content']and list(got['physical'])==row['physical'],'every whole exact source/native input and physical identity');checked.append(got)
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==27806 and machine['all64_machine_frames_decoded']is True,'same image whole64 machine proof')
 need(len(manifest)==16 and set(manifest)=={p.relative_to(CLIENT/'heptatorch').as_posix()for p in(CLIENT/'heptatorch').rglob('*.py')},'full candidate client16')
 client_rows=[]
 for name,want in manifest.items():
  got=P.binding(CLIENT/'heptatorch'/name);need(got['content']==want,'complete unchanged client member');client_rows.append(got)
 need(manifest['_tensor.py']==dict(bytes=204803,sha256='9ab52bc4741b816922597dbea6eb2948f2e405a35980ccf69d4c22cbb26f82f8',git_blob_sha='8cd2af14b19071a5bbce4cba6c537689b30762b3'),'isolated exact three-body memory-format candidate')
 controls=a.output/'casts-controls';inputs=a.output/'inputs';controls.mkdir();inputs.mkdir()
 control_rows=[]
 for name in ('SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','RUN_CONTIGUOUS32_ONCE.v1.py','COMPLETE_CONTROL_INVERSE.json','COMPLETE_CLIENT_INVERSE.json'):
  p=controls/name;put(p,raws[name]);control_rows.append(dict(path=str(p),content=pin(raws[name])))
 for name in ('PLAN32.json','REFERENCE_CONTIGUOUS32.json','REFERENCE_TERMINAL.json','REFERENCE_REQUEST.json'):
  p=inputs/name;put(p,raws[name]);control_rows.append(dict(path=str(p),content=pin(raws[name])))
 worker=controls/'CONTIGUOUS32_WORKER.v1.py';put(worker,raws[worker.name])
 for path,raw in ((binding_path,br_raw),(machine_path,mr_raw),(MANIFEST,manifest_raw)):
  control_rows.append(dict(path=str(path),content=pin(raw)))
 q=dict(schema='heptatorch.tensor-casts14.once-request.v1',kind='candidate-native',cohort=dict(cases=32,stages=96),cohort_name='lowprecision-contiguous32-four-formats',ordinary_public_API_only=True,expected_worker_status='PASS_COMPLETE_NATIVE_CAST_COHORT',limits=LIMITS,control_inputs=control_rows,
  worker=dict(path=str(worker),content=pin(raws[worker.name])),plan=dict(path=str(inputs/'PLAN32.json'),content=FROZEN['PLAN32.json']),reference=dict(path=str(inputs/'REFERENCE_CONTIGUOUS32.json'),content=FROZEN['REFERENCE_CONTIGUOUS32.json']),
  image_binding=dict(path=str(binding_path),content=pin(br_raw)),machine=dict(path=str(machine_path),content=pin(mr_raw)),client=str(CLIENT),client_manifest=dict(path=str(MANIFEST),content=pin(manifest_raw)),
  output=str(a.output/'run-v1/result'),persistent_report=str(a.output/'ORIGINAL_REPORT.json'),worker_report_path=str(a.output/'run-v1/result/REPORT.json'))
 need(not Path(q['output']).exists()and not Path(q['persistent_report']).exists()and not(a.output/'run-v1/process').exists(),'fresh candidate-native execution outputs')
 need(q['limits']==json.loads(raws['REFERENCE_REQUEST.json'])['limits'],'same reference/native resources')
 qb=enc(q);put(a.output/'REQUEST.json',qb)
 for name,raw in raws.items():need((a.frozen/name).read_bytes()==raw,'whole frozen input unchanged after preparation')
 for row in checked+client_rows:need(P.binding(Path(row['path']))==row,'every actual complete new source/client/image input unchanged')
 need(binding_path.read_bytes()==br_raw and machine_path.read_bytes()==mr_raw and MANIFEST.read_bytes()==manifest_raw,'complete input documents unchanged')
 relation=dict(schema='heptatorch.contiguous32.R5.preparation-relation.v1',status='PASS_PREPARED_WHOLE_CONTIGUOUS32_REFERENCE_AND_R5',worker_inverse=inverse,reference_report=FROZEN['REFERENCE_CONTIGUOUS32.json'],reference_terminal=FROZEN['REFERENCE_TERMINAL.json'],reference_request=FROZEN['REFERENCE_REQUEST.json'],source_binding=pin(br_raw),machine=pin(mr_raw),client_manifest=pin(manifest_raw),checked_native_input_count=len(checked),checked_client_files=len(client_rows),frozen_inputs=FROZEN,actual_native_execution=False,Torch_execution=False,source_VM_execution=False,original14_limits=br['original14_limits'],runtime_limits=LIMITS)
 put(a.output/'COMPLETE_PREPARATION_RELATION.json',enc(relation))
 report=dict(schema='heptatorch.contiguous32.R5.preparation-report.v1',status='PASS_PREPARED_COMPLETE_R5_CONTIGUOUS32',request=dict(path=str(a.output/'REQUEST.json'),content=pin(qb)),source=SOURCE,image=IMAGE,profile=PROFILE,counts=br['source_counts'],imports=27806,whole64_objects=64,whole_native_inputs=len(checked),whole_client_files=len(client_rows),reference_cases=32,reference_stages=96,actual_reference44234='PASS',complete_worker_inverse=inverse,
  launcher=[str(controls/'RUN_CONTIGUOUS32_ONCE.v1.py'),'--request',str(a.output/'REQUEST.json'),'--request-sha256',pin(qb)['sha256'],'--directory',str(a.output/'run-v1/process')],
  CPU_seconds=time.process_time()-start[1],wall_seconds=time.monotonic()-start[0],limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),native_execution=False,Torch_execution=False,source_VM_execution=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original preparation bounds')
 rb=enc(report);put(a.output/'PREPARATION_REPORT.json',rb)
 print(json.dumps(dict(status=report['status'],report=dict(path=str(a.output/'PREPARATION_REPORT.json'),content=pin(rb)),request=report['request'],CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],native_execution=False)),flush=True)
if __name__=='__main__':main()
