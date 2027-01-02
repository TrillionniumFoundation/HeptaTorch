#!/usr/bin/env python3
"""Materialize exact immutable carriers from the separately verified original ZIPs."""
import argparse,base64,hashlib,json,os,resource,signal,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def expected(r):return{k:r[k]for k in("bytes","sha256","git_blob_sha")}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45)
cpu=time.process_time();start=time.monotonic();raw=a.transport.read_bytes();q=json.loads(raw);a.output.mkdir(exist_ok=False)
rows=[]
for ar in q["archives"]:
 z=Path(ar["original_archive_path"]).read_bytes();assert pin(z)==ar["ZIP"]
 pos=0
 for row in ar["carriers"]:
  off=row["archive_offset"];b=z[off:off+row["decoded_bytes"]];assert off==pos and len(b)==row["decoded_bytes"]and hashlib.sha256(b).hexdigest()==row["decoded_sha256"];pos+=len(b)
  body=(json.dumps(dict(schema="heptatorch.exact-archive-carrier.v1",offset=off,decoded_bytes=len(b),decoded_sha256=hashlib.sha256(b).hexdigest(),data_base64=base64.b64encode(b).decode()),separators=(",",":"))+"\n").encode()
  assert pin(body)==expected(row);put(a.output/row["path"],body);rows.append(dict(path=row["path"],content=pin(body)))
 assert pos==len(z)and Path(ar["original_archive_path"]).read_bytes()==z
put(a.output/"TRANSPORT.json",raw)
report=dict(status="PASS_EXACT_ALL_IMMUTABLE_CARRIERS_MATERIALIZED",files=len(rows),carrier_files=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,new_native_execution=False)
assert report["CPU_seconds"]<=30 and report["wall_seconds"]<=45
put(a.output/"PREPARATION_REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps({k:report[k]for k in("status","files","CPU_seconds","wall_seconds")}),flush=True)
