#!/usr/bin/env python3
import argparse,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate complete JSON field");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(p,expected):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary input");b=bytearray()
  while True:
   q=os.read(fd,1048576)
   if not q:break
   b.extend(q)
  after=fields(os.fstat(fd))
 finally:os.close(fd)
 need(before==after and len(b)==before["size"]and pin(b)==expected,"whole current read, EOF and nine fields");reads.append(dict(path=str(p),**pin(b),before=before,after=after));return bytes(b)
def put(root,name,b):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--source",required=True);p.add_argument("--bytes",type=int,required=True);p.add_argument("--sha256",required=True);p.add_argument("--spec",required=True);p.add_argument("--known",required=True);p.add_argument("--known-sha256",required=True);p.add_argument("--known-bytes",type=int,required=True);p.add_argument("--output",required=True);a=p.parse_args()
out=Path(a.output);out.mkdir(parents=True,exist_ok=False);start=time.monotonic();report=dict(schema="heptatorch.source147.exact-complete-archive-nested-string-recovery.v1",status="FAILED",resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824),numeric_json_values_not_reserialized=True,original_programs_executed=False,SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None)
found={};nodes=0;chars=0;parses=0;seen=set();parse_failures=[]
try:
 source_pin=dict(bytes=a.bytes,sha256=a.sha256);raw=read(a.source,source_pin);obj=parse(raw);del raw
 spec=parse(read(a.spec,dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356")))
 kb=read(a.known,dict(bytes=a.known_bytes,sha256=a.known_sha256));known=set(parse(kb));need(len(known)==679,"exact preceding known identity count")
 targets={}
 for r in spec["fixed_inputs"]:
  v=targets.setdefault(r["sha256"],dict(bytes=r["bytes"],sha256=r["sha256"],paths=[]));need(v["bytes"]==r["bytes"],"one fixed identity");v["paths"].append(r["path"])
 need(len(targets)==1215 and len(spec["fixed_inputs"])==2564,"all original input targets")
 sizes={v["bytes"]for v in targets.values()}
 def scan(x,path,chain,depth):
  global nodes,chars,parses
  nodes+=1;need(nodes<=2000000 and depth<=60,"bounded complete traversal")
  if isinstance(x,str):
   if x in seen:return
   seen.add(x);chars+=len(x);need(chars<=268435456,"bounded whole string population")
   origin=chain+[dict(json_pointer=path)];b=x.encode("utf-8")
   if len(b)in sizes:
    h=hashlib.sha256(b).hexdigest();v=targets.get(h)
    if v and v["bytes"]==len(b)and h not in found:found[h]=dict(**put(out,"bodies/"+h,b),fixed_paths=v["paths"],origin=origin,new_relative_to679=h not in known)
   if x.lstrip().startswith(("{","[")):
    try:y=parse(x)
    except (ValueError,TypeError)as error:parse_failures.append(dict(origin=origin,error_type=type(error).__name__))
    else:parses+=1;scan(y,[],origin+[dict(operation="parse_complete_UTF8_JSON_preserving_all_integer_values")],depth+1)
  elif isinstance(x,dict):
   for k,v in x.items():scan(v,path+[k],chain,depth+1)
  elif isinstance(x,list):
   for i,v in enumerate(x):scan(v,path+[i],chain,depth+1)
 scan(obj,[],[dict(source=dict(path=a.source,**source_pin))],0)
 fresh=[v for v in found.values()if v["new_relative_to679"]]
 report.update(status="PASS",matches=list(found.values()),complete_matches=len(found),new_bodies=len(fresh),new_bytes=sum(v["bytes"]for v in fresh),complete_JSON_parses=parses,invalid_JSON_candidates=parse_failures,unique_strings=len(seen),traversed_nodes=nodes,visited_string_characters=chars)
except BaseException as error:report.update(error_type=type(error).__name__,error=str(error),partial_matches=list(found.values()))
finally:
 usage=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maximum_rss_kib=usage.ru_maxrss);put(out,"REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],output=str(out),new_bodies=report.get("new_bodies"),new_bytes=report.get("new_bytes"),error=report.get("error")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
