"""Build a private CPython3.12 orchestration interpreter from the complete official pinned source."""
import argparse,hashlib,importlib.util,json,os,stat,sys,tarfile,traceback,urllib.parse,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
URL='https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz'
SHA='b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c'
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,message):
 if not v:raise ValueError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as stream:stream.write(raw)
 p.chmod(0o644)
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')}
def whole(p):
 before=physical(p);need(p.resolve(strict=True)==p and stat.S_ISREG(before['st_mode'])and before['st_nlink']==1,'ordinary unique physical file')
 d=hashlib.sha256();size=0
 with p.open('rb')as stream:
  while block:=stream.read(1048576):d.update(block);size+=len(block)
 need(physical(p)==before and size==before['st_size'],'whole unchanged physical file')
 return dict(bytes=size,sha256=d.hexdigest(),mode=stat.S_IMODE(before['st_mode']),physical=before)
def inventory(root):
 rows={}
 for p in sorted(root.rglob('*')):
  name=p.relative_to(root).as_posix()
  if p.is_symlink():
   need(p.resolve(strict=True).is_relative_to(root),'runtime links stay inside private interpreter')
   rows[name]=dict(kind='symlink',target=os.readlink(p),physical=physical(p))
  elif p.is_file():rows[name]=dict(kind='regular',**whole(p))
  else:need(p.is_dir(),'ordinary runtime member')
 return rows
def verify_complete_basis_inverse():
 raw=(HERE/'inverse.json').read_bytes();inverse=json.loads(raw)
 original=(HERE/'basis-build.py').read_bytes();current=(HERE/'build.py').read_bytes()
 need(pin(original)==inverse['basis'] and pin(current)==inverse['successor'],'entire old and new build-controller source')
 restored=current.decode()
 for row in reversed(inverse['changes']):
  need(restored.count(row['after'])==1,'each full source inverse target unique')
  restored=restored.replace(row['after'],row['before'])
 need(restored.encode()==original,'whole original build controller independently recovered')
 return dict(whole_original_restored=True,inverse=pin(raw),basis=pin(original),successor=pin(current))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--expected-source-lock-sha256',required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source build controller')
 lock_raw=(HERE/'source-lock.json').read_bytes();need(pin(lock_raw)['sha256']==a.expected_source_lock_sha256,'entire frozen build controller lock');lock=json.loads(lock_raw)
 need({q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'complete closed controller sources')
 for row in lock['files']:need(pin((HERE/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every entire controller file')
 inverse_proof=verify_complete_basis_inverse()
 raw=(HERE/'basis-process.py').read_bytes();need(pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original process supervisor')
 spec=importlib.util.spec_from_file_location('cpython_private_original_supervisor',HERE/'basis-process.py');P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);os.umask(0o022);phases=[]
 result=dict(schema='heptatorch.original35.ai395-private-cpython31216-build.v2',complete_original_controller_inverse=inverse_proof,source_url=URL,source_sha256=SHA,official_release='https://www.python.org/downloads/release/python-31216/',purpose='ORCHESTRATION_INTERPRETER_ONLY',original_gate_contract='sys.implementation.name == cpython and sys.version_info[:2] == (3,12)',source_lock=pin(lock_raw),phases=phases,old_runtime_or_oracle_modified=False,Torch_imported=False,numerical_qualification_granted=False,original35_qualified=False)
 def phase(name,argv,cwd,seconds):
  control=out/(name+'-control');control.mkdir();write(control/'request-intent.json',enc(dict(argv=argv,cwd=str(cwd),timeout_seconds=seconds)))
  terminal=P.execute(argv,control,seconds,cwd=cwd,mirror_stderr=False);write(control/'terminal.json',enc(terminal));phases.append(dict(name=name,terminal=terminal))
  print(json.dumps(dict(phase=name,exit_code=terminal.get('exit_code'),seconds=terminal.get('elapsed_seconds'),stdout_bytes=terminal.get('stdout_bytes'),stderr_bytes=terminal.get('stderr_bytes')),sort_keys=True),flush=True)
  need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and not any(terminal.get(k)for k in BAD),'complete bounded interpreter preparation phase '+name)
  return control
 try:
  archive=out/'Python-3.12.16.tar.xz';digest=hashlib.sha256();size=0
  request=urllib.request.Request(URL,headers={'User-Agent':'HeptaTorch-fixed-CPython-build/1'})
  with urllib.request.urlopen(request,timeout=120)as response,archive.open('xb')as target:
   need(response.status==200 and urllib.parse.urlparse(response.url).scheme=='https'and urllib.parse.urlparse(response.url).hostname=='www.python.org','official complete HTTPS source response')
   headers=dict(response.headers.items())
   while block:=response.read(1048576):size+=len(block);need(size<=30000000,'bounded official source archive');digest.update(block);target.write(block)
  archive.chmod(0o644);need(digest.hexdigest()==SHA,'entire upstream source SHA256 published by python.org')
  write(out/'download-receipt.json',enc(dict(url=URL,http_status=200,headers=headers,archive=dict(bytes=size,sha256=digest.hexdigest()),automatic_retry=False)))
  source=out/'Python-3.12.16';members=[]
  with tarfile.open(archive,'r:xz')as tar:
   seen=set()
   for info in tar:
    q=Path(info.name);need(not q.is_absolute()and '..'not in q.parts and q.parts and q.parts[0]=='Python-3.12.16'and info.name not in seen,'one exact safe upstream source member');seen.add(info.name)
    need(info.isdir()or info.isfile(),'official source has no indirect or special extraction member')
    target=out/q
    if info.isdir():target.mkdir(parents=True,exist_ok=True);target.chmod(info.mode&0o777);continue
    stream=tar.extractfile(info);need(stream is not None,'complete source member stream');raw=stream.read();need(len(raw)==info.size,'complete source member size');write(target,raw);target.chmod(info.mode&0o777);members.append(dict(path=info.name,**pin(raw),mode=info.mode&0o777))
  write(out/'source-members.json',enc(members));need(len(members)>4000 and (source/'configure').is_file(),'entire official source archive extracted')
  prefix=out/'runtime';jobs=min(16,len(os.sched_getaffinity(0)));need(jobs>=1,'actual available build CPUs')
  dependency_spec=importlib.util.spec_from_file_location('cpython_private_dependencies',HERE/'private_dependencies.py')
  dependency_module=importlib.util.module_from_spec(dependency_spec);sys.modules[dependency_spec.name]=dependency_module;dependency_spec.loader.exec_module(dependency_module)
  dependency_flags,dependency_report=dependency_module.prepare(out,jobs,phase,need,enc,pin,write,whole)
  result['private_dependencies']=dependency_report
  configure=(source/'configure').read_text()
  need(all(flag.split('=',1)[0]in configure for flag in dependency_flags),'original configure accepts all explicit private dependency variables')
  phase('configure',[str(source/'configure'),'--prefix='+str(prefix),'--with-ensurepip=no']+dependency_flags,source,1200)
  phase('make',['/usr/bin/make','-j'+str(jobs)],source,2400)
  phase('install',['/usr/bin/make','install'],source,2400)
  python=prefix/'bin/python3.12';need(python.is_file()and os.access(python,os.X_OK),'new private CPython executable')
  check='import ast,bz2,ctypes,fcntl,hashlib,importlib.metadata,json,lzma,math,mmap,multiprocessing,os,resource,selectors,signal,sqlite3,ssl,struct,subprocess,sys,tarfile,tempfile,threading,types,zlib;assert sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16);assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode;assert "torch"not in sys.modules;print(json.dumps(dict(implementation=sys.implementation.name,version=sys.version,version_info=list(sys.version_info),executable=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode,required_original_gate_modules_imported=True,Torch_imported=False),sort_keys=True))'
  validation=phase('validate',[str(python),'-I','-S','-B','-c',check],out,120)
  identity=json.loads((validation/'runner.stdout').read_bytes());need(identity['prefix']==str(prefix)and identity['base_prefix']==str(prefix),'new private interpreter prefix only')
  dependency_check='import bz2,sqlite3;payload=bytes(range(256))*32;assert bz2.decompress(bz2.compress(payload))==payload;assert sqlite3.sqlite_version=="3.55.0";db=sqlite3.connect(":memory:");assert db.execute("select 6*7").fetchone()==(42,);db.close();print("PASS_PRIVATE_BZIP2_SQLITE_MODULES")'
  phase('dependency-validate',[str(python),'-I','-S','-B','-c',dependency_check],out,120)
  rows=inventory(prefix);write(out/'complete-runtime-files.json',enc(rows));need(inventory(prefix)==rows,'whole newly built interpreter files independently reread unchanged')
  result.update(status='PASS_NEW_PRIVATE_CPYTHON31216_INTERPRETER_ONLY',python=str(python),identity=identity,source_archive=whole(archive),source_members=pin((out/'source-members.json').read_bytes()),complete_runtime_files=pin((out/'complete-runtime-files.json').read_bytes()),runtime_file_count=len(rows),runtime_regular_bytes=sum(r.get('bytes',0)for r in rows.values()),build_jobs=jobs)
  write(out/'report.json',enc(result));print(json.dumps({k:result[k]for k in('status','python','identity','runtime_file_count','runtime_regular_bytes')},sort_keys=True),flush=True);return 0
 except BaseException:
  result.update(status='FAIL_ACTUAL_PRIVATE_CPYTHON31216_PREPARATION',error=traceback.format_exc());write(out/'failure.json',enc(result));traceback.print_exc();return 1
if __name__=='__main__':raise SystemExit(main())
