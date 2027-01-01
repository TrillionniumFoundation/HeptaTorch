#!/usr/bin/env python3
"""Lossless transport of complete source relation and pure-scalar observations; no algorithm execution."""
import argparse,base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole new transport")
 need(p.read_bytes()==b,"whole readback")
def decode(raw):
 d=zlib.decompressobj();out=d.decompress(raw,33554433);need(len(out)<=33554432 and not d.unconsumed_tail,"bounded whole decoded body");out+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,"exact zlib checksum EOF");return out
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--base",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time()
 out=a.base/"source-v6-scalar-complete-transport-v1";out.mkdir(exist_ok=False)
 sr=json.loads((a.base/"actual-source-v6-v1/result/REPORT.json").read_bytes());vr=json.loads((a.base/"actual-scalar-v6-v2/result/REPORT.json").read_bytes())
 spec=[("source",a.base/"actual-source-v6-v1/result/COMPLETE_SOURCE_RELATION.json.zlib",True,sr["complete_source_relation"]["compressed"],sr["complete_source_relation"]["decoded"]),("scalar",a.base/"actual-scalar-v6-v2/result/COMPLETE_SCALAR_OBSERVATIONS.json",False,vr["complete_observations"],vr["complete_observations"])]
 records=[]
 for role,p,already_zlib,rawpin,bodypin in spec:
  raw=p.read_bytes();need(all(pin(raw)[k]==v for k,v in rawpin.items()),"actual report binds whole input "+role)
  body=decode(raw)if already_zlib else raw;need(all(pin(body)[k]==v for k,v in bodypin.items()),"actual report binds whole decoded "+role)
  compressed=raw if already_zlib else zlib.compress(raw,6);need(decode(compressed)==body,"complete transport inverse "+role)
  rd=out/role;rd.mkdir();rows=[];recovered=bytearray()
  for index,offset in enumerate(range(0,len(compressed),196608)):
   b=compressed[offset:offset+196608];v=dict(schema="heptatorch.complete-zlib-transport-part.v1",role=role,index=index,offset=offset,content=pin(b),base64=base64.b64encode(b).decode("ascii"));pb=enc(v);name=f"part-{index:04d}.json";put(rd/name,pb)
   j=json.loads((rd/name).read_bytes());decoded=base64.b64decode(j["base64"],validate=True);need(j["offset"]==len(recovered)and j["index"]==index and pin(decoded)==j["content"],"exact part ordinal/pin");recovered.extend(decoded);rows.append(dict(path=role+"/"+name,content=pin(pb),decoded=pin(b),offset=offset))
  need(bytes(recovered)==compressed and decode(bytes(recovered))==body and p.read_bytes()==raw,"complete source/encoded body after inverse")
  records.append(dict(role=role,original_path=str(p),original_input=pin(raw),encoded_zlib=pin(compressed),decoded=pin(body),parts=rows,complete_CRC_EOF_inverse=True,source_unchanged=True))
 result=dict(schema="heptatorch.adam-lowprecision.source-v6-scalar-complete-transport.v1",status="PASS_COMPLETE_SOURCE_AND_SCALAR_TRANSPORT",files=records,CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,native_executed=False,Torch_executed=False,source_VM_executed=False,limits=dict(CPU=10,alarm=15,AS=268435456,nice=19))
 need(result["CPU_seconds"]<=10 and result["wall_seconds"]<=15,"observed original transport bound");put(out/"INDEX.json",enc(result));print(json.dumps(dict(status=result["status"],index=pin((out/"INDEX.json").read_bytes()),parts=sum(len(r["parts"])for r in records),CPU_seconds=result["CPU_seconds"],wall_seconds=result["wall_seconds"])),flush=True)
if __name__=="__main__":main()
