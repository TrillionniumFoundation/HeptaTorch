#!/usr/bin/env python3
"""Transport the complete original source inverse; no compilation, source checks or models."""
import base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
R=Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1");D=R/"proof-transport-v1"
EXPECTED={"bytes":4936474,"git_blob_sha":"523b9e55dbd69dace1759621acaacd621017e295","sha256":"e1c09977c9326886f2a24e6e534e65b2d54eb138b835241d34d68c5de43bea3b"}
ZEXPECTED={"bytes":852841,"git_blob_sha":"31a2288382111ce407f655fe6309fffe7e06b97e","sha256":"6c1a9abe6d9d98340657a88e79aab47b2d9901fe0d97c3516324837b8e702670"}
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
start,cpu=time.monotonic(),time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"exclusive whole write")
 need(p.read_bytes()==b,"full written readback")
need(not D.exists(),"fresh transport");D.mkdir();need(os.nice(0)==19,"nice19")
p=R/"result-v1/COMPLETE_SOURCE_CLIENT_RELATION.json";zp=p.with_suffix(".json.zlib")
b=p.read_bytes();z=zp.read_bytes();need(pin(b)==EXPECTED and pin(z)==ZEXPECTED,"whole originals")
de=zlib.decompressobj();out=de.decompress(z,len(b)+1)
need(de.eof and not de.unused_data and not de.unconsumed_tail and out+de.flush()==b,"complete bounded zlib inverse")
parts=[]
for i,off in enumerate(range(0,len(z),524288)):
 block=z[off:off+524288];raw=enc(dict(schema="heptatorch.lossless-zlib-source-inverse-part.v1",index=i,offset=off,content=pin(block),base64=base64.b64encode(block).decode()))
 name="part-%04d.json"%i;put(D/name,raw);parts.append(dict(path=name,offset=off,encoded=pin(raw),decoded=pin(block)))
rebuilt=b"".join(base64.b64decode(json.loads((D/x["path"]).read_bytes())["base64"],validate=True)for x in parts);need(rebuilt==z,"all parts exact inverse")
need(p.read_bytes()==b and zp.read_bytes()==z,"originals unchanged")
index=dict(schema="heptatorch.complete-source-inverse-zlib-carrier.v1",decoded=EXPECTED,compressed=ZEXPECTED,parts=parts,full_original_before_after_equal=True,whole_bounded_zlib_inverse=True)
put(D/"INDEX.json",enc(index));used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,"original bounds")
report=dict(status="PASS_COMPLETE_SOURCE_INVERSE_TRANSPORT_ONLY",index=pin(enc(index)),decoded=EXPECTED,compressed=ZEXPECTED,parts=len(parts),CPU_seconds=used,wall_seconds=wall,original_limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),native_VM_Torch_sourcegate_executed=False)
signal.alarm(0);put(D/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
