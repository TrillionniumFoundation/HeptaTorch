import os,sys,json,hashlib,stat,pathlib,struct,traceback,re
if not __debug__:raise RuntimeError("optimized execution rejected")
os.umask(0o077);sys.dont_write_bytecode=True
cfg=json.load(sys.stdin);R=pathlib.Path(cfg["output"]);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def state(s):return{k:str(getattr(s,k))for k in P}
def read(p):
 p=pathlib.Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"nonlinked path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link file");parts=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   parts.append(b)
  raw=b"".join(parts);z=os.fstat(fd);need(state(a)==state(z)and len(raw)==z.st_size,"stable full read")
  return raw,{"path":str(p),"bytes":len(raw),"sha256":sha(raw),"physical":state(z)}
 finally:os.close(fd)
def write(p,b):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);raw,pin=read(p);need(raw==b,"full writeback");return pin
watched={}
def checked(p,pin):
 b,q=read(p);need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"fixed input "+str(p));watched[str(p)]=(b,q);return b

import importlib.util,weakref
write(R/"source.py",cfg["driver_source"].encode("ascii"));write(R/"request-input.json",js(cfg))
profile=cfg["profile"];index=checked(profile["client_index"]["path"],profile["client_index"]);need(json.loads(index)==profile["modules"],"fixed13")
target=R/"client/heptatorch"
for name,pin in profile["modules"].items():write(target/name,checked(pathlib.Path(profile["client"])/name,pin))
for name,pin in profile["products"].items():checked(pin["path"],pin)
F=pathlib.Path(cfg["fixture"]);ir=checked(F/"FIXTURE_INPUTS.json",cfg["fixture_index"]);ix=json.loads(ir)
for pin in ix["files"]:checked(F/pin["path"],pin)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
common=module(F/"source/common.py","rankn32_common");plan,contract,_=common.fixture(F,cfg["fixture_index"]["sha256"])
observer=module(F/"source/observer.py","rankn32_observer")
reference=[json.loads(x)for x in checked(cfg["reference"]["path"],cfg["reference"]).splitlines()]
need(len(plan)==len(reference)==32 and all(a["id"]==b["case_id"]for a,b in zip(plan,reference)),"fixed complete population")
sys.path.insert(0,str(target.parent));import heptatorch as H
from heptatorch._native import NativeSession,NativeError
def err(e):return{"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)}
def compare(a,b,path="$"):
 if type(a)is not type(b):return[{"path":path,"expected":a,"actual":b}]
 if isinstance(a,dict):
  out=[]
  for key in sorted(a.keys()|b.keys()):
   if key not in a or key not in b:out.append({"path":path+"."+key,"expected":a.get(key),"actual":b.get(key),"missing":True})
   else:out.extend(compare(a[key],b[key],path+"."+key))
  return out
 if isinstance(a,list):
  if len(a)!=len(b):return[{"path":path,"expected":a,"actual":b}]
  return[d for i,(x,y)in enumerate(zip(a,b))for d in compare(x,y,path+"["+str(i)+"]")]
 return[]if a==b else[{"path":path,"expected":a,"actual":b}]
observations=[];qualifications=[];differences=[]
for case,expected in zip(plan,reference):
 D=R/"cases"/case["id"];s=H.TensorSession(profile["products"]["image"]["path"],expected_sha256=profile["products"]["image"]["sha256"],trace_directory=D/"native",timeout=10,deterministic_algorithms=True,fill_uninitialized_memory=True)
 need(s.get_deterministic_settings()=={"deterministic_algorithms":True,"fill_uninitialized_memory":True},"actual native mode equals fixed Torch configuration")
 ledger=[];original_wrap=s._wrap
 def tracked_wrap(row,*,rankn=False):
  previous=s._tensors.get(row.value);result=original_wrap(row,rankn=rankn)
  if previous is None:ledger.append({"handle":result._handle,"rankn":bool(result._rankn),"weak":weakref.ref(result)})
  return result
 s._wrap=tracked_wrap;life={"status":"PASS","audit_before":False,"audit_after":False,"revoked":[],"releases":[]}
 try:
  actual=observer.observe(H,s,case);observations.append(actual)
  try:
   life["audit_before"]=s.audit();need(life["audit_before"]is True,"audit before")
   for entry in reversed(ledger):
    value=entry["weak"]()
    if value is not None and value._released:life["releases"].append({"handle":entry["handle"],"already_released":True});continue
    if value is None:s._release_owned_public_reference(entry["handle"],rankn=entry["rankn"])
    else:value.release()
    life["releases"].append({"handle":entry["handle"],"already_released":False})
   life["audit_after"]=s.audit();need(life["audit_after"]is True,"audit after")
   for handle in sorted({x["handle"]for x in ledger}):
    try:s.native.command(96,handle,4)
    except NativeError as error:life["revoked"].append({"handle":handle,"status":error.status});need(error.status==1,"owned public handle revoked")
    else:raise AssertionError("public owner leaked")
  except BaseException as error:life["status"]="FAIL";life["error"]=err(error);life["traceback"]=traceback.format_exc()
 finally:
  s._wrap=original_wrap;s.close()
 write(D/"observation.json",js(actual));write(D/"lifetime.json",js(life))
 rq,_=read(D/"native/requests.frames.bin");rs,_=read(D/"native/responses.frames.bin");tr,_=read(D/"native/transport.json");native_transport=json.loads(tr)
 need(native_transport["clean_eof"]and native_transport["exit_code"]==0,"native complete")
 replay=NativeSession(profile["products"]["image"]["path"],expected_sha256=profile["products"]["image"]["sha256"],trace_directory=D/"replay",timeout=10);at=0
 try:
  while at<len(rq):
   need(rq[at:at+8]==b"HTOWNR01","saved framing");size=struct.unpack_from("<Q",rq,at+8)[0];wire=rq[at+16:at+16+size];need(len(wire)==size,"full saved frame")
   try:replay.exchange(wire)
   except NativeError:pass
   at+=16+size
 finally:replay.close()
 rqr,_=read(D/"replay/requests.frames.bin");rsr,_=read(D/"replay/responses.frames.bin");rt,_=read(D/"replay/transport.json");rt=json.loads(rt)
 equal=rq==rqr and rs==rsr;need(equal and rt["clean_eof"]and rt["exit_code"]==0,"all saved wire equal")
 delta=compare(expected,actual)
 qualifications.append({"case_id":case["id"],"semantic_equal":not delta,"difference_count":len(delta),"lifetime":life,"wire_replay":equal,"transport":native_transport})
 if delta:differences.append({"case_id":case["id"],"differences":delta})
results=write(R/"case-results.jsonl",b"".join(common.line(x)for x in observations));diffpin=write(R/"differences.json",js(differences));qpin=write(R/"case-qualification.json",js(qualifications))
for p,(b,pin)in watched.items():need(read(p)==(b,pin),"all input bytes and nine fields unchanged")
states={str(p):read(p)[1]for p in sorted(R.rglob("*"))if p.is_file()}
for p,pin in states.items():need(read(p)[1]==pin,"whole outputs stable")
passed=sum(x["semantic_equal"]and x["lifetime"]["status"]=="PASS"and x["wire_replay"]for x in qualifications)
report={"schema":"heptatorch.rankn-asstrided32.actual-native-qualification.r40.v1","status":"PASS"if passed==32 else"DIFFERENCES_PRESERVED","cases":32,"passed":passed,"failed":32-passed,"semantic_equal":sum(x["semantic_equal"]for x in qualifications),"lifetime_passed":sum(x["lifetime"]["status"]=="PASS"for x in qualifications),"native_sessions":64,"all_wire_equal":all(x["wire_replay"]for x in qualifications),"weak_wrapper_tracking_does_not_keep_semantic_tensor_alive":True,"single_owned_reference_released_per_created_wrapper":True,"reference_and_observer_changed":False,"production_oracle_qualified":False,"inputs":{p:q for p,(_,q)in watched.items()},"outputs":states,"case_results":results,"differences":diffpin,"case_qualification":qpin}
pin=write(R/"report.json",js(report));print(json.dumps({"report":pin,"status":report["status"],"passed":passed,"semantic_equal":report["semantic_equal"],"lifetime_passed":report["lifetime_passed"],"differences":diffpin},sort_keys=True))
if passed!=32:raise SystemExit(2)
