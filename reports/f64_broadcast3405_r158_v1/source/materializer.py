#!/usr/bin/env python3
"""Materialize the complete frozen broadcast source capsule; no numerical execution."""
import base64,hashlib,json,stat,sys,zlib
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-ng6-broadcast3405-r158-v1")
PACKET={"bytes":2507035,"sha256":"ef64d015dc4103ae6eb5399d5f8fb5cd1bb3e1b7e3dcaea1c9eaf51540e36782"}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want):
    a=path.lstat();need(path.resolve()==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary input")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
    need(pin(raw)==want,"whole input pin "+str(path));return raw
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    need(path.read_bytes()==raw,"complete output "+str(path))
    return pin(raw)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source transport")
packet_raw=read(ROOT/"source-capsule.json",PACKET);p=json.loads(packet_raw)
need(p["root"]==str(ROOT) and len(p["files"])==50,"exact source namespace")
rows={}
for name,item in p["files"].items():
    relative=Path(name)
    need(not relative.is_absolute() and ".." not in relative.parts and relative.parts[0]=="source","bounded source file")
    raw=item["text"].encode();need(pin(raw)==item["pin"],"complete source member pin")
    rows[name]=put(ROOT/relative,raw)
a=p["parent_archive"];encoded=read(ROOT/a["path"],a["pin"])
gz=base64.b64decode(encoded.strip(),validate=True);need(pin(gz)==a["gzip"],"whole compressed parent")
d=zlib.decompressobj(31);raw=d.decompress(gz,a["source"]["bytes"]+1)
need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","one complete bounded gzip stream")
need(pin(raw)==a["source"],"entire fixed parent source")
rows["basis/aggregate.hepta"]=put(ROOT/"basis/aggregate.hepta",raw)
for name,want in rows.items():read(ROOT/name,want)
read(ROOT/"source-capsule.json",PACKET);read(ROOT/a["path"],a["pin"])
result=dict(schema="heptatorch.broadcast3405-source-materialization.r158.v1",status="PASS_COMPLETE_FROZEN_SOURCE_AND_PARENT_MATERIALIZATION",files=rows,packet=PACKET,parent=a["source"],candidate=p["expected_candidate"],all_inputs_reread=True,source_gate_executed=False,native_executed=False,Torch_executed=False)
put(ROOT/"materialization-report.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=result["status"],files=len(rows),parent=result["parent"])),flush=True)
