"""Preserve every extant entry artifact after its real terminal; never resume or execute the entry."""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
HERE=Path(__file__).resolve().parent
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
  AUDIT['process_attempts']+=1;raise RuntimeError('custody forbids processes')
 if event=='import'and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('custody forbids Torch')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary complete artifact '+str(p));b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'stable complete artifact');return b,s
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,'whole new custody output')
def census(root):
 need(root.is_dir()and not root.is_symlink(),'ordinary root');need(not any(p.is_symlink()for p in root.rglob('*')),'no custody symlinks')
 return sorted((p for p in root.rglob('*')if p.is_file()),key=lambda p:p.relative_to(root).as_posix())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('actual','control','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();os.umask(0o022);need(not a.output.exists(),'fresh whole custody')
 traw,_=read(a.control/'terminal.json');terminal=json.loads(traw);need(terminal==json.loads(read(a.control/'runner.json')[0]),'complete actual outer terminal join')
 need(terminal['timeout_seconds']==1200 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['running_descendants_after_cleanup']and not terminal['cleanup_errors'],'actual original deadline and closed process tree')
 for stream in('stdout','stderr'):need(pin(read(a.control/('runner.'+stream))[0])==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'all actual outer streams')
 a.output.mkdir();snap=HERE/'entry-actual-v2-preserved-v1';snapshot_raw,_=read(snap/'custody-result.json');snapshot=json.loads(snapshot_raw);differences=[];final_rows=[]
 final=HERE/'entry-actual-v2-final-small-custody-v1';need(not final.exists(),'fresh final snapshot');final.mkdir()
 for row in snapshot['files']:
  source=Path(row['original_path']);prior=read(snap/row['path'])[0];need(pin(prior)=={k:row[k]for k in('bytes','sha256')},'whole prior read-time snapshot')
  b,s=read(source);save(final/row['path'],b,stat.S_IMODE(s.st_mode));now=dict(path=row['path'],original_path=str(source),original_identity=identity(s),mode=stat.S_IMODE(s.st_mode),**pin(b));final_rows.append(now)
  if b!=prior or identity(s)!=row['original_identity']:differences.append(dict(path=row['path'],prior_pin=pin(prior),final_pin=pin(b),prior_identity=row['original_identity'],final_identity=identity(s),whole_prior_snapshot_preserved=True,whole_final_artifact_preserved=True))
 final_report=dict(status='PASS_POST_TERMINAL_COMPLETE_SMALL_ARTIFACT_READBACK',original_outer_terminal=pin(traw),files=final_rows,prior_snapshot=pin(snapshot_raw),prior_snapshot_is_read_time_observation_only=True,mutable_prior_snapshots=differences,qualification_transferred=False)
 save(final/'report.json',enc(final_report))
 roots={'actual':a.actual,'outer-control':a.control,'published-entry27':HERE/'package','frozen-capsule':HERE/'restored-capsule-v1','read-time-small-custody':snap,'post-terminal-small-custody':final,'original-supervisor':HERE/'original-supervisor-v2'}
 records=[];blobs={};snapshots={}
 def add(path,name):
  b,s=read(path);r=dict(path=name,original_path=str(path),mode=stat.S_IMODE(s.st_mode),physical=identity(s),**pin(b));records.append(r);blobs.setdefault(r['sha256'],path)
 for prefix,root in roots.items():
  members=census(root);snapshots[prefix]=[str(p)for p in members]
  for path in members:add(path,prefix+'/'+path.relative_to(root).as_posix())
 for name in('supervise-entry-with-custody-v2.py','supervise-phase.py','recover-original-supervisor.py','restore-capsule-git-batch.py','entry-actual-v2-sdk-start.json','entry-actual-v2-sdk-terminal.json'):
  add(HERE/name,'controller/'+name)
 add(Path(__file__),'controller/preserve-entry-attempt-v2.py')
 need(len({r['path']for r in records})==len(records),'all complete unique custody paths')
 outcome='PASS_COMPLETE_PORTABLE_ENTRY'if terminal['exit_code']==0 and not terminal['forced_cleanup']else'FAILED_OR_INCOMPLETE_PORTABLE_ENTRY'
 native_stages={}
 for name in('native-first','native-second'):
  p=a.actual/'paired-native'/name/'build.json'
  if p.is_file():
   b,_=read(p);d=json.loads(b);native_stages[name]=dict(report=pin(b),status=d.get('status'),recorded_processes=len(d.get('processes',[])),complete_report_only=d.get('status')=='PASS_NATIVE_BUILD_ONLY')
 manifest=dict(schema='scan3924-portable-v4-entry86359-complete-extant-custody.v1',status='COMPLETE_EXTANT_BYTES_AFTER_RECORDED_TERMINAL',outcome=outcome,outer_terminal=pin(traw),terminal=terminal,files=records,mutable_read_time_snapshots=differences,native_stages=native_stages,old_physical_qualification_transferred=False,numerical_qualification_granted=False,native_executed=False,Torch_executed=False,entry_reexecuted=False)
 mb=enc(manifest);save(a.output/'manifest.json',mb);archive=a.output/'complete-extant-originals.tar.gz'
 with archive.open('xb')as raw:
  with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='')as gz:
   with tarfile.open(fileobj=gz,mode='w|')as tar:
    def member(name,b):
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(b))
    member('manifest.json',mb)
    for digest,path in sorted(blobs.items()):
     b,_=read(path);need(pin(b)['sha256']==digest,'whole original archive reread');member('blobs/'+digest,b)
 archive.chmod(0o644);compressed,_=read(archive);d=zlib.decompressobj(31);tarraw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete gzip CRC and EOF')
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==len(blobs)+1 and all(m.isfile()for m in members)and{m.name for m in members}=={'manifest.json'}|{'blobs/'+s for s in blobs},'every unique whole archive member')
  need(tar.extractfile('manifest.json').read()==mb,'whole archival manifest readback')
  for digest,path in sorted(blobs.items()):need(tar.extractfile('blobs/'+digest).read()==read(path)[0],'every whole original byte in archive')
 for prefix,root in roots.items():need([str(p)for p in census(root)]==snapshots[prefix],'whole post-terminal census unchanged')
 for row in records:
  b,s=read(Path(row['original_path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')}and identity(s)==row['physical'],'all post-terminal bytes and identities rechecked')
 parts=[]
 for offset in range(0,len(compressed),49152):
  chunk=compressed[offset:offset+49152];b=base64.b64encode(chunk);path='parts/part-%04d.b64'%len(parts);save(a.output/path,b);parts.append(dict(path=path,offset=offset,decoded=pin(chunk),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 index=dict(schema='scan3924-v4-entry86359-complete-extant-transport.v1',archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb),parts=parts);ib=enc(index);save(a.output/'transport-index.json',ib)
 report=dict(status='PASS_COMPLETE_EXTANT_ENTRY_CUSTODY',entry_outcome=outcome,files=len(records),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in records),archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb),transport_index=pin(ib),parts=len(parts),all_member_bytes_modes_and_identities_verified=True,all_directory_censuses_verified=True,mutable_prior_snapshot_count=len(differences),outer_exit_code=terminal['exit_code'],outer_timeout_seconds=1200,outer_forced_cleanup=terminal['forced_cleanup'],native_stages=native_stages,audit=AUDIT,numerical_qualification_granted=False,portable_entry_qualification_granted=False,producer_reexecuted=False)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'no process or Torch');save(a.output/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
