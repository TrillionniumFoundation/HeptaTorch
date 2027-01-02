#!/usr/bin/env python3
"""Prepare only: original 56-case observer rebound to exact R5 and strict F64 reference."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
R=Path('/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1/client')
MANIFEST=CLIENT.parent/'CLIENT16_MANIFEST.json'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
FROZEN={
  "CAST_WORKER.c8.v1.py": {
    "bytes": 19370,
    "sha256": "2810cff50e806ba99a163566b6caea6140a939ddd92e90b001a678d3205394df",
    "git_blob_sha": "1ba2b0338935d691e1d4d95a43c78a9843f2967f"
  },
  "CAST_WORKER.reference.v1.py": {
    "bytes": 19145,
    "sha256": "a46d44de4318f2bf901db6821bb6942a9d2c4352283fb5965d2ef5012cd3c5a3",
    "git_blob_sha": "b0666c7054f9f42fd771a372f7b3ec4e627ea5b2"
  },
  "RUN_CAST56_ONCE.v1.py": {
    "bytes": 4602,
    "sha256": "0dd0950aff0ceb8e1b873d38f26762d9bd154e91faf2e01b1e992a07ff9e50eb",
    "git_blob_sha": "f1818d5d8c0a123693f1928bc437fcd8d15b4095"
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
  "PLAN56_F64.json": {
    "bytes": 41458,
    "sha256": "d277a9424a4e5f02dc4cb72b4d4af3df1a255b85d6f68e84da433e04bdc1e704",
    "git_blob_sha": "06c8fceb16a594f11a47d5d8af23d5812999a60b"
  },
  "REFERENCE_F64_56.json": {
    "bytes": 386501,
    "sha256": "4b37c54cd363d14c600fb3d56126d8ab4dd00ac7fe9024c5cb3b4efd6adb4fc7",
    "git_blob_sha": "e84b465c937ed34c9edaf3865a27bc02f9bb872e"
  },
  "REFERENCE_TERMINAL.json": {
    "bytes": 2966,
    "sha256": "cc902991592a68079ca01bfc6c83db49b842946c5f523acc497fa12dfb01d970",
    "git_blob_sha": "fe0f624be525a89affe2de7d35ba8061555d55ed"
  },
  "REFERENCE_REQUEST.json": {
    "bytes": 6363,
    "sha256": "8e3586c1a361ca5564ae63661415a66d8cacfd3f9cb58fd0bdc89d23eb6e1f9f",
    "git_blob_sha": "0ead61d7ef5e3396c07623cd5463ccc0407a47d1"
  },
  "PROC_EXIT_PIPE_SUPERVISOR.v3.py": {
    "bytes": 15445,
    "sha256": "26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0",
    "git_blob_sha": "2669a64343eb0250bd0f12b32675a33fb62853d5"
  },
  "CAST_WORKER.f64.R5.v1.py": {
    "bytes": 19370,
    "sha256": "a64bfa9b78ffaece9096adb8c141b43a3b8283474b69acb3778ca9133fb37fe6",
    "git_blob_sha": "91333097fd2424d8a373695bd8ea56b86144b9ec"
  },
  "COMPLETE_NATIVE_WORKER_INVERSE.json": {
    "bytes": 41319,
    "sha256": "79bf7919ef49ed0f989cc73a2300f0737d60f2d2bb7476097f528ed10139adbc",
    "git_blob_sha": "96ec4cc3b2031f043c762839fed215bc8e0e49ca"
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
 ref=json.loads(raws['REFERENCE_F64_56.json']);terminal=json.loads(raws['REFERENCE_TERMINAL.json']);q=json.loads(raws['REFERENCE_REQUEST.json']);plan=json.loads(raws['PLAN56_F64.json'])
 need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_CAST_COHORT'and ref['completed_cases']==ref['passed_cases']==56 and ref['completed_stages']==168,'full actual new F64 reference')
 need(ref['cohort']==q['cohort_name']==plan['cohort_name']=='fourteen-methods-four-geometries-f64-parent','exact new F64 cohort')
 need(q['kind']=='reference'and q['limits']==LIMITS and q['cohort']==dict(cases=56,stages=168),'original finite limits')
 need(q['worker']['content']==FROZEN['CAST_WORKER.reference.v1.py']and q['plan']['content']==FROZEN['PLAN56_F64.json'],'fixed original reference worker and new plan')
 need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['kind']=='reference'and terminal['exit_code']==0 and terminal['retry_count']==0,'strict actual reference terminal')
 for k in ('child_reaped','protocol_pass','stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','whole_worker_after_equal','whole_request_after_equal','whole_supervisor_after_equal','whole_controls_after_equal','whole_worker_result_pass','final_readback_within_original_outer_bound'):
  need(terminal[k]is True,'strict true reference terminal '+k)
 need(terminal['worker_report']==FROZEN['REFERENCE_F64_56.json']and terminal['request']==FROZEN['REFERENCE_REQUEST.json'],'whole terminal/request/report binding')
 need(terminal['actual_child_CPU_seconds']<=90 and terminal['elapsed_seconds']<=150 and terminal['complete_final_readback_elapsed_seconds']<=150,'original reference resource bounds')
 need(ref['limits']==LIMITS and ref['Torch_executed']is True and ref['native_HIA_executed']is False and ref['source_VM_executed']is False,'actual reference role')
 need(ref['reference']['version']=='2.15.0+cpu'and ref['reference']['git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and ref['reference']['capability']=='AVX2'and ref['reference']['threads']==ref['reference']['interop_threads']==1,'fixed Torch provider')
 need(enc(ref['input_bindings_before'])==enc(ref['input_bindings_after']),'all actual reference input identities stable')
 need(ref['site_before']==ref['site_after']and ref['site_before']['files']==15400 and ref['site_before']['bytes']==794430212 and ref['site_before']['manifest']==q['site_manifest']['content'],'whole two fixed site audits')
 need(len(plan['cases'])==len(ref['cases'])==56 and [x['case']for x in plan['cases']]==list(range(1,57)),'exact full case order')
 for spec,row in zip(plan['cases'],ref['cases']):
  need(spec['dtype']==4 and enc(spec)==enc(row['spec'])and row['status']=='PASS_COMPLETE_REFERENCE_CASE'and row['finish_ok']is True,'actual complete F64 reference case')
  need([x['label']for x in row['stages']]==['initial','forward','backward'],'all original observations')
 return ref,plan
def worker_inverse(raws):
 rel=json.loads(raws['COMPLETE_NATIVE_WORKER_INVERSE.json'])
 before=raws['CAST_WORKER.c8.v1.py'].decode();after=raws['CAST_WORKER.f64.R5.v1.py'].decode()
 need(rel['before']['text']==before and rel['after']['text']==after and rel['before']['content']==pin(before.encode())and rel['after']['content']==pin(after.encode()),'complete worker originals')
 cur=before
 need(len(rel['edits'])==6,'six fixed identity constants')
 for edit in rel['edits']:
  need(cur.count(edit['before'])==1,'unique forward constant');cur=cur.replace(edit['before'],edit['after'])
 need(cur==after,'whole forward worker inverse')
 for edit in reversed(rel['edits']):
  need(cur.count(edit['after'])==1,'unique reverse constant');cur=cur.replace(edit['after'],edit['before'])
 need(cur==before,'whole reverse worker inverse')
 old=ast.parse(before);new=ast.parse(after)
 def funcs(code,tree):return{n.name:ast.get_source_segment(code,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 oldf=funcs(before,old);newf=funcs(after,new);need(set(oldf)==set(newf),'same complete functions')
 for name in oldf:
  if name!='main':need(oldf[name]==newf[name],'whole original observation/lifecycle function '+name)
 need(ast.dump(ast.parse(cur),include_attributes=False)==ast.dump(old,include_attributes=False),'whole restored module AST')
 return dict(edits=6,complete_forward_reverse=True,unchanged_nonmain_functions=[x for x in oldf if x!='main'],before=pin(before.encode()),after=pin(after.encode()))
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
 need((len(manifest_raw),pin(manifest_raw)['sha256'])==(3088,'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d'),'same whole unified client manifest')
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
 need(manifest['_tensor.py']==dict(bytes=204618,sha256='1c9d6cc23e11d0630b5bd8537323f370da7bd47d6283cece4c009d425f0e1ead',git_blob_sha='3e9319a830e53db9a90f96828a953edb59d554e4'),'same original fourteen public methods')
 controls=a.output/'casts-controls';inputs=a.output/'inputs';controls.mkdir();inputs.mkdir()
 control_rows=[]
 for name in ('SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','RUN_CAST56_ONCE.v1.py','COMPLETE_NATIVE_WORKER_INVERSE.json'):
  p=controls/name;put(p,raws[name]);control_rows.append(dict(path=str(p),content=pin(raws[name])))
 for name in ('PLAN56_F64.json','REFERENCE_F64_56.json','REFERENCE_TERMINAL.json','REFERENCE_REQUEST.json'):
  p=inputs/name;put(p,raws[name]);control_rows.append(dict(path=str(p),content=pin(raws[name])))
 worker=controls/'CAST_WORKER.f64.R5.v1.py';put(worker,raws[worker.name])
 for path,raw in ((binding_path,br_raw),(machine_path,mr_raw),(MANIFEST,manifest_raw)):
  control_rows.append(dict(path=str(path),content=pin(raw)))
 q=dict(schema='heptatorch.tensor-casts14.once-request.v1',kind='candidate-native',cohort=dict(cases=56,stages=168),cohort_name='fourteen-methods-four-geometries-f64-parent',ordinary_public_API_only=True,expected_worker_status='PASS_COMPLETE_NATIVE_CAST_COHORT',limits=LIMITS,control_inputs=control_rows,
  worker=dict(path=str(worker),content=pin(raws[worker.name])),plan=dict(path=str(inputs/'PLAN56_F64.json'),content=FROZEN['PLAN56_F64.json']),reference=dict(path=str(inputs/'REFERENCE_F64_56.json'),content=FROZEN['REFERENCE_F64_56.json']),
  image_binding=dict(path=str(binding_path),content=pin(br_raw)),machine=dict(path=str(machine_path),content=pin(mr_raw)),client=str(CLIENT),client_manifest=dict(path=str(MANIFEST),content=pin(manifest_raw)),
  output=str(a.output/'run-v1/result'),persistent_report=str(a.output/'ORIGINAL_REPORT.json'),worker_report_path=str(a.output/'run-v1/result/REPORT.json'))
 need(not Path(q['output']).exists()and not Path(q['persistent_report']).exists()and not(a.output/'run-v1/process').exists(),'fresh candidate-native execution outputs')
 need(q['limits']==json.loads(raws['REFERENCE_REQUEST.json'])['limits'],'same reference/native resources')
 qb=enc(q);put(a.output/'REQUEST.json',qb)
 for name,raw in raws.items():need((a.frozen/name).read_bytes()==raw,'whole frozen input unchanged after preparation')
 for row in checked+client_rows:need(P.binding(Path(row['path']))==row,'every actual complete new source/client/image input unchanged')
 need(binding_path.read_bytes()==br_raw and machine_path.read_bytes()==mr_raw and MANIFEST.read_bytes()==manifest_raw,'complete input documents unchanged')
 relation=dict(schema='heptatorch.cast14.f64-R5.preparation-relation.v1',status='PASS_PREPARED_WHOLE_FROZEN_REFERENCE_AND_R5',worker_inverse=inverse,reference_report=FROZEN['REFERENCE_F64_56.json'],reference_terminal=FROZEN['REFERENCE_TERMINAL.json'],reference_request=FROZEN['REFERENCE_REQUEST.json'],source_binding=pin(br_raw),machine=pin(mr_raw),client_manifest=pin(manifest_raw),checked_native_input_count=len(checked),checked_client_files=len(client_rows),frozen_inputs=FROZEN,actual_native_execution=False,Torch_execution=False,source_VM_execution=False,original14_limits=br['original14_limits'],runtime_limits=LIMITS)
 put(a.output/'COMPLETE_PREPARATION_RELATION.json',enc(relation))
 report=dict(schema='heptatorch.cast14.f64-R5.preparation-report.v1',status='PASS_PREPARED_COMPLETE_R5_F64_NATIVE56',request=dict(path=str(a.output/'REQUEST.json'),content=pin(qb)),source=SOURCE,image=IMAGE,profile=PROFILE,counts=br['source_counts'],imports=27806,whole64_objects=64,whole_native_inputs=len(checked),whole_client_files=len(client_rows),reference_cases=56,reference_stages=168,prior_reference18878='UNKNOWN_UNCHANGED',actual_reference12930='PASS',complete_worker_inverse=inverse,
  launcher=[str(controls/'RUN_CAST56_ONCE.v1.py'),'--request',str(a.output/'REQUEST.json'),'--request-sha256',pin(qb)['sha256'],'--directory',str(a.output/'run-v1/process')],
  CPU_seconds=time.process_time()-start[1],wall_seconds=time.monotonic()-start[0],limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),native_execution=False,Torch_execution=False,source_VM_execution=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original preparation bounds')
 rb=enc(report);put(a.output/'PREPARATION_REPORT.json',rb)
 print(json.dumps(dict(status=report['status'],report=dict(path=str(a.output/'PREPARATION_REPORT.json'),content=pin(rb)),request=report['request'],CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],native_execution=False)),flush=True)
if __name__=='__main__':main()
