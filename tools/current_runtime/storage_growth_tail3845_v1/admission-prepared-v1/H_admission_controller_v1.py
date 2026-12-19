"""Materialize exact reader sources, then run the unchanged standalone J under1200."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1')
PRODUCTION=Path('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1')
PREVIOUS=Path('/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1')
PREVIOUS_J=Path('/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1')
BASIS=Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis')
CANONICAL=BASIS.parent.parent/'canonical800.hepta'
SOURCE=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
NATIVE=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67')
LOCK=dict(bytes=36026,sha256='b40dff9208b61d7d2e5b5f5c039bd7ccd86f7f4333286bd7ee4a400646a09480')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete written bytes')
def main():
 os.umask(0o022);payload=json.load(sys.stdin);need(set(payload)=={'files'},'exact bounded transport')
 supplied=payload['files'];lock_raw=supplied['source-lock.json'].encode();need(pin(lock_raw)==LOCK,'whole fixed175 source lock')
 rows=json.loads(lock_raw)['files'];expected={r['path']:r for r in rows};need(len(expected)==174,'all174 frozen members')
 need(set(supplied)=={n for n in expected if not n.startswith(('runtime/','basis3844/'))}|{'source-lock.json'},'all23 new transported files')
 ROOT.mkdir(parents=True,exist_ok=False);package=ROOT/'package';package.mkdir();reads=[]
 for name in sorted(set(expected)|{'source-lock.json'}):
  rel=PurePosixPath(name);need(not rel.is_absolute()and '..'not in rel.parts and str(rel)==name,'exact relative source member')
  wanted=LOCK if name=='source-lock.json'else{k:expected[name][k]for k in('bytes','sha256')}
  if name in supplied:raw=supplied[name].encode()
  else:
   if name.startswith('basis3844/'):p=PREVIOUS_J/'package'/name[len('basis3844/'):]
   else:p=PRODUCTION/'package'/name[len('runtime/'):]
   before=p.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644 and not p.is_symlink(),'whole original ordinary source')
   raw=p.read_bytes();need(ident(before)==ident(p.lstat()),'stable original source identity')
   reads.append(dict(path=str(p),**pin(raw),physical=ident(before)))
  need(pin(raw)==wanted,'whole immutable source '+name);save(package/name,raw)
 save(ROOT/'source-materialization.json',encode(dict(status='PASS_ALL175_FULL_SOURCE_BYTES_AND_MODES',files=175,lock=LOCK,original_reads=reads)))
 roots=dict(source_root=PRODUCTION/'actual/source',source_package=PRODUCTION/'package/source-package',build_root=PRODUCTION/'actual/native',basis=BASIS,
  runtime_package=PRODUCTION/'package',projection_package=PRODUCTION/'actual/projection-package',canonical=CANONICAL,
  previous_source_root=PREVIOUS/'actual/source',previous_build_root=PREVIOUS/'actual/native',previous_basis=BASIS,
  previous_source_package=PREVIOUS/'package/source-package',previous_admission_package=PREVIOUS_J/'package',previous_admission_report=PREVIOUS_J/'actual/admission.json')
 binding=encode(dict(schema='heptatorch.storagegrowth3845.complete-physical-binding.v1',roots={k:str(v)for k,v in roots.items()}))
 binding_path=PRODUCTION/'actual/portable-admission-inputs.json';save(binding_path,binding);save(ROOT/'portable-admission-inputs.json',binding)
 supervisor=package/'runtime/basis-process.py';need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original supervisor')
 spec=importlib.util.spec_from_file_location('storagegrowth3845_original_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 control=ROOT/'admission-control';control.mkdir();output=ROOT/'actual/admission.json'
 argv=[sys.executable,'-I','-S','-B',str(package/'run_admission.py'),'--source-root',str(roots['source_root']),'--build-root',str(roots['build_root']),
  '--basis',str(BASIS),'--source-package',str(roots['source_package']),'--output',str(output)]
 save(control/'request-intent.json',encode(dict(argv=argv,timeout_seconds=1200,source=SOURCE,source_lock=LOCK)))
 report=dict(status='FAIL',source=SOURCE,native=NATIVE,source_lock=LOCK,original_phase_timeout_seconds=1200,new_native_executed=False,Torch_executed=False)
 try:
  terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);report['terminal']=terminal
  need(terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
       and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),
       'complete original supervised1200 actual admission')
  raw=output.read_bytes();admission=json.loads(raw)
  need(admission['source']==SOURCE and admission['native']==NATIVE and admission['units']==31 and admission['products_per_side']==66
       and admission['processes']==64 and admission['external_call_sites']==30961 and admission['audit']==dict(process_attempts=0,Torch_import_attempts=0),
       'complete current actual source/native/limits/audit')
  parent=encode(dict(admission['whole_parent_admission'],audit=dict(process_attempts=0,Torch_import_attempts=0)))
  original=roots['previous_admission_report'].read_bytes();repro=admission['parent_reexecution']
  need(pin(parent)==repro['reexecuted_parent']and pin(original)==repro['original_parent'],'two complete distinct parent reports')
  save(ROOT/'actual/reexecuted-parent-admission.json',parent);save(ROOT/'actual/original-parent-admission.json',original)
  save(ROOT/'actual/parent-reexecution.json',encode(repro))
  report.update(status='PASS_COMPLETE3845_PHYSICAL_ADMISSION_ONLY',admission=pin(raw),actual_inputs=len(admission['inputs']),parent_reexecution=pin(encode(repro)),
   original_parent=pin(original),reexecuted_parent=pin(parent),original14_limits=admission['original_limits'],numerical_qualification_granted=False)
 except BaseException as error:report['failure']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 save(ROOT/'report.json',encode(report));print(json.dumps({k:v for k,v in report.items()if k not in('terminal','failure')},sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
