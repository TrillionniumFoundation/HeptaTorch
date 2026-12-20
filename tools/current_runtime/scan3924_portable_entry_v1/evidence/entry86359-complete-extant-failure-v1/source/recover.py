"""Independently reconstruct every extant failed-entry file from fixed transported archive bytes."""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,json,os,stat,sys,tarfile
EVENTS=[]
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','ctypes.dlopen')or(event=='import'and str(args[0]).split('.')[0]=='torch'):
  EVENTS.append(event);raise RuntimeError('independent archive recovery forbids execution or network')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary unique input');b=p.read_bytes();need(identity(s)==identity(p.lstat()),'stable whole bytes')
 if w is not None:need(pin(b)=={k:w[k]for k in('bytes','sha256')},'whole pinned bytes '+str(p))
 return b,s
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);got,s=whole(p);need(got==b and stat.S_IMODE(s.st_mode)==mode,'whole fresh restored file')
def relative(name):
 p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts and p.as_posix()==name and name!='.','closed relative file');return p
class HashReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--archive-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--report-root',type=Path,required=True);a=ap.parse_args();os.umask(0o022);need(not a.output.exists()and not a.report_root.exists(),'fresh independent restoration');a.output.mkdir(parents=True);a.report_root.mkdir(parents=True)
 iraw,_=whole(a.archive_root/'transport-index.json',dict(bytes=471807,sha256='135de920ae85580bf1a3f289a9b9da28c4c764fac493b142c197fc33c5ffe249'));index=json.loads(iraw);need(len(index['parts'])==1241,'all transported1241 parts')
 archive=a.output/'reconstructed.tar.gz';h=hashlib.sha256();offset=0;inputs=[]
 with archive.open('xb')as out:
  for row in index['parts']:
   path=a.archive_root/relative(row['path']);b,s=whole(path,row);need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'whole original transport Git object');chunk=base64.b64decode(b,validate=True);need(base64.b64encode(chunk)==b and pin(chunk)==row['decoded']and row['offset']==offset,'canonical complete sequential transport');out.write(chunk);h.update(chunk);offset+=len(chunk);inputs.append(dict(path=str(path),physical=identity(s),**pin(b)))
 archive.chmod(420);need(dict(bytes=offset,sha256=h.hexdigest())==index['archive']==dict(bytes=60981436,sha256='a292eb4e98ffd60a4381d086933e469d017bbb0129833d1d9652814f43962f6c'),'whole reconstructed archive identity')
 mb,_=whole(a.archive_root/'manifest.json',index['manifest']);manifest=json.loads(mb);records=manifest['files'];need(len(records)==1138 and sum(r['bytes']for r in records)==597273743 and len({r['path']for r in records})==1138,'entire1138-record population');byhash={}
 for row in records:
  relative(row['path']);need(type(row['mode'])is int and row['mode']in(256,320,384,420,493),'original ordinary modes');byhash.setdefault(row['sha256'],[]).append(row)
 need(len(byhash)==429,'entire429 unique blobs');seen=set();restored=[]
 with gzip.open(archive,'rb')as gz:
  reader=HashReader(gz)
  with tarfile.open(fileobj=reader,mode='r|')as tar:
   for member in tar:
    need(member.isfile()and member.name not in seen and member.mode==420 and member.mtime==0 and not member.linkname,'whole unique canonical ordinary archive member');seen.add(member.name);b=tar.extractfile(member).read();need(len(b)==member.size,'complete raw member')
    if member.name=='manifest.json':need(b==mb,'whole independent manifest join');continue
    need(member.name.startswith('blobs/')and member.name[6:]in byhash,'only declared blob member');digest=member.name[6:];need(pin(b)['sha256']==digest,'whole unique blob')
    for row in byhash[digest]:
     need(len(b)==row['bytes'],'whole original file length');p=a.output/'originals'/relative(row['path']);save(p,b,row['mode']);s=p.lstat();restored.append(dict(path=row['path'],mode=row['mode'],physical=identity(s),**pin(b)))
  while reader.read(1048576):pass
  need(dict(bytes=reader.n,sha256=reader.h.hexdigest())==index['raw_tar']==dict(bytes=331315200,sha256='3227c86874ae27799ab128d15a7fd3398379295c926b9d4fda3dc024d3eb7158'),'complete raw tar including padding and gzip EOF')
 need(seen=={'manifest.json'}|{'blobs/'+k for k in byhash},'all and only complete archive members');root=a.output/'originals';need(not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}=={r['path']for r in records},'entire restored file census')
 for row in restored:
  b,s=whole(root/row['path'],row);need(identity(s)==row['physical']and stat.S_IMODE(s.st_mode)==row['mode'],'all restored bytes modes and current identities unchanged')
 terminal=json.loads(whole(root/'outer-control/terminal.json')[0]);need(whole(root/'outer-control/runner.json')[0]==whole(root/'outer-control/terminal.json')[0],'complete original terminal join');need(terminal==manifest['terminal']and terminal['timeout_seconds']==1200 and terminal['exit_code']==-9 and terminal['timed_out']and terminal['forced_cleanup']and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['cleanup_errors']and not terminal['running_descendants_after_cleanup'],'actual failed terminal preserved')
 for stream in('stdout','stderr'):whole(root/'outer-control'/('runner.'+stream),dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']))
 first=json.loads(whole(root/'actual/paired-native/native-first/build.json',dict(bytes=49351,sha256='83361d10c9d13b332dfa8ff79befca27b179863f36ab12d6ba795fddd8a88c07'))[0]);second=json.loads(whole(root/'actual/paired-native/native-second/build.json',dict(bytes=11863,sha256='4b6a25164503fe2513b4821f5f30d98ae88cf38da2472d8541a6a2fc5ad76621'))[0]);need(first['status']=='PASS_NATIVE_BUILD_ONLY'and len(first['processes'])==32 and second['status']=='COMPILING'and len(second['processes'])==3,'complete first and incomplete second retained')
 for row in first['processes']:
  need(row['exit_code']==0 and row['stdout_EOF']and row['stderr_EOF'],'complete first tool terminal');n=row['name'];p=root/'actual/paired-native/native-first';whole(p/('heptatorch'if n=='link'else n+'.o'),dict(bytes=row['stdout_bytes'],sha256=row['stdout_sha256']));whole(p/(n+'.stderr'),dict(bytes=row['stderr_bytes'],sha256=row['stderr_sha256']))
  if n!='link':whole(p/(n+'.hepta'),dict(bytes=row['input_bytes'],sha256=row['input_sha256']))
 need(len(manifest['mutable_read_time_snapshots'])==2 and not EVENTS,'both earlier mutable snapshots and no execution')
 ledger=enc(dict(schema='entry86359.independent-restored-files.v1',source_manifest=pin(mb),transport_inputs=inputs,files=sorted(restored,key=lambda r:r['path'])));save(a.report_root/'restored-files.json',ledger);save(a.report_root/'manifest.json',mb)
 report=dict(status='PASS_COMPLETE_INDEPENDENT_FAILED_ENTRY_RECOVERY',files=len(records),unique_blobs=len(byhash),original_bytes=sum(r['bytes']for r in records),transport_parts=1241,archive=index['archive'],raw_tar=index['raw_tar'],manifest=pin(mb),restored_files=pin(ledger),all_whole_member_bytes_modes_verified=True,all_restored_identities_reread=True,first_cold_completed_processes=32,second_partial_processes=3,original_entry_exit_code=-9,original_outer_timeout_seconds=1200,original_entry_outcome='FAIL',paired_qualification_granted=False,public_entry_qualification_granted=False,numerical_qualification_granted=False,producer_reexecuted=False,forbidden_execution_events=EVENTS)
 save(a.report_root/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
