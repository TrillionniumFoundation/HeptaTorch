#!/usr/bin/env python3
"""Run all unchanged original F64 SGD32 cases against the exact complete-provenance actual fixed32 reference."""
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
  ref=read(HERE/'reference/fixed32.json');need(pin(ref)==dict(bytes=613362,sha256='97b3b89c3149ae302967596be17cd80462c303f9d0d56c06d4a943e982865033'),'whole original actual fixed32 reference')
  proof_raw=read(HERE/'reference/fixed32-readback-authority.json');need(pin(proof_raw)==dict(bytes=6769,sha256='456a1c7c091e3ff2cd0be6b586333db7d63e96e9ab42e49c45c1174ba4e6a10e'),'complete original119 independent readback authority')
  cases_raw=read(HERE/'repository/tests/typed_training_optimizer_application_v1/cases.json');need(pin(cases_raw)==dict(bytes=12759,sha256='ca522b8d24b96d0fee3f01fd2d5fb7c5ed7fb450954ec517c76d25024cec5485'),'whole unchanged original32 population')
  cases=json.loads(cases_raw)['cases'];need(len(cases)==32,'all original32 cases')
  spec=importlib.util.spec_from_file_location('actual_original9586',HERE/'process.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  authority=a.output/'native-authority';authority.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(HERE/'repository/tests/typed_training_optimizer_application_v1/run.py'),'--mode','native','--repo',str(HERE/'repository'),'--build',str(a.paired/'native-first'),'--source-sha256',SOURCE,'--reference',str(HERE/'reference/fixed32.json'),'--output',str(a.output/'native')]
  save(authority/'request-intent.json',dict(argv=argv,cwd=str(HERE),timeout_seconds=1200))
  inspect.signature(P.execute).bind(argv,authority,1200,cwd=HERE,mirror_stderr=True)
  r=P.execute(argv,authority,1200,cwd=HERE,mirror_stderr=True);stages.append(r)
  need(r==json.loads(read(authority/'runner.json')) and r['argv']==argv and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('error') and not r.get('execution_error') and not r.get('timed_out') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('cleanup_errors'),'entire original supervisor terminal')
  for channel in ('stdout','stderr'):need(hash_file(authority/('runner.'+channel))==dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']),'complete original stage stream')
  report_raw=read(a.output/'native/report.json');q=json.loads(report_raw)
  after=build_admit(a.paired,a.execution_lock,a.execution_lock_sha256);save(a.output/'complete-admission-after.json',after);need(before==after and source_admit(a.source_index_sha256)==source_pin and read(HERE/'reference/fixed32.json')==ref and read(HERE/'repository/tests/typed_training_optimizer_application_v1/cases.json')==cases_raw,'all entire inputs unchanged')
  need(q['cases']==q['full_population']==len(q['rows'])==32 and q['selected_indices']==list(range(32)) and [x['name'] for x in q['rows']]==[x['name'] for x in cases],'all and only original32 ordered cases')
  good=r['exit_code']==0 and q['status']=='PASS' and not q['failed'] and all(x['status']=='PASS' and x['error'] is None and not x['differences'] and not x.get('finish_error') and not x.get('cleanup_errors') for x in q['rows'])
  if good:
   need(q['frames']==4138 and q['complete_owner_endpoints']==8276,'entire unchanged original32 frame denominator')
   need(all(len(x['steps'])==3 and len(x['held'])==3 and x['native_exit_code']==0 and x['phase']=='release' and x['complete_owner_lifetime']['counts']==[0,1,0,0,0,1,0,0] for x in q['rows']),'all96 actual backward/update/held rounds and each final descriptor-page lifetime')
  result=dict(status='PASS_TRAINING_JOINT3368_ORIGINAL32_FIXED_REFERENCE' if good else 'FAIL_PRESERVED_TRAINING_JOINT3368_ORIGINAL32',source=before['source'],native=before['native'],original_driver_unchanged=True,original_case_source=pin(cases_raw),original_reference=pin(ref),source_index=source_pin,actual_process=r,native_report=pin(report_raw),cases=q['cases'],passed=sum(x['status']=='PASS' for x in q['rows']),failed=q['failed'],frames=q['frames'],complete_Owner_endpoints=q['complete_owner_endpoints'],differences=sum(len(x['differences']) for x in q['rows']),errors=[x['error'] for x in q['rows'] if x['error']],fresh_fixed32_job='1a2852c7f79-774e-2b0f',fresh_fixed32_status='PASS_COMPLETE_FIXED_TORCH32_SGD_AND_FULL_CUSTODY',fresh_fixed32_original11_and_119_pure_reader='1a28546abec-774e-2bd4',fresh_reference_has_complete_custody=True,historical_UNKNOWN_job_preserved='1a2850f95b7-774e-2a0e',new_Torch_executed=False,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
  return int(not good)
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_TRAINING_JOINT3368_ORIGINAL32_CONTROLLER',error=traceback.format_exc(),stages=stages,new_Torch_executed=False,old_qualification_transferred=False);save(a.output/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
if __name__=='__main__':raise SystemExit(main())
