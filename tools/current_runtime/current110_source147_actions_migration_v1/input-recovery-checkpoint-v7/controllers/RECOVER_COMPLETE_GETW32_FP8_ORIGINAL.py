#!/usr/bin/env python3
import hashlib,json,os,re,resource,signal,stat,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v7");OUT=ROOT/"getw32-fp8-original-recovery-v1";OUT.mkdir(exist_ok=False)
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
start=time.monotonic()
report=dict(schema="heptatorch.source147.exact-getw32-fp8-whole-original-recovery.v1",status="FAILED",SOURCE_executed=False,semantic_models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,original_getw25_and7_source_transforms_executed=True,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 original=read(ROOT/"getter7-reference-recovery-v1/COMPLETE_GETTER7_REFERENCE_ORIGINAL.hepta",dict(bytes=15665535,sha256="2cb17f94b7d899327aa673594ae72d193f84fa3ff23fea55adb7e51e0db39056"))
 folder=ROOT/"getw32-originals"
 r25=read(folder/"GETW25_TRANSFORM.original.py",dict(bytes=6165,sha256="dd672fa22cf9c06178921c02cb8ee891a0f138de01a7bd374ca0af8c4ca7dd41"))
 r7=read(folder/"GETW7_TRANSFORM.original.py",dict(bytes=6163,sha256="eaa791a5360b28a61231686334460e972fef14beb12ae3e4b3aceb0ebc400e3c"))
 b25=read(folder/"GETW25_SPEC.json",dict(bytes=53831,sha256="847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"))
 b7=read(folder/"GETW7_SPEC.json",dict(bytes=21468,sha256="a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547"))
 t25=types.ModuleType("_source147_exact_original_getw25");t7=types.ModuleType("_source147_exact_original_getw7")
 exec(compile(r25,"GETW25_TRANSFORM.original.py","exec"),t25.__dict__);exec(compile(r7,"GETW7_TRANSFORM.original.py","exec"),t7.__dict__)
 s25=t25.validate_spec(b25);s7=t7.validate_spec(b7)
 need(len(s25["functions"])==25 and len(s7["functions"])==7 and not(set(s25["functions"])&set(s7["functions"])),"all original disjoint32 whole functions")
 middle,p25=t25.apply_bodies(original,s25);body,p7=t7.apply_runtime(middle,s7)
 target=dict(bytes=15645515,sha256="aae65cc9dd64336425e2f126032688c4ae12db8072d5afe5b2e1215f92a0cef3")
 need(pin(body)==target,"complete independently fixed original getw32/fp8 source")
 rmid,inv7=t7.apply_runtime(body,s7,reverse=True);restored,inv25=t25.apply_bodies(rmid,s25,reverse=True)
 need(rmid==middle and restored==original,"complete original25-then7 reversed source")
 amid,alt25=t25.apply_bodies(body,s25,reverse=True);alternate,alt7=t7.apply_runtime(amid,s7,reverse=True)
 need(alternate==original,"complete alternate inverse order")
 forward7,f7=t7.apply_runtime(original,s7);forward32,f25=t25.apply_bodies(forward7,s25)
 need(forward32==body,"complete alternate forward order")
 need(len(re.findall(rb"(?m)^fn ",body))==4460,"all original source definitions")
 report.update(status="PASS_EXACT_ORIGINAL_BYTES",output=put("COMPLETE_GETW32_FP8_ORIGINAL.hepta",body),original_reference=pin(original),whole_inverse=pin(restored),whole_alternate_inverse=pin(alternate),whole_alternate_forward=pin(forward32),original_transform25=pin(r25),original_transform7=pin(r7),original_spec25=pin(b25),original_spec7=pin(b7),complete_transform_proofs=dict(forward25=p25,forward7=p7,inverse7=inv7,inverse25=inv25,alternate_inverse25=alt25,alternate_inverse7=alt7,alternate_forward7=f7,alternate_forward25=f25),original_all32_body_checks_and_all3_dependency_bodies_executed=True,all_original_full_source_resource_and_model_gates_still_required=True)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e))
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],error=report.get("error"),elapsed_seconds=report["elapsed_seconds"],output=report.get("output")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_EXACT_ORIGINAL_BYTES"else 1)
