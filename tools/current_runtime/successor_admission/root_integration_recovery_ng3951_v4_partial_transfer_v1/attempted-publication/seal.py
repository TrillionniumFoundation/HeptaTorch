"""Seal full successful and failed root review executions; preserve exact dependencies."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
O=Path(__file__).resolve().parent;B=O.parent;P=O/'repository'/"tools/current_runtime/successor_admission/root_integration_recovery_ng3951_v4"
SOURCES=[["v3-restoration","integration-review-custody-v3/fresh-review",["originals"],"19bd629f101b617f7b6c6cf4ef77c4066a1a53ac"],["capacity-public-replay","capacity-slot-publication-v1/fresh-public-review",["originals","complete-originals.tar.xz"],"e603f01f1cf932879f5fd2d629f3dd9d3b715eb0"],["protected-writers-root","protected-writers-root-review-v1",["package","recovery/restored","recovery/complete-originals.tar.xz"],"6b114c54ab87fa4b95422849657e345d834c775a"],["trial-census-root","trial-census-root-review-v1",["package","originals","original-independent"],"dd361af69464cec85ad983400b7f73bb27b660f9"],["trial-transaction-root","trial-transaction-root-review-v1",["package","originals","original-independent"],"6318307b6723c81891b037899dfb49f1568d1922"]]
DEPENDENCIES=["19bd629f101b617f7b6c6cf4ef77c4066a1a53ac","e603f01f1cf932879f5fd2d629f3dd9d3b715eb0","6b114c54ab87fa4b95422849657e345d834c775a","dd361af69464cec85ad983400b7f73bb27b660f9","6318307b6723c81891b037899dfb49f1568d1922"]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p;b=p.read_bytes();assert phys(s)==phys(p.lstat());return b,s
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b
def main():
 P.mkdir(parents=True,exist_ok=False);files=[];contents={};exclusions=[]
 def capture(name,p):
  b,s=read(p);assert name not in contents;contents[name]=b;files.append(dict(path=name,source_path=str(p),mode=stat.S_IMODE(s.st_mode),source_physical=phys(s),**pin(b)))
 for label,rel,excluded,dependency in SOURCES:
  root=B/rel;assert root.is_dir()
  for p in sorted(root.rglob('*')):
   if not p.is_file():continue
   name=p.relative_to(root).as_posix()
   if any(name==x or name.startswith(x+'/')for x in excluded):continue
   capture(label+'/'+name,p)
  exclusions.append(dict(label=label,root=str(root),excluded_prefixes=excluded,exact_dependency_commit=dependency,basis='Excluded original inputs and previous review records are restored from the fully pinned dependency packets; every newly generated review result and process stream is retained here.'))
 for name in('whole-tool-records.json','seal.py','recover.py','README.md'):capture('publication-source/'+name,O/name)
 for name in('protected-writers-root-review-controller.py','protected-writers-root-review-controller-v2.py','trial-census-root-review-controller.py','trial-transaction-root-review-controller.py'):capture('root-controllers/'+name,B/name)
 files.sort(key=lambda r:r['path'])
 manifest=enc(dict(schema='heptatorch.root-review-complete-originals.v4',files=files,total_bytes=sum(r['bytes']for r in files),exclusions=exclusions,dependency_commits=DEPENDENCIES,old_physical_ledgers_restored=False))
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT)as tar:
  for row in files:
   t=tarfile.TarInfo(row['path']);t.size=row['bytes'];t.mode=row['mode'];t.mtime=0;tar.addfile(t,io.BytesIO(contents[row['path']]))
 raw=stream.getvalue();packed=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);chunks=[]
 for i,start in enumerate(range(0,len(packed),48000)):
  b=packed[start:start+48000];encoded=base64.b64encode(b)+b'\n';name='transport/part-%04d.b64'%i;put(P/name,encoded);chunks.append(dict(path=name,start=start,encoded=pin(encoded),raw=pin(b)))
 for row in files:
  b,s=read(Path(row['source_path']));assert phys(s)==row['source_physical']and pin(b)=={k:row[k]for k in('bytes','sha256')}
 put(P/'originals-manifest.json',manifest);put(P/'transport-index.json',enc(dict(manifest=pin(manifest),tar=pin(raw),compressed=pin(packed),chunks=chunks)))
 for name in('recover.py','README.md','seal.py'):put(P/name,read(O/name)[0])
 report=dict(files=len(files),original_bytes=sum(r['bytes']for r in files),manifest=pin(manifest),tar=pin(raw),compressed=pin(packed),parts=len(chunks),all_original_physical_identities_unchanged=True)
 put(O/'seal-report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

