#!/usr/bin/env python3
"""Bind the prepared direct public graph12 checker to one actual exact5ef image; never execute native."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,stat,time,traceback
from pathlib import Path
FROZEN={"NATIVE_GRAPH12.template.v1.py":{"bytes":14788,"sha256":"ddc6d4123d90f9081c11d5c30f750178d77ab4f955df068064e2b9b93221cacc","git_blob_sha":"14bfe735225cdf5eda8d999ff720a9502d211bfa"},"GRAPH_SCENARIO.native.v2.py":{"bytes":8047,"sha256":"3378bfa9a2a89873a3c92f808c9a9bee44d2761a9d9c661763388dec0f60bb79","git_blob_sha":"1f46a313eb5b2fbaebda08cf18b75a0d52b578cf"},"RUN_GRAPH12_ONCE.v1.py":{"bytes":4588,"sha256":"659658b53857341d3499d85e7634b2983340aef49739382a55039af84cc85e6b","git_blob_sha":"5a0c91f813f14aa1a3299acef7384a4d511c2ef4"},"PROC_EXIT_PIPE_SUPERVISOR.v3.py":{"bytes":15445,"sha256":"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0","git_blob_sha":"2669a64343eb0250bd0f12b32675a33fb62853d5"},"PROC_EXIT_NATIVE_HELPERS.v2.py":{"bytes":43508,"sha256":"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13","git_blob_sha":"3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73"},"SUM_COMMON.py":{"bytes":4826,"sha256":"39f3d5d163822a40bbc0a2cace5e9333f8b7a2e558c30d7fb1c0a44af6f3ef30","git_blob_sha":"d9512067820a78a4d6912281986686a679829ad5"},"PLAN12.json":{"bytes":9808,"sha256":"a0f3996928d15dd20f0bd1b93ad3dee7ce91dbea40c0719b2ac6572762ce694f","git_blob_sha":"c32c70b4eba5cd7f047e753350bceae0e22a3118"},"REFERENCE_GRAPH12.json":{"bytes":135105,"sha256":"7530abede3be1037f282286f9e9bfc939fb36fd5bc1ca031b3bba34455f25eb6","git_blob_sha":"ec631b4300db607158a36ce9d49cf405f0b90828"},"REFERENCE_TERMINAL.json":{"bytes":2965,"sha256":"98ff4c2da87233c7a9a6509853cf19560b8ffb56f61bb89e0e51238bfb2a1168","git_blob_sha":"4a33dddd1a5997711f883cfdcca0aeef26eb7e77"},"REFERENCE_REQUEST.json":{"bytes":5013,"sha256":"8c9bd5181e7cc1ac33ec4e0e0473ee502d1ed22151b780b9d4967620dd057527","git_blob_sha":"716f5c4725c6ce926ee8b69a128ba918932da915"},"COMPLETE_SCENARIO_INVERSE.v2.json":{"bytes":18046,"sha256":"f9d566e8ff9daf5d25806494be3f3ca042703b6d406eee2a3d13b56f927749ab","git_blob_sha":"a073eb59568357e943953e119b600b5aaab67990"},"COMPLETE_WORKER_INVERSE.template.v1.json":{"bytes":71877,"sha256":"09fb3156d2f0894c5c27a610e28bb54a86397e047607d4fc4694e54a81ac75e1","git_blob_sha":"2153efef3709c4a734a673c0b5b10b947ded7387"}}
SOURCE=(16436242,'5ef112b32379cd9759ae1600349c73cae79a4a74c411e75e2d8bfec1a54a8ee6')
PROFILE=(43352,'d1ea4858b8868c1810b9913dc289ed6a4c3be67b43b6b295064fdc8b63856ff2')
COUNTS=dict(functions=4727,blocks=45807,instructions=217601,units_planned=64)
CLIENT=Path('/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/client-v1/client')
CLIENT_MANIFEST=CLIENT.parent/'CLIENT16_MANIFEST.json'
CLIENT_MANIFEST_PIN=dict(bytes=3088,sha256='c83b17da24e2add394783be0719157b5e2bec066805a05c9528b14515e668bc6',git_blob_sha='6e052f68d0b240f9e3855105984f6d3002ca9cee')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary unique input');b=p.read_bytes();need(p.lstat()==s,'complete stable input')
 if w is not None:need(pin(b)==w,'complete fixed input '+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'complete output reread')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in('binding','machine','frozen','output'):ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),'fresh independent graph12 preparation output')
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True)
 report=dict(schema='heptatorch.public-graph12.prepare-on5ef.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456))
 try:
  frozen={n:read(a.frozen/n,w)for n,w in FROZEN.items()}
  for n,b in frozen.items():
   if n.endswith('.py'):ast.parse(b);compile(b,str(a.frozen/n),'exec')
  helper=a.frozen/'PROC_EXIT_NATIVE_HELPERS.v2.py';sp=importlib.util.spec_from_file_location('original_graph_protocol_observer',helper);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
  brraw=read(a.binding);mrraw=read(a.machine);br=json.loads(brraw);mr=json.loads(mrraw)
  need(br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'actual binding and original14 caps')
  need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE and br['source_counts']==COUNTS,'exact source5ef/profile/counts')
  need(br['source_units']==64 and br['completed_native_processes']==65 and len(br['whole64_objects'])==64 and len(br['checked_inputs'])==316 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'complete fresh native65 and source population')
  need(len({r['path']for r in br['checked_inputs']})==316,'unique complete checked inputs')
  bound=[]
  for x in br['checked_inputs']:
   got=P.binding(Path(x['path']));need(got['content']==x['content']and list(got['physical'])==x['physical'],'all316 actual fixed physical inputs');bound.append(got)
  image=br['image']['content'];need(image['bytes']<=16777216 and mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and mr['native']['sha256']==image['sha256']and mr['imported_call_occurrences']==27967 and mr['all64_machine_frames_decoded']is True,'same-image complete machine64 and original image cap')
  manifest_raw=read(CLIENT_MANIFEST,CLIENT_MANIFEST_PIN);manifest=json.loads(manifest_raw)
  need(len(manifest)==16 and set(manifest)=={p.relative_to(CLIENT/'heptatorch').as_posix()for p in(CLIENT/'heptatorch').rglob('*.py')},'whole unchanged candidate client16')
  for name,w in manifest.items():read(CLIENT/'heptatorch'/name,w)
  reference=json.loads(frozen['REFERENCE_GRAPH12.json']);rt=json.loads(frozen['REFERENCE_TERMINAL.json']);plan=json.loads(frozen['PLAN12.json'])
  need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_GRAPH_COHORT'and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==36,'actual complete new fixed reference')
  need(rt['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and rt['worker_report']==pin(frozen['REFERENCE_GRAPH12.json'])and rt['exit_code']==0 and rt['stdout_EOF']is True and rt['stderr_EOF']is True and rt['cleanup_complete']is True,'strict original reference terminal')
  need([x['case']for x in plan['cases']]==[9,10,11,12,14,23,24,25,26,28,30,32]and all(enc(x)==enc(y['spec'])for x,y in zip(plan['cases'],reference['cases'])),'complete fixed12 fixtures')
  before=frozen['NATIVE_GRAPH12.template.v1.py'].decode();worker=before;edits=[]
  for old,new in(("IMAGE=(0,'UNBOUND_FRESH_NATIVE_IMAGE')","IMAGE="+repr((image['bytes'],image['sha256']))),("BINDING_SCHEMA='UNBOUND_FRESH_NATIVE_BINDING'","BINDING_SCHEMA="+repr(br['schema']))):
   need(worker.count(old)==1,'one whole identity assignment');worker=worker.replace(old,new,1);edits.append(dict(before=old,after=new))
  undo=worker
  for e in reversed(edits):need(undo.count(e['after'])==1,'one inverse identity');undo=undo.replace(e['after'],e['before'],1)
  need(undo==before,'complete two-assignment worker inverse');compile(worker,'NATIVE_GRAPH12.v1.py','exec')
  controls=a.output/'controls';inputs=a.output/'inputs'
  for name,b in frozen.items():
   if name.startswith('REFERENCE_')or name=='PLAN12.json':put(inputs/name,b)
   elif name!='NATIVE_GRAPH12.template.v1.py':put(controls/name,b)
  worker_path=controls/'NATIVE_GRAPH12.v1.py';put(worker_path,worker.encode())
  inverse=enc(dict(schema='heptatorch.public-graph12.exact-worker-binding-inverse.v1',before=before,after=worker,before_pin=pin(before.encode()),after_pin=pin(worker.encode()),edits=edits,complete_forward_and_reverse_equal=True,all_algorithm_function_bodies_unchanged=True,source=SOURCE,profile=PROFILE,native_executed=False))
  inverse_path=controls/'COMPLETE_FRESH_IDENTITY_INVERSE.json';put(inverse_path,inverse)
  def item(p):return dict(path=str(p),content=pin(read(p)))
  control_paths=[p for p in sorted(controls.iterdir())if p!=worker_path]+list(sorted(inputs.iterdir()))+[a.binding,a.machine,CLIENT_MANIFEST]
  q=dict(schema='heptatorch.tensor-casts14.once-request.v1',kind='candidate-native',cohort=dict(cases=12,stages=36),cohort_name=reference['cohort'],ordinary_public_API_only=True,limits=LIMITS,
         worker=item(worker_path),control_inputs=[item(p)for p in control_paths],client=str(CLIENT),client_manifest=item(CLIENT_MANIFEST),image_binding=item(a.binding),machine=item(a.machine),
         plan=item(inputs/'PLAN12.json'),reference=item(inputs/'REFERENCE_GRAPH12.json'),reference_terminal=item(inputs/'REFERENCE_TERMINAL.json'),
         output=str(a.output/'run-v1'/'result'),persistent_report=str(a.output/'run-v1'/'ORIGINAL_REPORT.json'),worker_report_path=str(a.output/'run-v1'/'result'/'REPORT.json'),
         expected_worker_status='PASS_COMPLETE_NATIVE_GRAPH_COHORT')
  qr=enc(q);put(a.output/'REQUEST.json',qr)
  need(read(a.binding)==brraw and read(a.machine)==mrraw and read(CLIENT_MANIFEST)==manifest_raw,'binding/machine/client manifest unchanged')
  for x in bound:need(P.binding(Path(x['path']))==x,'all316 complete source/image inputs unchanged after preparation')
  for n,b in frozen.items():need(read(a.frozen/n)==b,'all frozen controls unchanged')
  report.update(status='PASS_COMPLETE_GRAPH12_FRESH_NATIVE_BINDING_PREPARATION',request=pin(qr),worker=pin(worker.encode()),binding=pin(brraw),machine=pin(mrraw),complete_identity_inverse=pin(inverse),runtime=SOURCE,profile=PROFILE,counts=COUNTS,checked_inputs=316,original_limits_unchanged=True,reference_cases=12,reference_stages=36,all_observation_algorithms_preserved=True)
 except BaseException as exc:
  report.update(failure=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()));raise
 finally:
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
  put(a.output/'REPORT.json',enc(report))
 print(json.dumps({k:report[k]for k in('status','request','worker','CPU_seconds','wall_seconds')}))
if __name__=='__main__':main()
