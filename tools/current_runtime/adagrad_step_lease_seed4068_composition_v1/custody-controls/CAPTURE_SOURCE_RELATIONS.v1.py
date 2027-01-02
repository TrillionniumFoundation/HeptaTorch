#!/usr/bin/env python3
"""Bounded whole-file custody only; original source/native/model tasks are not repeated."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ver(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary fixed file");return tuple(getattr(s,n)for n in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def read(p):
 before=ver(p);b=p.read_bytes();need(ver(p)==before,"stable complete physical read");return b,before
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole exclusive write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);need(os.nice(0)==19,"nice19")
 start=time.monotonic();cpu=time.process_time();qb,qv=read(a.request);q=json.loads(qb);need(q["limits"]==dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),"fixed original custody limits")
 out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"fresh independent custody output");out.mkdir(parents=True)
 rows=[];names=set();total=0
 for item in q["files"]:
  name=item["path"];need(name not in names,"unique declared original");names.add(name)
  p=Path(item["source"]);b,v=read(p);need({k:pin(b)[k]for k in("bytes","sha256")}==item["content"],"whole fixed declared pin "+name)
  total+=len(b);need(total<=q["total_decoded_cap"]==33554432,"whole decoded cap")
  z=zlib.compress(b,9);d=zlib.decompressobj();back=d.decompress(z,len(b)+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and back==b,"complete compression inverse")
  rows.append(dict(path=name,source=str(p),content=pin(b),source_physical=v,codec="zlib+base64",compressed=pin(z),data_base64=base64.b64encode(z).decode()))
 carrier=dict(schema="heptatorch.dd860-plus4068.complete-source-originals-carrier.v1",files=rows,total_original_bytes=total,total_files=len(rows),all_raw_identity_values_preserved=True)
 cb=enc(carrier);put(out/"COMPLETE_SOURCE_CARRIER.json",cb)
 reread=json.loads((out/"COMPLETE_SOURCE_CARRIER.json").read_bytes());need(len(reread["files"])==len(q["files"]),"whole carrier census")
 for item,back in zip(q["files"],reread["files"]):
  need(back["path"]==item["path"]and back["source"]==item["source"],"exact ordered names")
  z=base64.b64decode(back["data_base64"],validate=True);need(pin(z)==back["compressed"],"complete compressed pin")
  d=zlib.decompressobj();b=d.decompress(z,back["content"]["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==back["content"],"all decoded bytes and exact stream EOF")
  physical,version=read(Path(item["source"]));need(physical==b and version==tuple(back["source_physical"]),"complete original final physical read")
 after,av=read(a.request);need(after==qb and av==qv,"request final physical read")
 used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,"original bounds")
 report=dict(schema="heptatorch.dd860-plus4068.complete-source-custody.v1",status="PASS_COMPLETE_ORIGINALS_CARRIER_AND_EXACT_INVERSE",request=pin(qb),carrier=pin(cb),total_files=len(rows),total_original_bytes=total,limits=q["limits"],CPU_seconds=used,wall_seconds=wall,all_originals_final_read=True,native_executed=False,Torch_executed=False,source_VM_executed=False,prior_failures_unchanged=True,files=[{k:r[k]for k in("path","source","content","compressed","source_physical")}for r in rows])
 put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps({k:report[k]for k in("status","carrier","total_files","total_original_bytes","CPU_seconds","wall_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":main()
