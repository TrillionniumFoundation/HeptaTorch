#!/usr/bin/env python3
"""Preserve both exact original disp8 proof streams; no emitter or compiler execution."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat,time,zlib
EXPECTED=[
("COMPLETE_PHASE_CASES.jsonl.gz",1114130,"40a55d26401d07d9c34b3db62ccb36fd938fe1dd8f5c97f4343340e67025d393","COMPLETE_PHASE_CASES.jsonl",35044226,"31a6e2c3c20297af1bcd7873a8d2e459f10a50b9e175934a22f17e21859bd42f"),
("COMPLETE_PROOF.json.gz",43001,"89149980bf29cea66a7177e21da7aa5514cb5f942e2029c8dd1fcbc216c82662","COMPLETE_PROOF.json",637693,"164235cdfb6897dad9975b77b22661f39454029b844ca36a2628d7450a9adb80")]
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p,want=None):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)
 with p.open("rb") as f:b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();fields=lambda q:{k:getattr(q,k) for k in FIELDS}
 assert fields(a)==fields(c)==fields(d)
 if want:assert (len(b),pin(b)["sha256"])==want
 return b,{"path":str(p),**pin(b),"nine_fields":fields(a)}
def raw_json(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,o):
 b=raw_json(o)
 with p.open("xb") as f:f.write(b)
 return pin(b)
def main():
 t=time.monotonic();cpu=time.process_time();a=argparse.ArgumentParser();a.add_argument("--input",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 root=x.input.resolve(strict=True);out=x.output.absolute();assert not out.exists();out.mkdir(parents=True)
 parts=out/"parts";parts.mkdir();items=[];allparts=[];bound=[]
 for gzip_name,n,h,raw_name,rn,rh in EXPECTED:
  z,zpin=read(root/gzip_name,(n,h));raw,rpin=read(root/raw_name,(rn,rh));d=zlib.decompressobj(16+zlib.MAX_WBITS);decoded=d.decompress(z,rn+1)
  assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==raw
  records=[]
  for offset in range(0,len(z),196608):
   b=z[offset:offset+196608];row={"schema":"heptatorch.disp8.proof-compressed-part.v1","source_name":gzip_name,"source":pin(z),"offset":offset,"chunk":pin(b),"base64":base64.b64encode(b).decode("ascii")}
   name=f"part-{len(allparts):04d}.json";q=put(parts/name,row);record={"name":"parts/"+name,**q};records.append(record);allparts.append(record)
  items.append({"compressed_name":gzip_name,"compressed_original":zpin,"raw_name":raw_name,"raw_original":rpin,"parts":records})
  bound.extend([(root/gzip_name,zpin),(root/raw_name,rpin)])
 index={"schema":"heptatorch.disp8.complete-proofs-transport.v1","items":items,"part_bytes":196608,"parts":allparts,"part_count":len(allparts),"compressed_bytes":sum(i["compressed_original"]["bytes"] for i in items),"decoded_bytes":sum(i["raw_original"]["bytes"] for i in items),"native_or_model_executed":False}
 ip=put(out/"INDEX.json",index)
 for p,q in bound:assert read(p)[1]==q
 report={"schema":"heptatorch.disp8.complete-proofs-capture.v1","status":"PASS","index":ip,"items":items,"part_count":len(allparts),"whole_originals_equal_strict_single_gzip_inverse":True,"all_original_nine_fields_unchanged":True,"native_or_model_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-t}
 rp=put(out/"REPORT.json",report);print(json.dumps({"status":"PASS","report":rp,"index":ip,"parts":len(allparts)},sort_keys=True))
if __name__=="__main__":main()
