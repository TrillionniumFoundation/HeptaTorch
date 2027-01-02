#!/usr/bin/env python3
"""Read one exact original ZIP interval and freeze a canonical transport record."""
import base64,hashlib,json,os,stat,sys
from pathlib import Path
R=Path("/tmp/heptatorch-source-rel8-ci53261004416-local-v2")
P=R/"download/REL8_D7_FORMAL_53261004416_ORIGINAL.zip"
N=106689933; CHUNK=196608; COUNT=(N+CHUNK-1)//CHUNK
WHOLE="cad100c89f97b789254d1074ea854b99122c1096197500aae6898e7e2d11496b"
def physical(s):return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
i=int(sys.argv[1]);assert 0<=i<COUNT
s=P.lstat();before=physical(s);assert stat.S_ISREG(s.st_mode)and not P.is_symlink()and s.st_size==N
off=i*CHUNK;want=min(CHUNK,N-off)
with P.open("rb")as f:
 assert physical(os.fstat(f.fileno()))==before
 f.seek(off);b=f.read(want);assert len(b)==want
 assert physical(os.fstat(f.fileno()))==before
assert physical(P.lstat())==before
v={"schema":"heptatorch.rel8-ci53261004416.original-ZIP-interval.v1","run_id":53261004416,"artifact_id":18450713747,"archive":{"bytes":N,"sha256":WHOLE},"part_index":i,"part_count":COUNT,"offset":off,"chunk":pin(b),"source_physical":before,"data_base64":base64.b64encode(b).decode(),"EOF":off+len(b)==N}
raw=json.dumps(v,sort_keys=True,separators=(",",":"))+"\n"
d=R/"zip-transport-v3"/"parts";d.mkdir(parents=True,exist_ok=True);p=d/("part%04d.json"%i)
if p.exists():assert p.read_text()==raw
else:
 with p.open("x")as f:f.write(raw)
sys.stdout.write(raw)
