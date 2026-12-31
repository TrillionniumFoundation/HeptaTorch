#!/usr/bin/env python3
import argparse,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in ("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(path,expected):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=fields(os.fstat(fd));need(stat.S_ISREG(a["mode"]),"ordinary input");chunks=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   chunks.append(b)
  z=fields(os.fstat(fd))
 finally:os.close(fd)
 b=b"".join(chunks);need(a==z and len(b)==a["size"]and pin(b)==expected,"all bytes EOF and nine fields");reads.append(dict(path=path,**pin(b),before=a,after=z));return b
def put(out,name,b):
 p=out/name
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--semantic",required=True);p.add_argument("--semantic-bytes",type=int,required=True);p.add_argument("--semantic-sha256",required=True);p.add_argument("--physical-bytes",type=int,required=True);p.add_argument("--physical-sha256",required=True);p.add_argument("--projection",required=True);p.add_argument("--query-after",required=True);p.add_argument("--output",required=True);a=p.parse_args()
out=Path(a.output);out.mkdir(exist_ok=False);start=time.monotonic();report=dict(schema="heptatorch.source147.original33-physical-byte-reconstruction.v1",status="FAILED",resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824),original_programs_executed=False,SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None);steps=[];ops=[]
try:
 source=read(a.semantic,dict(bytes=a.semantic_bytes,sha256=a.semantic_sha256))
 raw=read(a.projection,dict(bytes=75067,sha256="31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103"));projection=json.loads(raw)
 query=read(a.query_after,dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"))
 need(len(projection["functions"])==33,"all original33");body=source
 for name,row in reversed(list(projection["functions"].items())):
  semantic=row["semantic"]["text"].encode();physical=row["physical"]["text"].encode();need(pin(semantic)==ident(row["semantic"])and pin(physical)==ident(row["physical"]),"complete original endpoint bodies")
  actual=query if name=="native_f32_graph_external_owner_r46_v1"else physical
  need(body.count(semantic)==1,"one exact semantic body");at=body.index(semantic);after=body[:at]+actual+body[at+len(semantic):]
  need(after.count(actual)==1 and after.replace(actual,semantic,1)==body,"complete actual physical inverse")
  steps.append(dict(name=name,offset=at,before=pin(body),after=pin(after),removed=pin(semantic),inserted=pin(actual),actual_query_override=name=="native_f32_graph_external_owner_r46_v1"));ops.append((semantic,actual));body=after
 need(pin(body)==dict(bytes=a.physical_bytes,sha256=a.physical_sha256),"whole independently fixed original physical bytes")
 replay=body
 for s,(semantic,physical)in zip(reversed(steps),reversed(ops)):
  at=s["offset"];need(pin(replay)==s["after"]and replay[at:at+len(physical)]==physical,"whole reverse endpoint")
  replay=replay[:at]+semantic+replay[at+len(physical):];need(pin(replay)==s["before"],"whole reverse predecessor")
 need(replay==source,"complete semantic source restored")
 report.update(status="PASS",output=put(out,"COMPLETE_PHYSICAL.hepta",body),steps=steps,complete_forward_and_reverse=True,original33_population=True)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),steps=steps)
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put(out,"REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],elapsed_seconds=report["elapsed_seconds"],output=report.get("output"),error=report.get("error")),sort_keys=True));raise SystemExit(0 if report["status"]=="PASS"else 1)
