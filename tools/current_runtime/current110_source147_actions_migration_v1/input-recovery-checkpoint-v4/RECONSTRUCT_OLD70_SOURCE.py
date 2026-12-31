#!/usr/bin/env python3
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v4");OUT=ROOT/"old70-positioned-recovery-v1";OUT.mkdir(exist_ok=False)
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
start=time.monotonic();steps=[];report=dict(schema="heptatorch.source147.old70-exact-positioned-reconstruction.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 d=parse(read(ROOT/"current-owner130-recovered-v1/COMPLETE_DECODED.json",dict(bytes=41509388,sha256="ed6c3bf36f41f2af98fbc16b4969b86ac9bd01e8c13b191dd02beafac028d99a")))
 current=endpoint(d["complete_current_semantic"],"whole_utf8");old=parse(endpoint(d["prior47_spec"],"whole_utf8"));new=parse(endpoint(d["current_spec"],"whole_utf8"));baseline=endpoint(d["original4456_baseline"],"whole_utf8")
 need(old["parent_runtime"]==new["parent_runtime"]==pin(baseline)and len(old["functions"])==70 and len(old["new_helpers"])==5 and len(new["functions"])==130 and len(new["new_helpers"])==14,"complete original 70/5 and current130/14 populations")
 need(set(old["functions"])<=set(new["functions"])and set(old["new_helpers"])<=set(new["new_helpers"]),"complete original subset")
 for label,spec in (("old",old),("current",new)):
  for name,row in spec["functions"].items():
   a=endpoint(row["before"]);b=endpoint(row["after"]);value=a
   for edit in row["exact_edits"]:value=once(value,edit["before"].encode(),edit["after"].encode())
   need(value==b,"every complete function edit "+label+" "+name)
   for edit in reversed(row["exact_edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
   need(value==a,"every complete function inverse "+label+" "+name)
  for row in spec["new_helpers"].values():endpoint(row)
 body=current;operations=[]
 def edit(kind,name,a,b):
  global body
  need(body.count(a)==1,"unique actual complete body position");at=body.index(a);after=body[:at]+b+body[at+len(a):]
  need(after[:at]+a+after[at+len(b):]==body,"complete immediate inverse")
  steps.append(dict(kind=kind,name=name,offset=at,before=pin(body),after=pin(after),removed=pin(a),inserted=pin(b)));operations.append((a,b));body=after
 for name,row in new["functions"].items():
  a=endpoint(row["after"]);base=endpoint(row["before"])
  if name in old["functions"]:need(old["functions"][name]["before"]==row["before"],"same original before endpoint");b=endpoint(old["functions"][name]["after"])
  else:b=base
  edit("function",name,a,b)
 for name,row in new["new_helpers"].items():edit("helper",name,endpoint(row),endpoint(old["new_helpers"][name])if name in old["new_helpers"]else b"")
 target=dict(bytes=15708918,sha256="d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c")
 need(pin(body)==target,"complete independently fixed original70 source")
 need(len(re.findall(rb"(?m)^fn ",body))==4461,"complete source function population")
 replay=body
 for step,(a,b)in zip(reversed(steps),reversed(operations)):
  need(pin(replay)==step["after"]and replay[step["offset"]:step["offset"]+len(b)]==b,"whole positioned reverse before")
  replay=replay[:step["offset"]]+a+replay[step["offset"]+len(b):]
  need(pin(replay)==step["before"],"whole positioned reverse after")
 need(replay==current,"complete original current source restored")
 report.update(status="PASS",output=put("COMPLETE_PRIOR70_SEMANTIC.hepta",body),complete_actual_source_inverse=pin(replay),steps=steps,complete_function_rows=200,complete_helper_rows=19,original_function_count=4461)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),steps=steps)
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],elapsed_seconds=report["elapsed_seconds"],error=report.get("error"),output=report.get("output")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
