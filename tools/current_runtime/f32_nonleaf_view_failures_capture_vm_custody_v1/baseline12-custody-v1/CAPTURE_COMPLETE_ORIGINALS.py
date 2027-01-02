#!/usr/bin/env python3
"""Read-only complete preservation of the actual failed baseline12, its controls and raw I/O."""
import hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path
SRC=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/native-view12-baseline-v1")
OUT=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/baseline12-custody-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(45)
OUT.mkdir(exist_ok=False)
for rel,w in[("result/REPORT.json",(796072,"1777f56777b4215c5db143b33a40779e0e189aa7c1deedc316de3def40ea3c41")),("process/TERMINAL.json",(3520,"9c7a740131f2b45380b70ff48d085c15f67e26d113c3ebc57c3d61a71325706e"))]:
 b=(SRC/rel).read_bytes();assert(len(b),pin(b)["sha256"])==w
j=json.loads((SRC/"result/REPORT.json").read_bytes());assert len(j["cases"])==12 and j["passed_cases"]==0 and j["completed_stages"]==12
for row in j["cases"]:
 p=SRC/"result"/("case-%02d"%row["case"])
 for name,w in row["complete_saved_files"].items():assert pin((p/name).read_bytes())==w
files=sorted(p for p in SRC.rglob("*")if p.is_file());assert all(not p.is_symlink()for p in SRC.rglob("*"))
rows=[];raws={}
for p in files:
 rel=p.relative_to(SRC).as_posix();s=physical(p);b=p.read_bytes();assert physical(p)==s
 rows.append(dict(path=rel,content=pin(b),physical_decimal_strings=s));raws[rel]=b
index=enc(dict(schema="heptatorch.f32-nonleaf-seed.original-baseline12-complete-custody.v1",source=str(SRC),source_job="1a2d602f89e-2493-14aa",original_status="FAIL",new_native_execution=False,original_files=len(rows),original_bytes=sum(x["content"]["bytes"]for x in rows),files=rows))
put(OUT/"INDEX.json",index)
zpath=OUT/"COMPLETE_ORIGINALS.zip"
with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for rel,b in[("INDEX.json",index)]+[("originals/"+r["path"],raws[r["path"]])for r in rows]:
  i=zipfile.ZipInfo(rel,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,b)
with zipfile.ZipFile(zpath)as z:
 assert z.testzip()is None and len(z.infolist())==len(rows)+1 and z.read("INDEX.json")==index
 for row in rows:assert z.read("originals/"+row["path"])==raws[row["path"]]
for row in rows:
 p=SRC/row["path"];assert physical(p)==row["physical_decimal_strings"]and p.read_bytes()==raws[row["path"]]
report=dict(schema="heptatorch.f32-nonleaf-seed.original-baseline12-custody-report.v1",status="PASS_COMPLETE_ORIGINAL_FAILED_EXECUTION_CAPTURE_AND_INVERSE",source_job="1a2d602f89e-2493-14aa",original_status="FAIL",original_files=len(rows),original_bytes=sum(x["content"]["bytes"]for x in rows),ZIP=pin(zpath.read_bytes()),INDEX=pin(index),complete_readback_CRC_member_population=True,complete_file_bytes_and_physical_after_unchanged=True,new_native_execution=False,limits=dict(CPU_seconds=30,wall_seconds=45,AS_bytes=268435456),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
assert report["CPU_seconds"]<=30 and report["wall_seconds"]<=45
put(OUT/"REPORT.json",enc(report));print(json.dumps(report),flush=True)
