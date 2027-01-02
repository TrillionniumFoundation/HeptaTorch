#!/usr/bin/env python3
"""Restore exact fifteen source-custody originals. Does not run source, compiler, models or applications."""
import argparse,base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path,PurePosixPath
WANT={"bytes":2644050,"sha256":"e0e8eb4294229dfa3643efd7c9837f7a8088ccaeb1ad3c4df8e4cd28682cf7d3"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--carrier",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 started=time.monotonic();cpu=time.process_time();need(os.nice(0)==19,"original nice19")
 need(a.carrier.is_file()and not a.carrier.is_symlink(),"ordinary carrier");raw=a.carrier.read_bytes();need({k:pin(raw)[k]for k in WANT}==WANT,"exact whole frozen carrier")
 j=json.loads(raw);need(len(j["files"])==15 and j["total_files"]==15 and j["total_original_bytes"]==14278825,"exact declared census")
 need(a.output.is_absolute()and not a.output.exists(),"fresh independent output");a.output.mkdir(parents=True)
 names=set();total=0;rows=[]
 for f in j["files"]:
  n=f["path"];p=PurePosixPath(n);need(not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n and n not in names,"safe unique declared member");names.add(n)
  need(f["codec"]=="zlib+base64"and 0<=f["content"]["bytes"]<=8388608,"bounded raw member")
  z=base64.b64decode(f["data_base64"],validate=True);need(pin(z)==f["compressed"],"exact compressed bytes")
  d=zlib.decompressobj();b=d.decompress(z,f["content"]["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==f["content"],"complete decoded stream and exact original bytes")
  total+=len(b);need(total<=33554432,"original decoded cap")
  dst=a.output.joinpath(*p.parts);dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open("xb")as out:need(out.write(b)==len(b),"whole exclusive write");out.flush();os.fsync(out.fileno())
  need(dst.read_bytes()==b,"whole restored file readback");rows.append({"path":n,"content":pin(b)})
 need(total==14278825 and len(rows)==15,"complete original population")
 need(a.carrier.read_bytes()==raw and time.process_time()-cpu<=10 and time.monotonic()-started<=15,"whole unchanged input and original bounds");signal.alarm(0)
 print(json.dumps({"status":"PASS_EXACT15_CUSTODY_ORIGINALS_NEW_PHYSICAL_IDENTITY","files":rows,"bytes":total,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,"source_or_native_executed":False},sort_keys=True))
if __name__=="__main__":main()
