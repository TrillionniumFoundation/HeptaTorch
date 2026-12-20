"""Seal complete fresh root and peer process records; duplicate inputs have exact Git dependencies."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
O=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/integration-review-custody-v2");P=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/integration-review-custody-v2/repository/tools/current_runtime/successor_admission/root_integration_recovery_ng3951_v2");B=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2")
SOURCES=[('zero-first-population-failure',B/'zero-v2-root-review',set()),('zero-root-fresh',B/'zero-v2-root-review-clean-v1',{'package','main-originals','peer-originals'}),('caller-root-fresh',B/'release-callers-v2-root-review',{'package','originals','original-independent'}),('page-peer-fresh',Path('/run/heptatorch-scan480-page-allocation-review-v1'),{'repository'})]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1;b=p.read_bytes();assert phys(s)==phys(p.lstat());return b,s
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b
def main():
 P.mkdir(parents=True,exist_ok=False);files=[];contents={};exclusions=[]
 def capture(name,p):
  b,s=read(p);assert name not in contents;contents[name]=b;files.append(dict(path=name,mode=stat.S_IMODE(s.st_mode),source_path=str(p),source_physical=phys(s),**pin(b)))
 for label,root,exclude in SOURCES:
  for p in sorted(root.rglob('*')):
   if p.is_file() and p.relative_to(root).parts[0]not in exclude:capture(label+'/'+p.relative_to(root).as_posix(),p)
  exclusions.append(dict(label=label,root=str(root),excluded_first_components=sorted(exclude),basis='Duplicate original or public input bytes are preserved in exact referenced Git namespaces; complete new process records and full physical input ledgers are included.'))
 capture('whole-tool-records.json',O/'whole-tool-records.json');capture('seal.py',Path(__file__).resolve())
 files.sort(key=lambda r:r['path'])
 manifest=enc(dict(schema='heptatorch.root-review-complete-originals.v2',files=files,total_bytes=sum(r['bytes']for r in files),exclusions=exclusions,dependency_commits=['f9f755e2566b342b28c4bac658a46c8a08aa4af6','0fa111316fea3ffe8635d14bf6db888e355978a5','22b038e049ad270dd136b2b3729e4fb71e4b6aab'],old_physical_ledgers_restored=False))
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT)as tar:
  for row in files:
   t=tarfile.TarInfo(row['path']);t.size=row['bytes'];t.mode=row['mode'];t.mtime=0;tar.addfile(t,io.BytesIO(contents[row['path']]))
 raw=stream.getvalue();packed=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);chunks=[]
 for i,start in enumerate(range(0,len(packed),48000)):
  b=packed[start:start+48000];encoded=base64.b64encode(b)+b'\n';path='transport/part-%04d.b64'%i;put(P/path,encoded);chunks.append(dict(path=path,start=start,encoded=pin(encoded),raw=pin(b)))
 put(P/'originals-manifest.json',manifest);put(P/'transport-index.json',enc(dict(manifest=pin(manifest),tar=pin(raw),compressed=pin(packed),chunks=chunks)))
 for name in ['recover.py','README.md','seal.py']:put(P/name,read(O/name)[0])
 report=dict(files=len(files),original_bytes=sum(r['bytes']for r in files),tar=pin(raw),compressed=pin(packed),parts=len(chunks))
 put(O/'seal-report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
