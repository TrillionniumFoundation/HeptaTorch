#!/usr/bin/env python3
"""Whole-read fixed where runtime and extract unchanged production helpers for source review."""
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);signal.alarm(60)
start=time.monotonic();cpu=time.process_time()
root=Path("/tmp/heptatorch-where-bool-half-float-v1");assert not root.exists();root.mkdir()
source=Path("/tmp/heptatorch-where-ai395-continuation-cp166-v1/full64-source/runtime.hepta")
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
with source.open("rb")as f:
 before=os.fstat(f.fileno());assert stat.S_ISREG(before.st_mode)and before.st_nlink==1
 raw=f.read();after=os.fstat(f.fileno())
assert fields(before)==fields(after)
assert pin(raw)==dict(bytes=15675098,sha256="0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0")
defs={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw.decode(),re.M|re.S)};assert len(defs)==4483
names=["half_mul_result_dtype","half_mul_cast","dtype_width","u1524_rankn_where_conversion_geometry","u1524_rankn_i64_default_dense","u1524_rankn_i64_geometry"]
out=root/"unchanged-helpers";out.mkdir();rows=[]
for n in names:
 if n not in defs:continue
 body=defs[n].encode();p=out/(n+".hepta");p.write_bytes(body);assert p.read_bytes()==body
 rows.append(dict(name=n,**pin(body),git_blob_sha=git(body),calls=re.findall(r'"function":"([^"]+)"',defs[n]),path=str(p)))
report=dict(status="PASS_FIXED_RUNTIME_HELPER_EXTRACTION",source=str(source),source_body=pin(raw),source_physical_fields=fields(before),source_before_after_equal=True,functions=len(defs),helpers=rows,missing=[n for n in names if n not in defs],native_or_model_executed=False,wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
body=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(root/"HELPER_SOURCE_EXTRACTION.json").write_bytes(body);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=pin(body),helpers=rows,missing=report["missing"])),flush=True)
