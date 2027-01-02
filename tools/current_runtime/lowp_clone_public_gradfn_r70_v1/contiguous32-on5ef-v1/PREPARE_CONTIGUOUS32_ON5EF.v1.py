#!/usr/bin/env python3
"""Prepare the unchanged contiguous32 cohort on exact5ef; never start a native child."""
import ast,copy,hashlib,importlib.util,json,os,resource,signal,stat,time,traceback
from pathlib import Path
OLD=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/prepared-native-d29-v1")
OUT=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/prepared-native-5ef-v1")
OLD_REQUEST_PIN={"bytes":8671,"sha256":"065150fd8f3dd3e6f4577ecd083c390ccdd24d893f5c382dd9bf5bbaa346919f","git_blob_sha":"155c1e1d1d0d48188602a3b42ce0fe02e8bae486"}
FRESH_BINDING={"content":{"bytes":267497,"git_blob_sha":"67fe0d68dfa94daf5ea8839d25be3369d3bf1a0f","sha256":"f29b0f1530365125f1b365ab1b982a15dbd12f9153f43078284e323ef7a7a715"},"path":"/home/qq/HeptaTorch-work/root-5ef112b3-native-r70-v1/native-binding-v2/NATIVE_IMAGE_BINDING.json"}
FRESH_MACHINE={"content":{"bytes":158018,"git_blob_sha":"67ff4259124eb1c9378af26710189090de5161e8","sha256":"a4f7b82836de344a68cd8cdb0e0f93f8a803f912b6c4149c020bafb74baa9d75"},"path":"/home/qq/HeptaTorch-work/root-5ef112b3-native-r70-v1/machine-controls-v2/result/REPORT.json"}
SOURCE=(16436242,'5ef112b32379cd9759ae1600349c73cae79a4a74c411e75e2d8bfec1a54a8ee6')
PROFILE=(43352,'d1ea4858b8868c1810b9913dc289ed6a4c3be67b43b6b295064fdc8b63856ff2')
IMAGE=(16441344,'73ed148177f72263122b53e19c714803689f57c1664dff85bdba5262e1b7f485')
COUNTS=dict(functions=4727,blocks=45807,instructions=217601,units_planned=64)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary unique input');b=p.read_bytes();need(p.lstat()==s,'complete stable input')
 if w is not None:need(pin(b)==w,'whole fixed input '+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete exclusive write')
 need(read(p)==b,'complete output readback')
def functions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();need(not OUT.exists(),'fresh independent preparation');OUT.mkdir(parents=True)
 report=dict(schema='heptatorch.contiguous32.exact5ef.preparation.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19))
 try:
  qr=read(OLD/'REQUEST.json',OLD_REQUEST_PIN);q=json.loads(qr);need(enc(q)==qr,'exact original canonical request')
  old_worker=read(q['worker']['path'],q['worker']['content']).decode()
  original_files={x['path']:read(x['path'],x['content'])for x in q['control_inputs']}
  helper=next(Path(x)for x in original_files if Path(x).name=='PROC_EXIT_NATIVE_HELPERS.v2.py')
  sp=importlib.util.spec_from_file_location('original_contiguous_protocol_observer',helper);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
  brraw=read(FRESH_BINDING['path'],FRESH_BINDING['content']);mrraw=read(FRESH_MACHINE['path'],FRESH_MACHINE['content']);br=json.loads(brraw);mr=json.loads(mrraw)
  need(br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'original14 and actual new binding')
  need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_counts']==COUNTS,'exact source/profile/image/populations')
  need(br['source_units']==64 and br['completed_native_processes']==65 and len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'fresh complete64/65 bound facts')
  bound=[]
  for x in br['checked_inputs']:
   got=P.binding(Path(x['path']));need(got['content']==x['content']and list(got['physical'])==x['physical'],'all316 complete original physical inputs');bound.append(got)
  need(len({x['path']for x in br['checked_inputs']})==316 and IMAGE[0]<=16777216,'unique316 and original image cap')
  need(mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and mr['native']['sha256']==IMAGE[1]and mr['imported_call_occurrences']==27967 and mr['all64_machine_frames_decoded']is True,'same-image MACHINE64')
  manifest=json.loads(read(q['client_manifest']['path'],q['client_manifest']['content']));client=Path(q['client'])
  need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'fixed whole client16')
  client_files={str(client/'heptatorch'/n):read(client/'heptatorch'/n,w)for n,w in manifest.items()}
  plan=json.loads(read(q['plan']['path'],q['plan']['content']));reference=json.loads(read(q['reference']['path'],q['reference']['content']))
  need(q['cohort']==dict(cases=32,stages=96)and len(plan['cases'])==32 and reference['status']=='PASS_COMPLETE_FIXED_TORCH_CAST_COHORT'and reference['completed_cases']==reference['passed_cases']==32 and reference['completed_stages']==96,'unchanged original32/96 reference')
  need(q['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'original application limits')
  edits=[
   ("IMAGE=(16437248,'7cdfc90a8a76e67b55419179fb5bb661e918699ae63c6cb30430a5bf508af901')","IMAGE="+repr(IMAGE).replace(', ',',')),
   ("SOURCE=(16432593,'d29aab03376124b40e58b67b0856703b7217281cfa08a5da024aa501677a1f30')","SOURCE="+repr(SOURCE).replace(', ',',')),
   ("'heptatorch.exactd29aab03.native65-image-binding.v1'",repr(br['schema'])),
   ("'exact new d29 binding'","'exact new 5ef binding'"),
   ("{'functions':4726,'blocks':45798,'instructions':217561,'units_planned':64}","{'functions':4727,'blocks':45807,'instructions':217601,'units_planned':64}"),
   ("(38146,'d11b4897e961efcebb07014ce793d842a6dd3d38c2a244cd7ee40bbd66a8521a')",repr(PROFILE).replace(', ',',')),
   ("machine['imported_call_occurrences']==27960","machine['imported_call_occurrences']==27967")]
  worker=old_worker
  for old,new in edits:need(worker.count(old)==1,'exact one full identity edit');worker=worker.replace(old,new,1)
  undo=worker
  for old,new in reversed(edits):need(undo.count(new)==1,'exact one reverse identity edit');undo=undo.replace(new,old,1)
  need(undo==old_worker,'whole worker inverse');compile(worker,'CONTIGUOUS32_WORKER.5ef.v1.py','exec')
  before_funcs=functions(old_worker);after_funcs=functions(worker);need(set(before_funcs)==set(after_funcs),'unchanged function set')
  preserved=[n for n in before_funcs if n!='main'];need(len(preserved)==6 and all(before_funcs[n]==after_funcs[n]for n in preserved),'all six nonmain functions byte-identical')
  for stale in('d29aab03','16432593','7cdfc90a','4726','45798','217561','27960','d11b4897'):
   need(stale not in worker,'no stale worker identity')
  nq=copy.deepcopy(q)
  mappings={q['image_binding']['path']:FRESH_BINDING,q['machine']['path']:FRESH_MACHINE}
  controls=OUT/'casts-controls';inputs=OUT/'inputs'
  for row in q['control_inputs']:
   p=Path(row['path'])
   if p.is_relative_to(OLD):
    target=OUT/p.relative_to(OLD);put(target,original_files[row['path']]);mappings[row['path']]=dict(path=str(target),content=row['content'])
  worker_path=controls/'CONTIGUOUS32_WORKER.5ef.v1.py';put(worker_path,worker.encode())
  wi=dict(schema='heptatorch.contiguous32.whole-worker-d29-to5ef-inverse.v1',before=old_worker,after=worker,before_pin=pin(old_worker.encode()),after_pin=pin(worker.encode()),edits=[dict(before=a,after=b)for a,b in edits],all_seven_identity_edits_forward_and_reverse_equal=True,unchanged_nonmain_functions=preserved,ordinary_API_and_numerical_and_wire_algorithms_unchanged=True,native_executed=False)
  wi_path=controls/'COMPLETE_5EF_WORKER_IDENTITY_INVERSE.json';wi_raw=enc(wi);put(wi_path,wi_raw)
  nq['control_inputs']=[mappings.get(x['path'],x)for x in q['control_inputs']]+[dict(path=str(wi_path),content=pin(wi_raw))]
  nq['worker']=dict(path=str(worker_path),content=pin(worker.encode()));nq['image_binding']=FRESH_BINDING;nq['machine']=FRESH_MACHINE
  for name in('plan','reference'):nq[name]=mappings[nq[name]['path']]
  nq['output']=str(OUT/'run-v1'/'result');nq['persistent_report']=str(OUT/'run-v1'/'ORIGINAL_REPORT.json');nq['worker_report_path']=str(OUT/'run-v1'/'result'/'REPORT.json')
  changed_keys=[k for k in q if q[k]!=nq[k]]
  allowed=['control_inputs','image_binding','machine','output','persistent_report','plan','reference','worker','worker_report_path']
  need(sorted(changed_keys)==allowed,'exact identity/path-only request changes')
  rq=copy.deepcopy(nq)
  for k in changed_keys:rq[k]=q[k]
  need(enc(rq)==qr,'complete original request inverse')
  nr=enc(nq);put(OUT/'REQUEST.json',nr)
  ri=enc(dict(schema='heptatorch.contiguous32.whole-request-d29-to5ef-inverse.v1',before=qr.decode(),after=nr.decode(),before_pin=pin(qr),after_pin=pin(nr),changes=[dict(key=k,before=q[k],after=nq[k])for k in changed_keys],unchanged_fields=[k for k in q if k not in changed_keys],whole_forward_reverse_equal=True,no_arithmetic_or_observer_change=True,native_executed=False));put(OUT/'COMPLETE_REQUEST_INVERSE.json',ri)
  need(read(OLD/'REQUEST.json',OLD_REQUEST_PIN)==qr and read(q['worker']['path'],q['worker']['content']).decode()==old_worker,'original controls unchanged')
  for p,b in original_files.items():need(read(p)==b,'all original complete inputs unchanged')
  for p,b in client_files.items():need(read(p)==b,'all client16 unchanged')
  need(read(FRESH_BINDING['path'])==brraw and read(FRESH_MACHINE['path'])==mrraw,'fresh binding and machine unchanged')
  for x in bound:need(P.binding(Path(x['path']))==x,'all316 bound inputs unchanged after')
  for x in nq['control_inputs']:read(x['path'],x['content'])
  need(time.monotonic()-start<15,'same absolute preparation deadline')
  report.update(status='PASS_IDENTITY_ONLY_COMPLETE_CONTIGUOUS32_ON5EF_PREPARATION',request=pin(nr),worker=pin(worker.encode()),worker_inverse=pin(wi_raw),request_inverse=pin(ri),binding=pin(brraw),machine=pin(mrraw),complete_bound_inputs=316,unchanged_nonmain_functions=preserved,exact_worker_identity_edits=len(edits),exact_request_changed_keys=changed_keys,source=SOURCE,profile=PROFILE,image=IMAGE,source_counts=COUNTS,original_cohort=q['cohort'],original_application_limits=q['limits'],all_original32_reference_client_and_algorithms_unchanged=True)
 except BaseException as exc:
  report.update(failure=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()));raise
 finally:
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(OUT/'PREPARATION_REPORT.json',enc(report))
 print(json.dumps({k:report[k]for k in('status','request','worker','CPU_seconds','wall_seconds')}))
if __name__=='__main__':main()
