#!/usr/bin/env python3
"""Read only exact completed executions and preserve their original bytes."""
import argparse,hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--request",required=True,type=Path);a=p.parse_args()
request=a.request.read_bytes();q=json.loads(request);root=Path(q["root"]);out=Path(q["output"])
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(45);assert os.nice(0)==19
cpu=time.process_time();start=time.monotonic();out.mkdir(exist_ok=False)
for row in q["required"]:
 b=(root/row["path"]).read_bytes();assert all(pin(b)[k]==row[k]for k in("bytes","sha256"))
c=q["native_cases"];r=json.loads((root/c["report"]).read_bytes())
assert len(r["cases"])==c["expected_cases"]and r["passed_cases"]==c["expected_passed"]and r["completed_stages"]==c["expected_stages"]
for row in r["cases"]:
 for name,w in row["complete_saved_files"].items():assert pin((root/c["root"]/("case-%02d"%row["case"])/name).read_bytes())==w
paths=[]
for name in q["sources"]:
 directory=root/name;assert directory.is_dir()and not directory.is_symlink()
 all_entries=sorted(directory.rglob("*"));assert all(not x.is_symlink()for x in all_entries)
 paths.extend(x for x in all_entries if x.is_file())
assert len(paths)==len(set(paths))and 0<len(paths)<=q["max_original_files"]
rows=[];raws={}
for f in sorted(paths):
 s=physical(f);b=f.read_bytes();assert physical(f)==s
 rel=f.relative_to(root).as_posix();rows.append(dict(path=rel,content=pin(b),physical_decimal_strings=s));raws[rel]=b
assert sum(x["content"]["bytes"]for x in rows)<=q["max_original_bytes"]
index=enc(dict(schema="heptatorch.f32-view-lowrank.complete-originals-index.v1",source_root=str(root),request=pin(request),new_native_execution=False,original_files=len(rows),original_bytes=sum(x["content"]["bytes"]for x in rows),files=rows))
put(out/"INDEX.json",index);zpath=out/"COMPLETE_ORIGINALS.zip"
with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for rel,b in[("INDEX.json",index)]+[("originals/"+x["path"],raws[x["path"]])for x in rows]:
  zi=zipfile.ZipInfo(rel,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,b)
assert zpath.stat().st_size<=q["max_ZIP_bytes"]
with zipfile.ZipFile(zpath)as z:
 assert z.testzip()is None and len(z.infolist())==len(rows)+1 and z.read("INDEX.json")==index
 for x in rows:assert z.read("originals/"+x["path"])==raws[x["path"]]
for x in rows:
 f=root/x["path"];assert physical(f)==x["physical_decimal_strings"]and f.read_bytes()==raws[x["path"]]
assert a.request.read_bytes()==request
report=dict(schema="heptatorch.f32-view-lowrank.complete-originals-capture-report.v1",status="PASS_COMPLETE_ORIGINALS_CAPTURE_AND_WHOLE_INVERSE",original_files=len(rows),original_bytes=sum(x["content"]["bytes"]for x in rows),ZIP=pin(zpath.read_bytes()),INDEX=pin(index),request=pin(request),complete_CRC_members_and_bytes=True,whole_inputs_final_unchanged=True,new_native_execution=False,limits=q["limits"],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
assert report["CPU_seconds"]<=30 and report["wall_seconds"]<=45
put(out/"REPORT.json",enc(report));print(json.dumps(report),flush=True)
