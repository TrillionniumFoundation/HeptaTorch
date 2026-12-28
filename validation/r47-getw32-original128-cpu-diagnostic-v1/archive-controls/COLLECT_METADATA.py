"""Archive exact completed diagnostic metadata; keep raw large evidence separately identified."""
import base64,hashlib,json,os,stat,sys,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def read(p):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size<50000000;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"));assert len(b)==a.st_size;return b
assert len(sys.argv)==4
qb=Path(sys.argv[1]).read_bytes();assert pin(qb)["sha256"]==sys.argv[2];q=json.loads(qb);start=time.monotonic();out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
files={}
def add(name,path):
 b=read(path)
 if name in files:assert files[name]["whole_utf8"].encode()==b;return
 files[name]=dict(path=str(path),**pin(b),whole_utf8=b.decode("utf-8"))
for name,e in q["fixed"].items():
 add(name,e["path"]);assert {k:files[name][k]for k in("bytes","sha256")}=={k:e[k]for k in("bytes","sha256")}
for prefix,root in q["directories"].items():
 ps=sorted(Path(root).iterdir());assert len(ps)<=64
 for p in ps:
  if p.is_dir():continue
  assert p.is_file();add(prefix+"/"+p.name,p)
r=json.loads(files["native/REPORT.json"]["whole_utf8"]);m=json.loads(files["native/DIAGNOSTIC_CPU_REPORT.json"]["whole_utf8"]);a=json.loads(files["analysis/REPORT.json"]["whole_utf8"])
assert r["status"]=="PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY"and a["status"]=="PASS_COMPLETE_RAW_TIMING_AND_FRAME_ATTRIBUTION_ONLY"
payload=dict(schema="r47.original128.complete-metadata-archive.v1",raw_events_owner_wire_embedded=False,retained_raw=dict(events=m["events"],complete_hashed_native_artifacts=r["artifacts"],full_host_readback=a["checked_files"]),files=files)
raw=enc(payload);packed=zlib.compress(raw,9);b64=base64.b64encode(packed);parts=[]
for i,at in enumerate(range(0,len(b64),524288)):
 name="parts/originals.%03d.zlib.b64"%i;p=put(out/name,b64[at:at+524288]+b"\n");parts.append(dict(file=name,bytes=p["bytes"],sha256=p["sha256"]))
index=dict(schema="r47.original128.metadata-archive-index.v1",decoded=pin(raw),compressed=pin(packed),base64_bytes=len(b64),parts=parts,files={n:{k:e[k]for k in("path","bytes","sha256")}for n,e in files.items()},raw_events_owner_wire_embedded=False)
ip=put(out/"INDEX.json",index);put(out/"INDEX_LOCK.json",dict(index={k:ip[k]for k in("bytes","sha256")}))
vb=read(q["verifier"]["path"]);assert pin(vb)=={k:q["verifier"][k]for k in("bytes","sha256")};vp=put(out/"VERIFY.py",vb)
result=dict(schema="r47.original128.metadata-archive-production.v1",status="PASS_EXACT_METADATA_PACKED",files=len(files),original_utf8_bytes=sum(e["bytes"]for e in files.values()),decoded=pin(raw),compressed=pin(packed),index=ip,verifier=vp,parts=parts,raw_events_owner_wire_embedded=False,native_executed=False,elapsed_seconds=time.monotonic()-start)
rp=put(out/"ARCHIVE_REPORT.json",result);hp=put(out/"HANDOFF.json",dict(status=result["status"],report=rp,index=ip,verifier=vp))
print(json.dumps(dict(status=result["status"],files=len(files),report=rp,handoff=hp,decoded=pin(raw),compressed=pin(packed)),sort_keys=True),flush=True)
