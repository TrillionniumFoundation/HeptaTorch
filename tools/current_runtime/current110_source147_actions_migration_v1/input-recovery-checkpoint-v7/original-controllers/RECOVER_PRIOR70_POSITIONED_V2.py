#!/usr/bin/env python3
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v4");OUT=ROOT/"old70-positioned-recovery-v2";OUT.mkdir(exist_ok=False)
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
start=time.monotonic();steps=[];report=dict(schema="heptatorch.source147.old70-from-prior19-exact-positioned-reconstruction.v2",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 d=parse(read(ROOT/"prior-owner-recovered-v1/COMPLETE_DECODED.json",dict(bytes=34053785,sha256="b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d")))
 current=endpoint(d["complete_current_semantic_runtime"],"whole_utf8")
 old=parse(read(ROOT/"current-owner130-recovered-v1/bodies/aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855",dict(bytes=2868798,sha256="aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855")))
 prior=parse(endpoint(d["current_spec"],"whole_utf8"));baseline=endpoint(d["baseline"],"whole_utf8")
 need(old["parent_runtime"]==prior["parent_runtime"]==pin(baseline)and len(old["functions"])==70 and len(old["new_helpers"])==5 and len(prior["functions"])==19 and len(prior["new_helpers"])==4,"complete original70/5 and prior19/4 populations")
 need(set(prior["functions"])<=set(old["functions"])and set(prior["new_helpers"])<=set(old["new_helpers"]),"complete prior19/4 subset")
 for label,spec in (("old70",old),("prior19",prior)):
  for name,row in spec["functions"].items():
   a=endpoint(row["before"]);b=endpoint(row["after"]);value=a
   for edit in row["exact_edits"]:value=once(value,edit["before"].encode(),edit["after"].encode())
   need(value==b,"every complete function edit "+label+" "+name)
   for edit in reversed(row["exact_edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
   need(value==a,"every complete function inverse "+label+" "+name)
  for row in spec["new_helpers"].values():endpoint(row)
 body=current;operations=[]
 def edit(kind,name,a,b,at=None):
  global body
  if at is None:
   need(body.count(a)==1,"unique actual complete body position");at=body.index(a)
  else:need(a==b""and at==len(body),"one declared append candidate")
  after=body[:at]+b+body[at+len(a):]
  need(after[:at]+a+after[at+len(b):]==body,"complete immediate inverse")
  steps.append(dict(kind=kind,name=name,offset=at,before=pin(body),after=pin(after),removed=pin(a),inserted=pin(b)));operations.append((a,b));body=after
 for name,row in old["functions"].items():
  before=endpoint(row["before"])
  if name in prior["functions"]:
   need(prior["functions"][name]["before"]==row["before"]and row["exact_edits"][:len(prior["functions"][name]["exact_edits"])]==prior["functions"][name]["exact_edits"],"complete original19 edit-prefix retention")
   before=endpoint(prior["functions"][name]["after"])
  edit("function",name,before,endpoint(row["after"]))
 for name,row in prior["new_helpers"].items():edit("retained_helper",name,endpoint(row),endpoint(old["new_helpers"][name]))
 added=set(old["new_helpers"])-set(prior["new_helpers"]);need(added=={"normalization_cast_complex32_leaf_r47_v1"},"one complete declared added helper")
 for name in sorted(added):edit("declared_append_candidate",name,b"",endpoint(old["new_helpers"][name]),len(body))
 target=dict(bytes=15708918,sha256="d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c")
 need(pin(body)==target,"complete independently fixed original70 source")
 need(len(re.findall(rb"(?m)^fn ",body))==4461,"complete source function population")
 replay=body
 for step,(a,b)in zip(reversed(steps),reversed(operations)):
  need(pin(replay)==step["after"]and replay[step["offset"]:step["offset"]+len(b)]==b,"whole positioned reverse before")
  replay=replay[:step["offset"]]+a+replay[step["offset"]+len(b):]
  need(pin(replay)==step["before"],"whole positioned reverse after")
 need(replay==current,"complete original current source restored")
 report.update(status="PASS",output=put("COMPLETE_PRIOR70_SEMANTIC.hepta",body),complete_actual_source_inverse=pin(replay),steps=steps,complete_function_rows=89,complete_helper_rows=9,historical_append_event_observed=False,layout_candidate_accepted_only_by_whole_original_fixed_identity=True,original_function_count=4461)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),steps=steps)
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],elapsed_seconds=report["elapsed_seconds"],error=report.get("error"),output=report.get("output")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
