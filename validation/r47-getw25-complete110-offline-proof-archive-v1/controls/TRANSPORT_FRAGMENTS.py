"""Exact bounded transport fragments of an already verified immutable archive; no source or native execution."""
import base64,concurrent.futures,hashlib,json,os,pathlib,stat,time
P=pathlib.Path
ROOT=P("/home/qq/HeptaTorch-work/r47-getw25-machine-original65-numeric-v1/offline-proof-archive-v2")
OUT=P("/home/qq/HeptaTorch-work/r47-getw25-machine-original65-numeric-v1/transport-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)==want
 return b
def write(item):
 name,b=item;p=OUT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p,pin(b))==b
 return dict(file=name,**pin(b))
start=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
i=read(ROOT/"INDEX.json",dict(bytes=83323,sha256="d1024b820ff07d5191f4401bb3195e15af3bb97dcdef3438eadb8ebda9a2086f"));I=json.loads(i)
xz=read(ROOT/"ORIGINALS.json.xz",I["archive"]["compressed"]);b64=base64.b64encode(xz)
for k,e in enumerate(I["parts"]):
 b=b64[k*1048576:(k+1)*1048576]+b"\n"
 assert pin(b)=={x:e[x]for x in("bytes","sha256")}
tasks=[(str(n).zfill(3)+".b64",b64[j:j+63000])for n,j in enumerate(range(0,len(b64),63000))]
assert len({x[0]for x in tasks})==len(tasks)
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:rows=list(ex.map(write,tasks))
joined=b"".join(read(OUT/e["file"],{k:e[k]for k in("bytes","sha256")})for e in rows)
assert joined==b64 and base64.b64decode(joined,validate=True)==xz
R=dict(schema="r47.getw25.exact-archive-transport-fragments.v1",status="PASS_EXACT_ARCHIVE_TRANSPORT_FRAGMENTS",archive=I["archive"],original_index=pin(i),original_parts=I["parts"],fragments=rows,fragment_count=len(rows),base64_bytes=len(b64),elapsed_seconds=time.monotonic()-start,SOURCE_executed=False,compiler_executed=False,native_executed=False)
raw=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();e=write(("INDEX.json",raw));print(json.dumps(e,sort_keys=True),flush=True)
