"""Seal full successful and failed root review executions; preserve exact dependencies."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
O=Path(__file__).resolve().parent;B=O.parent;P=O/'repository'/"tools/current_runtime/successor_admission/root_integration_recovery_ng3951_v3"
SOURCES=[["release-composition-root","release-composition-root-review-v1",["package","originals","original-independent"]],["history-root","history-v2-root-review-v1",["package","recovery/core/cas","recovery/core/complete-records.tar.xz","recovery/core/restored","recovery/portable-review/records","recovery/development"]],["audit-order-root-first","audit-order-root-review-v1",["package","recovery/restored","recovery/complete-originals.tar.xz"]],["audit-order-completion-failed","audit-order-root-review-completion-v2",[]],["audit-order-completion-final","audit-order-root-review-completion-v3",[]],["slot-public-fresh","slot-birth-publication-v1/fresh-public-review",["originals","complete-originals.tar.xz"]],["migration-zero-root","migration-zero-root-review-v1",["package","originals","original-independent"]]]
DEPENDENCIES=["a5d2f370f2bdde1ff12546a5e7f7dd503d44ad1c","03c76e0324cc8552df1e86d0bc44701b832c4e57","ab51a65c345bb81b7784438f41bc3e7e764a0913","9d8cc249ddaf90607f9c35d3a405019d6926f1e8","afa8065c66ee1dec7cbfb0e2c265dcdf38dff363"]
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
 for label,rel,excluded in SOURCES:
  root=B/rel;assert root.is_dir()
  for p in sorted(root.rglob('*')):
   if not p.is_file():continue
   name=p.relative_to(root).as_posix()
   if any(name==x or name.startswith(x+'/')for x in excluded):continue
   capture(label+'/'+name,p)
  exclusions.append(dict(label=label,root=str(root),excluded_prefixes=excluded,basis='Excluded original inputs and previous review records are restored from the fully pinned dependency packets; every newly generated review result and process stream is retained here.'))
 for name in('whole-tool-records.json','seal.py','recover.py','README.md'):capture('publication-source/'+name,O/name)
 files.sort(key=lambda r:r['path'])
 manifest=enc(dict(schema='heptatorch.root-review-complete-originals.v3',files=files,total_bytes=sum(r['bytes']for r in files),exclusions=exclusions,dependency_commits=DEPENDENCIES,old_physical_ledgers_restored=False))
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

