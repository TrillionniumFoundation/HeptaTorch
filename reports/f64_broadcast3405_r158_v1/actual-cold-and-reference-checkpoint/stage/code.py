#!/usr/bin/env python3
"""Stage complete frozen build inputs on the explicit host; no compiler or tensor execution."""
import ast,hashlib,json,os,stat,zlib
from pathlib import Path
ROOT=Path("/data/heptatorch-ng6-broadcast3405-h-cold-r158-v2")
ARCHIVE=Path("/data/heptatorch-ng6-broadcast3405-h-cold-r158-v1.packet.json.gz")
GZIP=dict(bytes=665789,sha256="1290be6c5ccc2538d7cd258ba1bcea1f1db53efb14ef340d23580b847013638f")
PACKET=dict(bytes=3117564,sha256="36e9333da88b9dc9a2dbddc5ef10d6c1b284a891c7991395e0baa39677775b06")
ORIGINAL_PACKET=dict(bytes=3117564,sha256="99f61d819f8f4a05e2f830c6bd7ecc46a45d8194dcefc9cbbf1e9565e85f85f4")
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 a=p.lstat();need(p.resolve()==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary input");raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 need(want is None or pin(raw)==want,"whole frozen input "+str(p));return raw
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==0o644,"whole staged file and mode");return pin(b)
os.umask(0o022);gz=read(ARCHIVE,GZIP);d=zlib.decompressobj(31);raw=d.decompress(gz,PACKET["bytes"]+1)
need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"" and pin(raw)==ORIGINAL_PACKET,"whole original bounded gzip and packet")
need(raw.count(b"/data/heptatorch-ng6-broadcast3405-h-cold-r158-v1")==1,"one exact original packet root literal")
raw=raw.replace(b"/data/heptatorch-ng6-broadcast3405-h-cold-r158-v1",b"/data/heptatorch-ng6-broadcast3405-h-cold-r158-v2")
need(pin(raw)==PACKET,"complete independent-root packet inverse, all112 original members unchanged")
p=json.loads(raw);need(p["root"]==str(ROOT) and len(p["files"])==112,"complete explicit build namespace")
asts=0
for name,row in p["files"].items():
 n=Path(name);need(not n.is_absolute() and ".." not in n.parts and pin(row["text"].encode())==row["pin"],"complete bounded frozen member "+name)
 if name.endswith(".py"):ast.parse(row["text"],filename=name);asts+=1
external={}
for name,want in p["external_inputs"].items():external[name]=pin(read(Path(name),want))
ROOT.mkdir(parents=False,exist_ok=False);rows={}
for name,row in p["files"].items():rows[name]=put(ROOT/name,row["text"].encode())
put(ROOT/"frozen-package.json",raw)
for name,want in rows.items():read(ROOT/name,want)
for name,want in external.items():read(Path(name),want)
read(ARCHIVE,GZIP);read(ROOT/"frozen-package.json",PACKET)
report=dict(schema="heptatorch.broadcast3405.remote-source-staging.r158.v1",status="PASS_COMPLETE112_FROZEN_COLD_INPUTS",packet=PACKET,gzip=GZIP,files=rows,python_ASTs=asts,external_inputs=external,all_inputs_reread=True,source_gate_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False)
put(ROOT/"stage-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],files=len(rows),ASTs=asts)),flush=True)
