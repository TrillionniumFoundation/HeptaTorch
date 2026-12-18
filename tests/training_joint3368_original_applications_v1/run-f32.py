#!/usr/bin/env python3
"""Run the unchanged original F32 application on the exact training_joint3368 image."""
import argparse,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'
IMAGE='8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary whole input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'complete stable bytes');return b
def hash_file(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary streamed complete input');h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 z=p.lstat();need(n==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'all streamed input bytes stable')
 return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def source_admit(index_sha):
 raw=read(HERE/'source-index.json');need(pin(raw)['sha256']==index_sha,'external complete source index');index=json.loads(raw)
 actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
 need(actual==set(index['files'])|{'source-index.json'},'all and only original source')
 for name,w in index['files'].items():need(hash_file(HERE/name)==w and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'every complete source byte and mode')
 for row in json.loads(read(HERE/'original-sources.json'))['files']:
  need(hash_file(HERE/row['path'])=={k:row[k] for k in ('bytes','sha256')},'unchanged original source whole pin')
 return pin(raw)
def build_admit(paired,profile,profile_sha256):
 source=read(HERE/'cold3368/admission.py')
 need(pin(source)==dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'),'whole independent training_joint3368 admission source')
 spec=importlib.util.spec_from_file_location('exact_training_joint3368_original_application_build',HERE/'cold3368/admission.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 return module.admit(paired,profile,profile_sha256)
def complete_controller_inverse():
 name=Path(__file__).name;declaration=json.loads(read(HERE/'controllers-inverse.json'))['controllers'][name]
 basis=read(HERE/declaration['basis_path']);current=read(Path(__file__).resolve())
 need(pin(basis)==declaration['basis'] and pin(current)==declaration['derived'],'whole original and current application controller')
 inverse=current
 for edit in reversed(declaration['edits']):
  before,after=edit['before'].encode(),edit['after'].encode();need(inverse.count(after)==edit['count'],'complete application controller inverse context');inverse=inverse.replace(after,before)
 need(inverse==basis,'complete original application controller inverse')
 return dict(basis=pin(basis),derived=pin(current),whole_original_controller_inverse=True)
def main():
 complete_controller_inverse()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated original native application')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--paired',type=Path,required=True);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--execution-lock',type=Path,required=True);p.add_argument('--execution-lock-sha256',required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);stages=[]
 try:
  source_pin=source_admit(a.source_index_sha256);before=build_admit(a.paired,a.execution_lock,a.execution_lock_sha256);save(a.output/'complete-admission-before.json',before)
  ref=read(HERE/'reference/reference-report.json');need(pin(ref)==dict(bytes=31648,sha256='d43d23f4967db8e5b334150b50c06a41be55bcb37cd93fd79e765fa7c0021353'),'whole original fixed F32 reference')
  spec=importlib.util.spec_from_file_location('actual_original9586',HERE/'process.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  authority=a.output/'native-authority';authority.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(HERE/'repository/tests/typed_training_f32_application_v1/run.py'),'--mode','native','--repo',str(HERE/'repository'),'--build',str(a.paired/'native-first'),'--source-sha256',SOURCE,'--reference',str(HERE/'reference/reference-report.json'),'--output',str(a.output/'native')]
  save(authority/'request-intent.json',dict(argv=argv,cwd=str(HERE),timeout_seconds=900))
  inspect.signature(P.execute).bind(argv,authority,900,cwd=HERE,mirror_stderr=True)
  r=P.execute(argv,authority,900,cwd=HERE,mirror_stderr=True);stages.append(r)
  need(r==json.loads(read(authority/'runner.json')) and r['argv']==argv and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('error') and not r.get('execution_error') and not r.get('timed_out') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('cleanup_errors'),'entire original supervisor terminal')
  for channel in ('stdout','stderr'):need(hash_file(authority/('runner.'+channel))==dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']),'complete original stage stream')
  report_raw=read(a.output/'native/report.json');q=json.loads(report_raw)
  after=build_admit(a.paired,a.execution_lock,a.execution_lock_sha256);save(a.output/'complete-admission-after.json',after);need(before==after and source_admit(a.source_index_sha256)==source_pin and read(HERE/'reference/reference-report.json')==ref,'all entire inputs unchanged')
  good=r['exit_code']==0 and q['status']=='PASS' and q['error'] is None and not q['differences'] and not q.get('finish_error') and not q.get('cleanup_errors')
  if good:need(len(q['steps'])==3 and len(q['held'])==6 and sum(len(x['forward']) for x in q['steps'])==18 and q['frames']==234 and q['complete_Owner_endpoints']==468 and q['native_exit_code']==0 and q['complete_owner_lifetime']['counts']==[0,1,0,0,0,1,0,0],'entire original finite training application denominator and final descriptor-page lifetime')
  result=dict(status='PASS_TRAINING_JOINT3368_ORIGINAL_F32_THREE_STEP_APPLICATION' if good else 'FAIL_PRESERVED_TRAINING_JOINT3368_ORIGINAL_F32_APPLICATION',source=before['source'],native=before['native'],original_driver_unchanged=True,original_reference=pin(ref),source_index=source_pin,actual_process=r,native_report=pin(report_raw),steps=len(q['steps']),held_gradients=len(q['held']),forward_stages=sum(len(x['forward']) for x in q['steps']),frames=q['frames'],complete_Owner_endpoints=q['complete_Owner_endpoints'],differences=q['differences'],error=q['error'],new_Torch_executed=False,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
  return int(not good)
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_TRAINING_JOINT3368_F32_APPLICATION_CONTROLLER',error=traceback.format_exc(),stages=stages,new_Torch_executed=False,old_qualification_transferred=False);save(a.output/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
if __name__=='__main__':raise SystemExit(main())
