#!/usr/bin/env python3
"""Prepare, but never execute, the fixed twelve-case public regression on the new C8 view repair."""
import argparse,ast,copy,hashlib,importlib.util,json,os,resource,signal,time,traceback
from pathlib import Path
V=Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1')
R=Path('/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1')
OLD=Path('/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-controls-v1')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1')
EXACT={
'old_request':(OLD/'REQUEST.json',6180,'69b2b56abcc040f748c256bec6c4c849235d2c39afe68750cd138dbaa918151b'),
'old_worker':(OLD/'CHECK_NATIVE_BACKWARD12.composed.v1.py',17338,'45833bbd9cc8dede185ae00e33c62507907ee6798f26423636b30503219431f1'),
'worker':(V/'controls/CHECK_NATIVE_BACKWARD12.C8_VIEW.v3.py',22669,'ee9edeca9a98352d4887fc8ac7199b2b69cbb9741d4a2292db9b4ee7febd65c4'),
'worker_relation':(V/'controls/CHECK_NATIVE_BACKWARD12.C8_VIEW.v3.RELATION.json',53798,'f52159d00b9d4b5a0ab9c894023a4396c1c0315c15f2d6600eaa4805c5e175a8'),
'image_binding':(R/'native-binding-v1/NATIVE_IMAGE_BINDING.json',265333,'686cfc665a873a7e81502bd21675cb8ca65f4588c11aebc97ff1688e21af6ce2'),
'machine':(R/'machine-v1/controls/result/REPORT.json',152370,'ab04a74085d248737a3f60ee3a8ff6b1132e6bb5bce9b6ba343c8fc884f7f2ae'),
'client_manifest':(CLIENT/'CLIENT16_MANIFEST.json',3088,'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d')}
IMAGE=(16535552,'3b116ae68566479827faffa4eb06b7cef6b22f33369eba2fc7de2e79f35d10fa')
NAMES=('RUN_NATIVE_BACKWARD12_ONCE.v1.py','SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PLAN_BACKWARD12.v1.json','FIXED_REFERENCE12_REPORT.json')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only record');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete output readback')
def load(p):
 sp=importlib.util.spec_from_file_location('_view_bind_'+p.name.replace('.','_'),p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def body(source,name):
 tree=ast.parse(source);found=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==name];need(len(found)==1,'one complete function '+name);f=found[0];return''.join(source.splitlines(keepends=True)[f.lineno-1:f.end_lineno])
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--result',type=Path,required=True);ap.add_argument('--persistent-report',type=Path,required=True);a=ap.parse_args()
 need(all(p.is_absolute()for p in(a.output,a.result,a.persistent_report)),'explicit absolute new output paths')
 need(not a.output.exists()and not a.result.exists()and not a.persistent_report.exists(),'distinct never-executed output identity')
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError('original fifteen-second source preparation bound')
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15);t=time.monotonic();cpu=time.process_time()
 a.output.mkdir(parents=True,exist_ok=False);report=dict(status='FAIL',native_executed=False,VM_executed=False,Torch_executed=False,application_qualification_inherited=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19));raw={};bound=[];C=None
 try:
  for name,(p,n,h)in EXACT.items():
   b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==(n,h),'whole exact '+name);raw[name]=b
  old=json.loads(raw['old_request']);new=copy.deepcopy(old)
  W=load(EXACT['worker'][0]);C=W.load(old,'SUM_COMMON.py');P=W.load(old,'PROC_EXIT_NATIVE_HELPERS.v2.py')
  for name,(p,_,_)in EXACT.items():bound.append(C.binding(p,pin(raw[name])))
  need(old['limits']==C.LIMITS and old['cohort']==dict(cases=12,stages=48)and old['kind']=='candidate-native','unchanged original12 limits')
  need(body(raw['old_worker'].decode(),'run_case')==body(raw['worker'].decode(),'run_case'),'complete original application/bit comparison function unchanged')
  wb=raw['worker'].decode();compile(wb,str(EXACT['worker'][0]),'exec')
  need(W.SOURCE==(16395548,'3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b')and W.PROFILE==(25160,'367c5e72f88925a79afb05f649e9d01830ccda57eea2266a7177b0e12cbf905d')and W.COUNTS==dict(functions=4715,blocks=45700,instructions=217090,units_planned=64)and W.IMPORTED_CALLS==27806,'exact worker candidate metadata')
  br=json.loads(raw['image_binding']);machine=json.loads(raw['machine'])
  need(br['schema']=='heptatorch.integrated3c6fc5a6.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual new complete binding')
  need(P.strict_equal(br['original14_limits'],P.ORIGINAL14),'all original fourteen limits unchanged')
  need(W.content_pair(br['runtime']['content'])==W.SOURCE and W.content_pair(br['profile']['content'])==W.PROFILE and br['source_counts']==W.COUNTS,'whole source/profile/population')
  need(W.content_pair(br['image']['content'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'actual new image')
  need(len(br['checked_inputs'])==316 and len({x['path']for x in br['checked_inputs']})==316,'all original316 complete source/native roles')
  for x in br['checked_inputs']:
   p=Path(x['path']);got=P.binding(p);need(got['content']==x['content']and list(got['physical'])==x['physical'],'whole current physical input');bound.append(C.binding(p,x['content']))
  pp=Path(br['profile']['path']);profile=json.loads(pp.read_bytes())
  package_paths={str(pp.parent/n)for n in profile['files']}|{str(pp),str(pp.parent/profile['builder']['path']),str(pp.parent/profile['stack_inspector']['path'])}
  need(len(package_paths)==113 and package_paths<={x['path']for x in br['checked_inputs']},'whole113 source closure')
  need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['native']['bytes']==IMAGE[0]and machine['imported_call_occurrences']==27806 and machine['all64_machine_frames_decoded']is True,'actual complete same-image machine64')
  client=CLIENT/'client';manifest=json.loads(raw['client_manifest']);need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'whole client16')
  for n,w in manifest.items():bound.append(C.binding(client/'heptatorch'/n,w))
  W._check_fallback_client_sources(C,client)
  controls=[];copied={}
  for name in NAMES:
   matches=[x for x in old['control_inputs']if Path(x['path']).name==name];need(len(matches)==1,'one original control '+name);row=matches[0];p=Path(row['path']);b=p.read_bytes();need(pin(b)==row['content'],'whole original control '+name);bound.append(C.binding(p,row['content']))
   dest=a.output/name;put(dest,b);copied[name]=dict(path=str(dest),content=pin(b));controls.append(copied[name])
  need(json.loads((a.output/'PLAN_BACKWARD12.v1.json').read_bytes())['cases']==json.loads(Path(old['plan']['path']).read_bytes())['cases'],'all fixed cases unchanged')
  for key in('image_binding','machine','client_manifest'):
   row=dict(path=str(EXACT[key][0]),content=pin(raw[key]));new[key]=row;controls.append(row)
  dest=a.output/'CHECK_NATIVE_BACKWARD12.C8_VIEW.v3.py';put(dest,raw['worker'])
  new.update(worker=dict(path=str(dest),content=pin(raw['worker'])),control_inputs=controls,client=str(client),
    image_binding_schema=br['schema'],checked_inputs_count=len(br['checked_inputs']),expected_image=dict(bytes=IMAGE[0],sha256=IMAGE[1]),
    plan=copied['PLAN_BACKWARD12.v1.json'],reference=copied['FIXED_REFERENCE12_REPORT.json'],
    output=str(a.result),persistent_report=str(a.persistent_report),worker_report_path=str(a.result/'REPORT.json'))
  changes=[dict(key=k,before=old[k],after=new[k])for k in sorted(old)if enc(old[k])!=enc(new[k])]
  allowed={'worker','control_inputs','client','image_binding','machine','client_manifest','image_binding_schema','checked_inputs_count','expected_image','plan','reference','output','persistent_report','worker_report_path'}
  need(set(old)==set(new)and{k for k in old if enc(old[k])!=enc(new[k])}<=allowed,'only explicit identity and output request changes')
  inverse=copy.deepcopy(new)
  for change in changes:need(enc(inverse[change['key']])==enc(change['after']),'exact inverse after');inverse[change['key']]=change['before']
  need(enc(inverse)==raw['old_request'],'whole original request byte inverse')
  new_bytes=enc(new);put(a.output/'REQUEST.json',new_bytes)
  relation=dict(schema='heptatorch.view-backward12.exact-request-derivation.v1',original_raw=raw['old_request'].decode(),candidate_raw=new_bytes.decode(),original_content=pin(raw['old_request']),candidate_content=pin(new_bytes),changes=changes,complete_run_case_unchanged=True,whole_original_request_inverse=True,original_reference_and_case_bytes_unchanged=True,all_original_resources_unchanged=True)
  put(a.output/'COMPLETE_REQUEST_RELATION.json',enc(relation))
  final=[C.binding(Path(x['path']))for x in bound];need(final==bound,'whole all inputs and physical identities reread')
  report.update(status='PASS_COMPLETE_NEW_BACKWARD12_REQUEST_PREPARATION_ONLY',new_request=dict(path=str(a.output/'REQUEST.json'),content=pin(new_bytes)),
    request_relation=dict(path=str(a.output/'COMPLETE_REQUEST_RELATION.json'),content=pin(enc(relation))),input_bindings_before=bound,input_bindings_after=final,
    all_original_run_case_bytes_unchanged=True,all_original_case_and_reference_bytes_unchanged=True,all_original_resources_unchanged=True,
    worker=pin(raw['worker']),output_files={p.name:pin(p.read_bytes())for p in sorted(a.output.iterdir())if p.is_file()},
    launch_argv=['/usr/bin/python3','-I','-S','-B',str(a.output/'RUN_NATIVE_BACKWARD12_ONCE.v1.py'),'--request',str(a.output/'REQUEST.json'),'--request-sha256',pin(new_bytes)['sha256'],'--directory',str(a.result.parent/'process')])
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t)
 if report['CPU_seconds']>10 or report['wall_seconds']>15:report['semantic_status_before_resource_check']=report['status'];report['status']='FAIL_ORIGINAL_RESOURCE_BOUND'
 put(a.output/'PREPARATION_REPORT.json',enc(report));signal.setitimer(signal.ITIMER_REAL,0)
 print(json.dumps({k:report.get(k)for k in('status','new_request','request_relation','CPU_seconds','wall_seconds','launch_argv','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
