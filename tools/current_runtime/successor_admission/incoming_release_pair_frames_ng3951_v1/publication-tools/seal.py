"""Losslessly seal the complete current task and its initial workspace capture."""
import base64,hashlib,io,json,lzma,os,shutil,stat,tarfile,time
from pathlib import Path
P=Path(__file__).resolve().parent
ROOTS={'current':Path('/tmp/HeptaTorch-compatibility776-incoming-release-frames-v1'),
 'workspace-preparation':Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-recovery3-v1/incoming-release-frames-v1')}
NS='tools/current_runtime/successor_admission/incoming_release_pair_frames_ng3951_v1'
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def phys(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phys(p);assert stat.S_ISREG(a[2])and a[3]==1;b=p.read_bytes();assert a==phys(p);return b,a
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b
def main():
 start=time.monotonic();members=[];paths={}
 for label,root in ROOTS.items():
  for p in sorted(root.rglob('*')):
   if p.is_dir():continue
   b,a=read(p);name=label+'/'+str(p.relative_to(root));assert name not in paths;paths[name]=p
   members.append(dict(path=name,original_path=str(p),physical=a,mode=stat.S_IMODE(a[2]),**pin(b)))
 manifest=dict(schema='heptatorch.incoming-release-frames-complete-originals.v1',source_roots={k:str(v)for k,v in ROOTS.items()},count=len(members),logical_bytes=sum(r['bytes']for r in members),members=members,native_executed=False,source33_admitted=False)
 mr=enc(manifest);save(P/'manifest.json',mr);rawpath=P/'complete-originals.tar'
 with tarfile.open(rawpath,mode='x',format=tarfile.USTAR_FORMAT)as tar:
  def add(name,b,mode):
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=mode;info.uid=info.gid=0;info.uname=info.gname='';info.mtime=0;tar.addfile(info,io.BytesIO(b))
  add('manifest.json',mr,420)
  for row in members:
   b,a=read(paths[row['path']]);assert a==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256')};add('originals/'+row['path'],b,row['mode'])
 rawpin=filepin(rawpath);xz=P/'complete-originals.tar.xz'
 with rawpath.open('rb')as src,xz.open('xb')as rawout,lzma.LZMAFile(rawout,'w',preset=6,check=lzma.CHECK_CRC64)as dst:shutil.copyfileobj(src,dst,1<<20)
 archivepin=filepin(xz);dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();n=0
 with xz.open('rb')as f,rawpath.open('rb')as original:
  while b:=f.read(65536):
   out=dec.decompress(b);assert original.read(len(out))==out;h.update(out);n+=len(out)
   if dec.eof:assert not dec.unused_data and not f.read();break
  assert dec.eof and dec.check==lzma.CHECK_CRC64 and not original.read()
 assert dict(bytes=n,sha256=h.hexdigest())==rawpin
 expected={'originals/'+r['path']:r for r in members}
 with tarfile.open(rawpath,'r:')as tar:
  rows=tar.getmembers();assert len(rows)==len(expected)+1 and len({r.name for r in rows})==len(rows)and all(r.isfile()for r in rows)
  assert {r.name for r in rows}==set(expected)|{'manifest.json'}
  for row in rows:
   b=tar.extractfile(row).read()
   if row.name=='manifest.json':assert b==mr and row.mode==420
   else:
    want=expected[row.name];assert pin(b)=={k:want[k]for k in('bytes','sha256')}and row.mode==want['mode']
 for row in members:
  b,a=read(paths[row['path']]);assert a==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256')}
 assert set(paths)=={label+'/'+str(p.relative_to(root))for label,root in ROOTS.items()for p in root.rglob('*')if p.is_file()}
 repo=P/'repository'/NS;repo.mkdir(parents=True,exist_ok=False);parts=[]
 with xz.open('rb')as f:
  while chunk:=f.read(48000):
   path='parts/part-'+str(len(parts)).zfill(4)+'.b64';encoded=base64.b64encode(chunk);save(repo/path,encoded);parts.append(dict(path=path,encoded=pin(encoded),decoded=pin(chunk)))
 container=dict(schema='heptatorch.incoming-release-complete-container.v1',namespace=NS,archive=archivepin,raw_tar=rawpin,manifest=pin(mr),members=len(members),logical_bytes=manifest['logical_bytes'],source_roots=manifest['source_roots'],parts=parts,
  original_executions=[dict(path='proof-v1',registered_inputs=152,phase='proof'),dict(path='full-v1',registered_inputs=153,phase='full')],
  native_executed=False,source33_admitted=False,old_physical_identity_transferred=False)
 save(repo/'container.json',enc(container));save(repo/'originals-manifest.json',mr)
 report=dict(status='PASS_COMPLETE_INCOMING_RELEASE_HISTORY_ARCHIVE',members=len(members),logical_bytes=manifest['logical_bytes'],archive=archivepin,raw_tar=rawpin,manifest=pin(mr),single_crc64_xz=True,all_bytes_modes_physical_unchanged=True,native_executed=False,source33_admitted=False,elapsed_seconds=time.monotonic()-start)
 save(P/'archive-report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
