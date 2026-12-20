"""Restore fixed inputs, stage an unchanged public entry, then execute that entry."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,subprocess,sys,time,traceback
LOCK=dict(bytes=2559,sha256='3b726e494a2dc3279d69d727e54f04fc9ff95984bcb4364ed8f2316d1dda4377')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def relative(name):
 p=PurePosixPath(name);need(type(name)is str and name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts and p.as_posix()==name,'closed input path');return p
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as out:out.write(raw);out.flush();os.fsync(out.fileno())
 path.chmod(mode);need(path.read_bytes()==raw,'whole staged byte readback')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use Python -I -S -B with assertions enabled');os.umask(0o022);here=Path(__file__).resolve().parent
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repository',type=Path,default=here.parents[2]);parser.add_argument('--entry',choices=('f64-strided','f64-matmul'),required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=4);parser.add_argument('--reproduce',action='store_true');a=parser.parse_args()
 repo=a.repository.resolve(strict=True);output=a.output.absolute();output.mkdir(parents=True,exist_ok=False);output=output.resolve(strict=True);inputs={}
 def read(path,want=None):
  s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink(),'ordinary complete input');raw=path.read_bytes();need(identity(s)==identity(path.lstat()),'input unchanged during whole read');row=dict(**pin(raw),mode=stat.S_IMODE(s.st_mode),physical=identity(s));key=str(path)
  if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'fixed whole input '+key)
  need(key not in inputs or inputs[key]==row,'same whole input across reads');inputs[key]=row;return raw
 try:
  source=read(Path(__file__));lock_raw=read(here/'entry-lock.json',LOCK);lock=json.loads(lock_raw);need(lock['schema']=='heptatorch.fixed3924.public-entry-wrapper-lock.v1','wrapper source contract');entry=lock['entries'][a.entry];directory=relative(entry['directory'])
  profile_raw=read(repo/directory/'profile.json',entry['profile']);profile=json.loads(profile_raw);need(len(profile['files'])==entry['profile_input_files'],'entire frozen public input list')
  need(profile['native']==entry['native']and profile['full_source']==entry['full_source']and profile['projected_source']==entry['projected_source'],'frozen public source/image joins')
  restore_raw=read(here/'restore.py',lock['restore_source']);read(here/'basis-lock.json',lock['basis_lock']);frozen_make=read(here/'frozen-Makefile',lock['frozen_root_makefile'])
  save(output/'wrapper.executed.py',source);save(output/'entry-lock.json',lock_raw)
  staged=output/'frozen-repository';staged.mkdir();staged_records=[];seen=set()
  for row in profile['files']:
   name=row['path'];relative(name);need(name not in seen,'unique original frozen input');seen.add(name);original=here/'frozen-Makefile'if name=='Makefile'else repo/relative(name);raw=read(original,row);mode=inputs[str(original)]['mode'];need(0<=mode<=0o777,'ordinary original source mode');target=staged/relative(name);save(target,raw,mode);s=target.lstat();staged_records.append(dict(path=name,source_path=str(original),**pin(raw),mode=mode,new_physical=identity(s)))
  profile_name=(directory/'profile.json').as_posix();need(profile_name not in seen,'profile has no self-referential input pin');save(staged/profile_name,profile_raw)
  need({p.relative_to(staged).as_posix()for p in staged.rglob('*')if p.is_file()}==seen|{profile_name},'closed full frozen repository')
  need(pin((staged/directory/'run.py').read_bytes())==entry['entry'],'unchanged original entry body');need((staged/'Makefile').read_bytes()==frozen_make,'whole original root Makefile remains the frozen entry input')
  control=output/'restoration-control';control.mkdir();argv=[sys.executable,'-I','-S','-B',str(here/'restore.py'),'--repository',str(repo),'--output',str(output/'restored')]
  save(control/'request.json',enc(dict(argv=argv,cwd=str(output),source=pin(restore_raw),additional_native_timeout_seconds=None,restoration_executes_no_native_tools=True)))
  print('Restoring the complete fixed 3924 build inputs.',flush=True);started=time.monotonic()
  with (control/'stdout').open('xb')as stdout,(control/'stderr').open('xb')as stderr:
   result=subprocess.run(argv,cwd=output,stdout=stdout,stderr=stderr,check=False)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  receipt=dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin((control/'stdout').read_bytes()),stderr=pin((control/'stderr').read_bytes()),natural_process_completion=True);save(control/'terminal.json',enc(receipt));need(result.returncode==0 and receipt['stderr']['bytes']==0,'complete fixed input restoration')
  restored_raw=(output/'restored/report.json').read_bytes();restored=json.loads(restored_raw);need(restored['status']=='PASS_COMPLETE_FIXED3924_BASIS_RESTORATION'and restored['restored_files']==69 and not restored['qualification_transferred'],'complete exact restored basis')
  for row in restored['restored']:need(identity((output/'restored'/relative(row['path'])).lstat())==row['new_physical'],'new restored input identities remain unchanged')
  for path,row in inputs.items():need(identity(Path(path).lstat())==row['physical'],'all wrapper source inputs unchanged')
  delegated=[sys.executable,'-I','-S','-B',str(staged/directory/'run.py'),'--repository',str(staged),'--basis',str(output/'restored/basis'),'--aggregate',str(output/'restored/aggregate.hepta'),'--output',str(output/'build'),'--workers',str(a.workers)]
  if a.reproduce:delegated.append('--reproduce')
  prepared=dict(schema='heptatorch.fixed3924.public-entry-wrapper-prepared.v1',status='READY_EXACT_RESTORED_INPUTS_AND_UNCHANGED_PUBLIC_ENTRY',entry=a.entry,wrapper=pin(source),entry_lock=pin(lock_raw),profile=pin(profile_raw),original_entry=entry['entry'],repository=str(repo),output=str(output),frozen_repository=str(staged),staged_input_files=len(staged_records),staged=staged_records,inputs=inputs,restoration_report=pin(restored_raw),delegated_argv=delegated,workers=a.workers,reproduce=a.reproduce,expected_reproduce_cases=entry['expected_reproduce_cases']if a.reproduce else 0,original_phase_limits_unchanged=True,additional_outer_native_timeout_seconds=None,root_makefile_modified=False,original_entry_and_profile_modified=False,old_physical_qualification_transferred=False,native_success_not_yet_claimed=True)
  save(output/'wrapper-prepared.json',enc(prepared));print('Running the unchanged '+a.entry+' public entry with newly restored inputs.',flush=True)
  os.execv(sys.executable,delegated)
 except BaseException:
  save(output/'wrapper-failure.json',enc(dict(status='FAIL_CHECKOUT_ENTRY_PREPARATION',traceback=traceback.format_exc(),inputs=inputs,qualification_transferred=False)));raise
if __name__=='__main__':main()
