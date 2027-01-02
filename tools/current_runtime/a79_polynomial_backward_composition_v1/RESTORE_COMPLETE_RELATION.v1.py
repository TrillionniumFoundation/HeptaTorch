#!/usr/bin/env python3
"""Restore every byte of the original complete source/client inverse. No qualification transfer."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
EXPECTED={"bytes":1499,"sha256":"6ca20a72213797f338f6c038e3f553c54881e2fff8de841d61136f24739d3f26","git_blob_sha":"437202714b9385ab68d6a056f4f55d9e3e5f3ac2"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(all(not x.is_symlink()for x in(p,*p.parents)),"no input symlink")
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns");v=tuple(getattr(a,k)for k in keys)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and v==tuple(getattr(z,k)for k in keys)==tuple(getattr(p.lstat(),k)for k in keys),"stable entire ordinary input")
 return b,v
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"exclusive complete write")
 need(read(p)[0]==b,"whole restored readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--frozen",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 need(os.nice(0)==19 and not a.output.exists(),"nice19 and fresh restore");a.output.mkdir(parents=True)
 ip=a.frozen/"INDEX.json";ib,iv=read(ip);need(pin(ib)==EXPECTED,"complete fixed index");idx=json.loads(ib)
 need(idx["schema"]=="heptatorch.complete-source-inverse-zlib-carrier.v1","exact carrier schema")
 need([r["path"]for r in idx["parts"]]==["part-0000.json","part-0001.json"],"exact two part population")
 need({p.name for p in a.frozen.glob("part-*.json")}=={r["path"]for r in idx["parts"]},"complete observed part set")
 original=[];joined=bytearray()
 for i,row in enumerate(idx["parts"]):
  p=a.frozen/row["path"];b,v=read(p);need(pin(b)==row["encoded"],"whole raw transport part")
  obj=json.loads(b);piece=base64.b64decode(obj["base64"],validate=True)
  need(obj["schema"]=="heptatorch.lossless-zlib-source-inverse-part.v1"and obj["index"]==i and obj["offset"]==row["offset"]==len(joined),"exact ordered complete part")
  need(pin(piece)==row["decoded"]==obj["content"]and base64.b64encode(piece).decode()==obj["base64"],"whole decoded part canonical inverse")
  joined.extend(piece);original.append((p,b,v))
 z=bytes(joined);del joined;need(pin(z)==idx["compressed"],"whole compressed bytes")
 d=zlib.decompressobj();b=d.decompress(z,idx["decoded"]["bytes"]+1)
 need(len(b)<=idx["decoded"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded complete zlib EOF")
 b+=d.flush();need(pin(b)==idx["decoded"],"whole original relation bytes and identities")
 put(a.output/"COMPLETE_SOURCE_CLIENT_RELATION.json",b)
 for p,raw,v in original:again,av=read(p);need(again==raw and av==v,"all entire input parts unchanged")
 again,av=read(ip);need(again==ib and av==iv,"complete index unchanged")
 used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,"original pure restoration bounds")
 report=dict(schema="heptatorch.polynomial-backward.complete-inverse-restoration.v1",status="PASS_COMPLETE_ORIGINAL_RELATION_RESTORED_ONLY",index=EXPECTED,compressed=idx["compressed"],decoded=pin(b),parts=2,all_original_inputs_after_equal=True,new_qualification_granted=False,native_VM_Torch_source_gate_executed=False,CPU_seconds=used,wall_seconds=wall,original_limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 signal.alarm(0);put(a.output/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
