#!/usr/bin/env python3
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v7");OUT=ROOT/"complex196-nine-row-recovery-v1";OUT.mkdir(exist_ok=False)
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
report=dict(schema="heptatorch.source147.exact-complex196-nine-row-recovery.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 d=parse(read(ROOT/"prior-owner-complete-v1/COMPLETE_DECODED.json",dict(bytes=34053785,sha256="b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d")))
 baseline=endpoint(d["baseline"],"whole_utf8");current=endpoint(d["complete_current_semantic_runtime"],"whole_utf8")
 need(pin(baseline)==dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a")and pin(current)==dict(bytes=15668588,sha256="e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4"),"independently complete original source endpoints")
 spec_raw=endpoint(d["effective_original_spec"],"whole_utf8");spec=parse(spec_raw);cur=parse(endpoint(d["current_spec"],"whole_utf8"))
 need(len(spec["functions"])==9 and len(spec["new_helpers"])==3 and len(cur["functions"])==19 and len(cur["new_helpers"])==4,"complete original source populations")
 need(spec["parent_runtime"]==dict(bytes=15614335,sha256="72e89c044fe00728a42d5eb46e2957d4d411994729476a375c215fe55c6a45f2"),"retain distinct original spec parent identity")
 body=baseline
 def edit(kind,name,a,b,offset=None):
  global body
  if offset is None:need(body.count(a)==1,"one complete original function position");offset=body.index(a)
  else:need(a==b""and offset==len(body),"declared helper placement candidate")
  after=body[:offset]+b+body[offset+len(a):]
  need(after[:offset]+a+after[offset+len(b):]==body,"whole immediate byte inverse")
  steps.append(dict(kind=kind,name=name,offset=offset,before=pin(body),after=pin(after),removed=pin(a),inserted=pin(b)));operations.append((a,b));body=after
 for name,row in spec["functions"].items():
  a=endpoint(row["before"]);b=endpoint(row["after"]);need(row["before"]==cur["functions"][name]["before"],"complete9 before endpoints equal independently supplied current19 before endpoints")
  v=a
  for x in row["exact_edits"]:v=once(v,x["before"].encode(),x["after"].encode())
  need(v==b,"every complete declared original function edit")
  for x in reversed(row["exact_edits"]):v=once(v,x["after"].encode(),x["before"].encode())
  need(v==a,"every complete declared original function inverse")
  edit("complete_function",name,a,b)
 helpers=[]
 for name,row in spec["new_helpers"].items():
  b=endpoint(row);need(row==cur["new_helpers"][name]and current.count(b)==1,"whole original helper independently present once in current19")
  helpers.append((current.index(b),name,b))
 for current_offset,name,b in sorted(helpers):edit("helper_in_current19_order",name,b"",b,len(body))
 target=dict(bytes=15647368,sha256="bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff")
 need(pin(body)==target,"complete independently fixed complex196 original")
 need(len(re.findall(rb"(?m)^fn ",body))==4459,"complete source definition population")
 replay=body
 for step,(a,b)in zip(reversed(steps),reversed(operations)):
  need(pin(replay)==step["after"]and replay[step["offset"]:step["offset"]+len(b)]==b,"complete positioned reverse before")
  replay=replay[:step["offset"]]+a+replay[step["offset"]+len(b):]
  need(pin(replay)==step["before"],"complete positioned reverse after")
 need(replay==baseline,"entire original baseline restored")
 report.update(status="PASS_EXACT_ORIGINAL_BYTES",output=put("COMPLETE_COMPLEX196_ORIGINAL.hepta",body),complete_source_inverse=pin(replay),steps=steps,original_spec=pin(spec_raw),original_spec_parent=spec["parent_runtime"],reconstruction_baseline=pin(baseline),spec_parent_and_reconstruction_baseline_are_distinct=True,helper_order_source=pin(current),helper_order=[dict(name=n,observed_current19_offset=p,complete_body=pin(b))for p,n,b in sorted(helpers)],layout_candidate_accepted_only_by_fixed_whole_identity=True,historical_creation_event_observed=False)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),steps=steps)
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],error=report.get("error"),elapsed_seconds=report["elapsed_seconds"],output=report.get("output")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_EXACT_ORIGINAL_BYTES"else 1)
