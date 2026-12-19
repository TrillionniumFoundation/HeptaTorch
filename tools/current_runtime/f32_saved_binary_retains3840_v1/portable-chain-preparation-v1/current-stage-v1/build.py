"""Build and physically admit complete3840 from a fresh completely admitted3838."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,data):
 raw=data if isinstance(data,bytes)else encoded(data);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,'entire output readback')
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def relative(name):
 p=Path(name);need(not p.is_absolute()and p.parts and'..'not in p.parts and'\\'not in name,'closed relative source path');return p
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run with -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('repository','parent-actual','parent-admission','parent-admission-package','basis','canonical','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--parent-basis',type=Path)
 a=p.parse_args();repo=a.repository.resolve(strict=True);out=a.output.absolute()
 need(not out.exists()and not out.is_symlink(),'new complete3840 output')
 parent=a.parent_actual.resolve(strict=True);parent_j=a.parent_admission.resolve(strict=True);parent_package=a.parent_admission_package.resolve(strict=True)
 basis=a.basis.resolve(strict=True);canonical=a.canonical.resolve(strict=True);parent_basis=(a.parent_basis or a.basis).resolve(strict=True)
 inputs={}
 def read(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary exact-mode complete input')
  raw=path.read_bytes();need(identity(s)==identity(path.lstat())and len(raw)==s.st_size,'complete stable input')
  if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole frozen input '+str(path))
  row=dict(**pin(raw),mode=mode,physical=identity(s));name=str(path.resolve())
  need(name not in inputs or inputs[name]==row,'same entire physical input');inputs[name]=row;return raw
 entry_lock=json.loads(read(HERE/'source-lock.json'))
 need(len(entry_lock['files'])==3 and not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in entry_lock['files']}|{'source-lock.json'},'complete closed current-stage entry')
 for row in entry_lock['files']:read(HERE/relative(row['path']),row)
 config=json.loads(read(HERE/'current-inputs.json'))
 need(config['schema']=='heptatorch.portable3840.current-stage-inputs.v1'and config['source']==SOURCE and config['native']==NATIVE,'complete current stage contract')
 need(len(config['repository_inputs'])==82 and len({r['path']for r in config['repository_inputs']})==82,'all82 fixed repository sources')
 for row in config['repository_inputs']:
  raw=read(repo/relative(row['path']),row,row['mode'])
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==row['git_blob'],'whole actual Git source')
 template=repo/relative(config['template']);prepare=repo/relative(config['prepare'])
 supervisor=template/'runtime/basis-process.py';read(supervisor,SUPERVISOR);P=module(supervisor,'portable3840_stage_original_supervisor')
 os.umask(0o022);out.mkdir(parents=True,exist_ok=False);phases=[]
 def phase(name,args,timeout=1200):
  directory=out/(name+'-control');directory.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
  save(directory/'request-intent.json',dict(argv=argv,cwd=str(out),timeout_seconds=timeout,original_supervisor=SUPERVISOR))
  terminal=P.execute(argv,directory,timeout,cwd=out,mirror_stderr=False);save(directory/'terminal.json',terminal);phases.append(dict(name=name,terminal=terminal))
  print(json.dumps(dict(phase=name,exit_code=terminal.get('exit_code'),seconds=terminal.get('elapsed_seconds')),sort_keys=True),flush=True)
  need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in BAD),'entire original phase '+name)
  return terminal
 try:
  binding_path=parent/'native/portable-admission-inputs.json';parent_binding=json.loads(read(binding_path));roots=parent_binding['roots']
  need(Path(roots['source_root'])==parent/'source'and Path(roots['build_root'])==parent/'native/build'and Path(roots['basis'])==basis and Path(roots['canonical'])==canonical and parent_basis==basis,'actual complete parent path binding')
  common=['--template',template,'--parent-admission-report',parent_j,'--parent-binding',binding_path]
  runtime=out/'package';runtime_record=out/'runtime-preparation.json'
  phase('runtime-preparation',[prepare,'runtime',*common,'--output',runtime,'--record',runtime_record])
  runtime_preparation=json.loads(read(runtime_record));need(runtime_preparation['source_files']==30 and runtime_preparation['all28_other_files_unchanged'],'whole30 source preparation')
  admission=out/'admission-package';admission_record=out/'admission-preparation.json';actual=out/'actual'
  phase('admission-preparation',[prepare,'admission',*common,'--runtime',runtime,'--actual',actual,'--output',admission,'--record',admission_record])
  need(json.loads(read(admission_record))['source_files']==78,'all78 current admission sources')
  argv=[runtime/'guard.py','--parent-source-root',parent/'source','--parent-build-root',parent/'native/build','--basis',basis,'--parent-source-package',roots['source_package'],'--parent-admission-package',parent_package,'--parent-admission-original',parent_j,'--parent-projection-package',roots['projection_package'],'--canonical-source',canonical,'--output',actual]
  phase('paired-native',argv,3600)
  producer_raw=read(actual/'report.json');producer=json.loads(producer_raw)
  need(producer['status']=='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY'and producer['source']==SOURCE and producer['native']==NATIVE and producer['source_package_lock']==pin(read(runtime/'package-lock.json')),'actual full3840 paired producer')
  phase('physical-binding',[prepare,'binding',*common,'--runtime',runtime,'--actual',actual,'--admission-package',admission,'--parent-admission-package',parent_package,'--output',actual/'native/portable-admission-inputs.json','--record',out/'binding-preparation.json'])
  argv=[admission/'run_admission.py','--source-root',actual/'source','--build-root',actual/'native/build','--basis',basis,'--source-package',runtime/'source-package','--output',actual/'admission.json']
  phase('complete-physical-admission',argv)
  jraw=read(out/'actual/admission.json');j=json.loads(jraw)
  need(j['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and j['source']==SOURCE and j['native']==NATIVE
   and j['units']==31 and j['products_per_side']==66 and j['processes']==64 and j['external_call_sites']==31609 and j['original_global_patch_capacity']==32768
   and j['all_inputs_whole_bytes_and_identity_rechecked']and j['all_actual_modes_and_executable_bits_verified']and j['full_original_linker_frames_reconstructed']and j['whole_object_stack_recomputed']
   and j['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not j['new_native_executed']and not j['Torch_executed'],'all complete original physical predicates')
  binary=out/'actual/native/build/native-first/heptatorch';read(binary,NATIVE,0o500)
  for path,row in list(inputs.items()):read(path,row,row['mode'])
  result=dict(schema='heptatorch.portable3840.complete-current-stage.v1',status='PASS_COMPLETE_FRESH3840_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION',
   source=SOURCE,native=NATIVE,source_files=30,admission_source_files=78,units=31,paired_products=66,compiler_linker_processes=64,external_call_sites=31609,
   producer_report=pin(producer_raw),admission_report=pin(jraw),runtime_preparation=pin(read(runtime_record)),admission_preparation=pin(read(admission_record)),
   source_root=str(out/'actual/source'),build_root=str(out/'actual/native/build'),source_package=str(runtime/'source-package'),admission_package=str(admission),physical_admission=str(out/'actual/admission.json'),binary=str(binary),
   all_original_phase_budgets_preserved=True,all_original_limits_preserved=True,all_inputs_unchanged=True,inputs=inputs,phases=phases,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
  save(out/'public-entry-report.json',result)
  print(json.dumps({k:result[k]for k in('status','source','native','binary','admission_report')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'public-entry-failure.json',dict(status='FAIL_COMPLETE_PORTABLE3840_CURRENT_STAGE',error=traceback.format_exc(),phases=phases));raise
if __name__=='__main__':main()
