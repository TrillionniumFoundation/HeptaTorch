#!/usr/bin/env python3
"""Bounded exact official Library materialization used only for evidence recovery."""
from pathlib import Path
import hashlib,json,os,signal,stat,subprocess,sys,time,zipfile
ROOT=Path(__file__).resolve().parent
FLOOR=2*1024**3
CAP=1288490188
def need(v,m):
 if not v:raise ValueError(m)
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,v):p.write_bytes(encoded(v))
def identity(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'ordinary immutable recovery input')
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 t=p.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'entire recovered file incarnation stable')
 return dict(path=str(p),bytes=s.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,xattrs={n:os.getxattr(p,n).hex() for n in os.listxattr(p)})
def guard():
 s=os.statvfs(ROOT);free=s.f_bavail*s.f_frsize
 mem=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 total=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())
 need(free>=FLOOR,'same actual 2GiB disk reserve')
 need(mem>=FLOOR,'same actual 2GiB MemAvailable reserve')
 need(total<=CAP,'same actual 1.2GiB own output ceiling')
 return dict(disk_free=free,MemAvailable=mem,output_bytes=total)
def materialize(tx,target,expected,directory):
 need(not target.exists() and not directory.exists(),'fresh declared Library lifecycle')
 need(tx['workspace_path'] is None and tx['download_url'] and tx['file_id'] and tx['library_file_id'],'complete official signed Library object')
 directory.mkdir(parents=True);target.parent.mkdir(parents=True,exist_ok=True)
 before=guard();helper=ROOT/'private/library-helper'
 need(identity(helper/'library_file_transfer.py')['sha256']=='3442adec7c5aca50c6517509ad8e0a044cf569bb2bb26e2015c1f9e9dc7bc2d9','complete official transfer implementation')
 need(identity(helper/'library_hosted_apps.py')['sha256']=='9a24999b0b9b782d438c99fa4a7ac5b8e921c4cb9927482edad7b86f8f0acd69','complete official host transport implementation')
 launch="import runpy,sys;sys.path.insert(0,"+repr(str(helper))+");sys.argv="+repr([str(helper/'library_file_transfer.py'),'materialize',str(target),'--expected-sha256',expected['sha256']])+";runpy.run_path(sys.argv[0],run_name='__main__')"
 argv=[sys.executable,'-I','-S','-B','-c',launch];save(directory/'argv.json',argv)
 start=time.monotonic();process=None;samples=[]
 try:
  with (directory/'stdout').open('xb') as out,(directory/'stderr').open('xb') as err:
   process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=out,stderr=err,start_new_session=True)
   process.stdin.write(encoded(tx));process.stdin.close();last=0
   while process.poll() is None:
    if time.monotonic()-last>=2:samples.append(dict(elapsed_seconds=time.monotonic()-start,**guard()));last=time.monotonic()
    need(time.monotonic()-start<180,'unchanged bounded exact Library read deadline')
    time.sleep(.1)
  receipt=dict(exit_code=process.returncode,pid=process.pid,elapsed_seconds=time.monotonic()-start,stdout=identity(directory/'stdout'),stderr=identity(directory/'stderr'),stdout_EOF=True,stderr_EOF=True,samples=samples)
  save(directory/'process.json',receipt);need(process.returncode==0,'actual official materializer exit')
  actual=identity(target);need(all(actual[k]==expected[k] for k in ('bytes','sha256')),'complete expected original Library bytes')
  need(os.getxattr(target,'user.library-file-id').decode()==tx['library_file_id'],'actual exact Library identity attribute')
  for row in tx['xattrs']:need(os.getxattr(target,row['name'])==row['value'].encode(),'every original Library attribute')
  members=[]
  with zipfile.ZipFile(target) as z:
   infos=z.infolist();need(len(infos)==len({x.filename for x in infos}),'all unique complete ZIP names')
   for info in infos:
    h=hashlib.sha256();n=0
    with z.open(info) as f:
     for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
    need(n==info.file_size,'entire member EOF and CRC')
    members.append(dict(path=info.filename,bytes=n,sha256=h.hexdigest(),mode=info.external_attr>>16,CRC=info.CRC))
  need(identity(target)==actual,'whole recovered original unchanged by all-member read')
  result=dict(status='PASS_EXACT_PREVIOUSLY_SAVED_LIBRARY_OBJECT_AND_EVERY_ZIP_MEMBER',file_id=tx['file_id'],library_file_id=tx['library_file_id'],file_name=tx['file_name'],actual=actual,members=members,process=receipt,resource_before=before,resource_after=guard(),native_executed=False,Torch_executed=False)
  save(directory/'report.json',result);return result
 except BaseException as e:
  if process is not None and process.poll() is None:
   os.killpg(process.pid,signal.SIGTERM)
   try:process.wait(timeout=3)
   except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
  save(directory/'failure.json',dict(error_type=type(e).__name__,elapsed_seconds=time.monotonic()-start,exit_code=None if process is None else process.returncode,samples=samples,all_partials_retained=True))
  raise
def recover_small():
 transfers=json.loads((ROOT/'private/small-transfers.json').read_bytes())['structuredContent']['transfers']
 expected=[
  dict(bytes=2652466,sha256='59b5c12d940bee6287d731de271370e9571d99a7b16ff0653614898507308589'),
  dict(bytes=2663250,sha256='b2ad14576c543b5bcd118a54206f3843a56ea70854b14a38e48a21f4508b6cda'),
  dict(bytes=2581155,sha256='e6f94f2839682260322cae64f874a983e7a22482f2a6503ce635646bbf28d723')]
 rows=[]
 for index,(tx,pin) in enumerate(zip(transfers,expected)):
  target=ROOT/'metadata'/tx['file_name']
  row=materialize(tx,target,pin,ROOT/'controls'/('small-'+str(index+1)));rows.append(row)
  if index<2:
   destination=ROOT/('restored-PAX-audit' if index==0 else 'restored-official-small');destination.mkdir()
   with zipfile.ZipFile(target) as z:
    for info in z.infolist():
     name=Path(info.filename);need(not name.is_absolute() and '..' not in name.parts and not info.is_dir(),'safe complete original audit member')
     p=destination/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(info));p.chmod(stat.S_IMODE(info.external_attr>>16))
  print(json.dumps(dict(status=row['status'],file=tx['file_name'],bytes=pin['bytes'],members=len(row['members']))),flush=True)
 save(ROOT/'complete-small-recovery-v3.json',dict(status='PASS_ALL_THREE_PREVIOUSLY_SAVED_COMPLETE_SMALL_OBJECTS_RESTORED',results=rows,original_numeric_or_Torch_not_reexecuted=True))
if __name__=='__main__':recover_small()
