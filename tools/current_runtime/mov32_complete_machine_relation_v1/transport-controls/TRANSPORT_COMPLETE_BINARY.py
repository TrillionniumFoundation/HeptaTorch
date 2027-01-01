#!/usr/bin/env python3
"""Whole-byte read-only custody of the completed unique Adam28 execution; no native or model."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,traceback,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def phy(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular complete file, no symlink");return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns")}
def whole(p):
 v=phy(p);s=hashlib.sha256();g=hashlib.sha1(b"blob "+str(v["size"]).encode()+b"\0");n=0
 with p.open("rb")as f:
  while True:
   b=f.read(262144)
   if not b:break
   s.update(b);g.update(b);n+=len(b)
 need(n==v["size"]and phy(p)==v,"complete immutable physical source and EOF")
 return dict(path=str(p),physical=v,content=dict(bytes=n,sha256=s.hexdigest(),git_blob_sha=g.hexdigest()))
def normalized(n):
 p=PurePosixPath(n);need(n and not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n,"normalized member")
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(p.read_bytes()==b,"complete output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--input",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time()
 original=whole(a.input);parts=[];offset=0;h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(original["content"]["bytes"]).encode()+b"\0")
 with a.input.open("rb")as f:
  while True:
   b=f.read(524288)
   if not b:break
   name="part-%04d.b64"%(len(parts)+1);raw=base64.b64encode(b)+b"\n";put(a.output/name,raw);need(base64.b64decode(raw)==b,"full transport inverse");parts.append(dict(file=name,offset=offset,decoded=pin(b),transport=pin(raw)));offset+=len(b);h.update(b);g.update(b)
 need(dict(bytes=offset,sha256=h.hexdigest(),git_blob_sha=g.hexdigest())==original["content"]and whole(a.input)==original,"whole source and transport equal")
 hh=hashlib.sha256();gg=hashlib.sha1(b"blob "+str(offset).encode()+b"\0");n=0
 for row in parts:
  b=base64.b64decode((a.output/row["file"]).read_bytes());need(pin(b)==row["decoded"]and n==row["offset"],"complete stored part/offset");hh.update(b);gg.update(b);n+=len(b)
 need(dict(bytes=n,sha256=hh.hexdigest(),git_blob_sha=gg.hexdigest())==original["content"],"complete reconstructed source")
 r=dict(schema="heptatorch.full-binary-transport.v1",status="PASS_COMPLETE_BINARY_TRANSPORT",input=original,parts=parts,CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,native_execution=False,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19))
 need(r["CPU_seconds"]<=30 and r["wall_seconds"]<=45,"actual transport budget");put(a.output/"INDEX.json",enc(r));print(json.dumps(dict(status=r["status"],input=original["content"],parts=len(parts))),flush=True)
if __name__=="__main__":main()
