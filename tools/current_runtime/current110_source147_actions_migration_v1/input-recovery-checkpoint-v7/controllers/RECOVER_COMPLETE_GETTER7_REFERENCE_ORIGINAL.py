#!/usr/bin/env python3
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v7");OUT=ROOT/"getter7-reference-recovery-v1";OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in ("bytes","sha256")}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(p,expected):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary input");a=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   a.append(b)
  after=fields(os.fstat(fd))
 finally:os.close(fd)
 b=b"".join(a);need(before==after and len(b)==before["size"]and pin(b)==expected,"whole source and nine fields");reads.append(dict(path=str(p),**pin(b),before=before,after=after));return b
def put(name,b):
 p=OUT/name
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def endpoint(row,key="text"):
 b=row[key].encode();need(pin(b)==ident(row),"whole endpoint pin");return b
def once(b,a,z):
 need(b.count(a)==1,"one full preimage");out=b.replace(a,z,1);need(out.count(z)==1 and out.replace(z,a,1)==b,"one full inverse");return out
start=time.monotonic();steps=[];operations=[]
report=dict(schema="heptatorch.source147.exact-getter7-reference-four-root-inverse.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 d=parse(read(ROOT/"prior-owner-complete-v1/COMPLETE_DECODED.json",dict(bytes=34053785,sha256="b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d")))
 current=endpoint(d["complete_current_semantic_runtime"],"whole_utf8")
 need(pin(current)==dict(bytes=15668588,sha256="e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4"),"complete independently supplied source")
 raw=read(ROOT/"ROOT_COMPONENT_PATCH_SPEC.original.json",dict(bytes=765260,sha256="2fb0a211502f92331c3a0057f49dde5a13721ac4391a26cfe67f2fe3953f6491"));spec=parse(raw)
 need(len(spec["functions"])==4 and spec["new_functions"]==0,"all original four root function endpoints")
 need([x["name"]for x in spec["functions"]]==d["root_component"]["exact_root_functions"],"original complete root component identity")
 body=current
 for row in reversed(spec["functions"]):
  before=row["whole_before"].encode();after=row["whole_after"].encode()
  need(pin(before)==row["before"]and pin(after)==row["after"]and body.count(after)==1,"whole function endpoints and unique actual position")
  at=body.index(after);result=body[:at]+before+body[at+len(after):]
  need(result[:at]+after+result[at+len(before):]==body,"complete immediate source inverse")
  steps.append(dict(name=row["name"],offset=at,before=pin(body),after=pin(result),removed=pin(after),inserted=pin(before)));operations.append((after,before));body=result
 target=dict(bytes=15665535,sha256="2cb17f94b7d899327aa673594ae72d193f84fa3ff23fea55adb7e51e0db39056")
 need(pin(body)==target,"complete independently fixed original getter7 reference")
 need(len(re.findall(rb"(?m)^fn ",body))==4460,"entire original function population")
 replay=body
 for step,(a,b)in zip(reversed(steps),reversed(operations)):
  need(pin(replay)==step["after"]and replay[step["offset"]:step["offset"]+len(b)]==b,"whole positioned inverse preimage")
  replay=replay[:step["offset"]]+a+replay[step["offset"]+len(b):]
  need(pin(replay)==step["before"],"whole positioned inverse result")
 need(replay==current,"entire current19 source restored")
 report.update(status="PASS_EXACT_ORIGINAL_BYTES",output=put("COMPLETE_GETTER7_REFERENCE_ORIGINAL.hepta",body),complete_source_inverse=pin(replay),steps=steps,original_root_patch=pin(raw),original_root_patch_physical_runtime=spec["expected_runtime"],source_input_semantic_runtime=pin(current),physical_and_semantic_runtime_identities_kept_distinct=True,all_four_original_function_pairs_used=True,original_source_count=4460)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),steps=steps)
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],error=report.get("error"),elapsed_seconds=report["elapsed_seconds"],output=report.get("output")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_EXACT_ORIGINAL_BYTES"else 1)
