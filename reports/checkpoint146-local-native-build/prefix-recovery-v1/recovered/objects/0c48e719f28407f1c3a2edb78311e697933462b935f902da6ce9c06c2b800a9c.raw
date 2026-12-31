import base64,gzip,hashlib,io,json,os,resource,stat,tarfile,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(120,120))
root=Path("/tmp/heptatorch-root-cp146-local-build");out=Path("/tmp/heptatorch-root-cp146-native-custody-v2");out.mkdir(exist_ok=False);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
paths=[]
for name in("actual-v1","actual-v2","package113"):paths.extend(p for p in(root/name).rglob("*") if p.is_file())
paths.extend(root/n for n in("RUN_LOCAL_DIAGNOSTIC.py","ORIGINAL_ENTRY.py","EXPECTED112.json","COMPLETE113_SNAPSHOT.json","INPUT_SNAPSHOTS.json","stack-module-compiler","stack-linker-session","PACK_COMPLETE.py","PACK_COMPLETE_V2.py","PACK_V1_FAILURE.json"))
logical=[];objects={}
for p in sorted(paths):
 assert not any(x.is_symlink() for x in(p,*p.parents))
 a=p.stat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.stat();assert all(getattr(a,k)==getattr(z,k) for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size
 r=dict(path=p.relative_to(root).as_posix(),**pin(b),original_version=[a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns]);logical.append(r);objects.setdefault(r["sha256"],(p,r))
manifest=dict(schema="heptatorch.local-original65.complete-lossless-custody.v1",original_root=str(root),logical_files=logical,logical_file_count=len(logical),logical_bytes=sum(r["bytes"] for r in logical),unique_contents=len(objects),unique_bytes=sum(r["bytes"] for p,r in objects.values()),origin="new-independent-local-executor-diagnostic",original_versions_are_historical=True,reconstruction_creates_new_physical_entities=True,aggregate_cgroup_admission=False,supervised65_gate_admission=False,machine64_gate_admission=False,runtime_qualified=False)
mb=enc(manifest);mp=save(out/"MANIFEST.json",mb);cap=out/"COMPLETE_ORIGINAL65.tar.gz"
with cap.open("xb") as f:
 with gzip.GzipFile(fileobj=f,mode="wb",compresslevel=6,mtime=0,filename="") as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.USTAR_FORMAT) as tar:
   t=tarfile.TarInfo("MANIFEST.json");t.size=len(mb);t.mode=0o644;tar.addfile(t,io.BytesIO(mb))
   for sha,(p,r) in sorted(objects.items()):
    b=p.read_bytes();assert pin(b)==dict(bytes=r["bytes"],sha256=sha)
    t=tarfile.TarInfo("objects/"+sha);t.size=len(b);t.mode=0o644;tar.addfile(t,io.BytesIO(b))
gzraw=cap.read_bytes();decoded=gzip.decompress(gzraw)
with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:") as tar:
 members=tar.getmembers();assert len(members)==len(objects)+1;names=set()
 for t in members:
  assert t.isfile() and t.name not in names;names.add(t.name);b=tar.extractfile(t).read()
  if t.name=="MANIFEST.json":assert b==mb
  else:
   sha=t.name.removeprefix("objects/");assert sha in objects and t.name=="objects/"+sha
   assert pin(b)==dict(bytes=objects[sha][1]["bytes"],sha256=sha)
for r in logical:
 p=root/r["path"];a=p.stat()
 assert [a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns]==r["original_version"]
 assert pin(p.read_bytes())==dict(bytes=r["bytes"],sha256=r["sha256"])
parts=out/"parts";parts.mkdir();rows=[]
for i,o in enumerate(range(0,len(gzraw),98304)):
 b=gzraw[o:o+98304];v=dict(schema="heptatorch.complete-capsule.transport-part.v1",index=i,offset=o,next_offset=o+len(b),eof=o+len(b)==len(gzraw),compressed_capsule=pin(gzraw),chunk=pin(b),data_base64=base64.b64encode(b).decode())
 r=save(parts/(str(i).zfill(3)+".json"),enc(v));r.update(index=i,offset=o);rows.append(r)
report=dict(schema="heptatorch.local-original65.complete-custody-audit.v1",status="PASS_ALL_ORIGINAL_INPUTS_OUTPUTS_FAILURES_AND_NATIVE_BYTES",manifest=mp,compressed_capsule=dict(path=str(cap),**pin(gzraw)),decoded_tar=pin(decoded),all_logical_files=len(logical),unique_contents=len(objects),complete_regular_members=len(members),logical_bytes=manifest["logical_bytes"],unique_bytes=manifest["unique_bytes"],complete_gzip_CRC_and_EOF=True,all_unique_complete_SHA256_equal=True,all_original_versions_unchanged=True,parts=rows,elapsed_seconds=time.monotonic()-start,native_reexecuted=False,aggregate_cgroup_admission=False,supervised65_gate_admission=False,runtime_qualified=False)
rp=save(out/"REPORT.json",enc(report));save(out/"PARTS.json",enc(dict(parts=rows,compressed_capsule=pin(gzraw),manifest=mp,report=rp)))
print(json.dumps({k:report[k] for k in("status","compressed_capsule","decoded_tar","all_logical_files","unique_contents","logical_bytes","unique_bytes","elapsed_seconds")},sort_keys=True))
