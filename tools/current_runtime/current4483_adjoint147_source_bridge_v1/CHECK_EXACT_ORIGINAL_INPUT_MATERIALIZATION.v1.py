#!/usr/bin/env python3
"""Materialize exact Git text inputs in a newly owned recovery directory."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
PLAN=ROOT/"ORIGINAL_INPUT_MATERIALIZATION_PLAN.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
raw=PLAN.read_bytes();p=json.loads(raw);assert p["schema"]=="heptatorch.source4483.adjoint.original-local-materialization.v1" and len(p["files"])==37
seen=set();rows=[]
for r in p["files"]:
 name=r["name"];assert name not in seen and name and not name.startswith("/") and all(x not in("",".","..")for x in name.split("/"));seen.add(name)
 path=ROOT/"original-recovery"/name;st=path.lstat();assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
 b=path.read_bytes();want={k:r[k]for k in("bytes","sha256")};adjustment=None
 if pin(b)!=want:
  assert b.endswith(b"\n") and pin(b[:-1])==want and git(b[:-1])==r["git_blob_sha"]
  adjustment=dict(kind="remove-one-observed-transport-added-terminal-LF",before=pin(b),after=want)
  with path.open("r+b")as f:f.truncate(len(b)-1);f.flush();os.fsync(f.fileno())
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=fields(os.fstat(fd))
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
  c=fields(os.fstat(fd));n=fields(path.lstat())
 finally:os.close(fd)
 assert a==c==n and pin(b)==want and git(b)==r["git_blob_sha"]
 rows.append(dict(path=str(path),**want,git_blob_sha=r["git_blob_sha"],before=a,after=c,named=n,whole_EOF=True,transport_adjustment=adjustment))
report=dict(schema="heptatorch.source4483.adjoint.actual-local-Git-input-readback.v1",status="PASS",plan=pin(raw),files=rows,file_count=len(rows),total_bytes=sum(r["bytes"]for r in rows),historical_entities_recreated=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
target=ROOT/"ORIGINAL_INPUT_MATERIALIZATION_REPORT.json"
with target.open("xb")as f:f.write(enc(report))
print(json.dumps(dict(status=report["status"],files=len(rows),bytes=report["total_bytes"],report=pin(target.read_bytes()))))
