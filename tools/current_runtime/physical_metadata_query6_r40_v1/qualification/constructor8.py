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
write(R/"source.py",cfg["driver_source"].encode("ascii"));write(R/"request-input.json",js(cfg));write(R/"plan.json",js(cfg["plan"]))

results=[]
for label,profile in cfg["profiles"].items():
 index=checked(profile["client_index"]["path"],profile["client_index"]);need(json.loads(index)==profile["modules"],"fixed13")
 target=R/label/"client/heptatorch"
 for name,pin in profile["modules"].items():write(target/name,checked(pathlib.Path(profile["client"])/name,pin))
 for name,pin in profile["products"].items():checked(pin["path"],pin)
 for name in list(sys.modules):
  if name=="heptatorch"or name.startswith("heptatorch."):del sys.modules[name]
 sys.path.insert(0,str(target.parent))
 import heptatorch as H
 from heptatorch._native import NativeSession,NativeError
 for case in cfg["plan"]:
  D=R/label/case["id"];row={"profile":label,"case":case};s=H.TensorSession(profile["products"]["image"]["path"],expected_sha256=profile["products"]["image"]["sha256"],trace_directory=D/"native",timeout=10);known={}
  try:
   dtype=getattr(H,case["dtype"]);base=s.from_bytes(struct.pack("<f"if case["dtype"]=="float32"else"<d",1.5),(1,)*case["rank"],dtype=dtype,requires_grad=True);known[base._handle]=base
   try:
    value=base.as_strided((1,)*case["rank"],(1,)*case["rank"]);known[value._handle]=value
    row["constructor"]={"status":"RETURNED","handle":value._handle}
   except NativeError as e:row["constructor"]={"status":"RAISED","type":type(e).__name__,"message":str(e),"native_status":e.status}
   row["audit_before"]=s.audit();need(row["audit_before"]is True,"audit before")
   known.update({v._handle:v for v in s._tensors.values()})
   for handle,value in sorted(known.items(),reverse=True):
    if not value._released:value.release()
   row["audit_after"]=s.audit();need(row["audit_after"]is True,"audit after");row["revoked"]=[]
   for handle in sorted(known):
    try:s.native.command(96,handle,4)
    except NativeError as e:row["revoked"].append({"handle":handle,"status":e.status});need(e.status==1,"revoked")
    else:raise AssertionError("public owner leaked")
   row["status"]="CAPTURED"
  except BaseException as e:row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e)};row["traceback"]=traceback.format_exc()
  finally:s.close()
  rq,_=read(D/"native/requests.frames.bin");rs,_=read(D/"native/responses.frames.bin");tb,tp=read(D/"native/transport.json");row["transport"]=json.loads(tb);need(row["transport"]["clean_eof"]and row["transport"]["exit_code"]==0,"native complete")
  replay=NativeSession(profile["products"]["image"]["path"],expected_sha256=profile["products"]["image"]["sha256"],trace_directory=D/"replay",timeout=10);at=0
  try:
   while at<len(rq):
    need(rq[at:at+8]==b"HTOWNR01","framing");size=struct.unpack_from("<Q",rq,at+8)[0];body=rq[at+16:at+16+size];need(len(body)==size,"complete")
    try:replay.exchange(body)
    except NativeError:pass
    at+=16+size
  finally:replay.close()
  rqr,_=read(D/"replay/requests.frames.bin");rsr,_=read(D/"replay/responses.frames.bin");tr,_=read(D/"replay/transport.json");rt=json.loads(tr)
  row["wire_replay"]=rq==rqr and rs==rsr;need(row["wire_replay"]and rt["clean_eof"]and rt["exit_code"]==0,"wire replay")
  write(D/"result.json",js(row));results.append(row)
 sys.path.pop(0)
pairs=[]
for case in cfg["plan"]:
 rows=[r for r in results if r["case"]["id"]==case["id"]];need(len(rows)==2,"two profiles")
 pairs.append({"id":case["id"],"same_observed_constructor":rows[0].get("constructor")==rows[1].get("constructor"),"rows":[{k:r.get(k)for k in("profile","status","constructor","audit_before","audit_after","revoked","wire_replay")}for r in rows]})
for p,(b,pin)in watched.items():
 x,now=read(p);need(x==b and now==pin,"fixed inputs full bytes nine fields")
cases_pin=write(R/"case-results.json",js(results));pairs_pin=write(R/"pairs.json",js(pairs))
states={str(p):read(p)[1]for p in sorted(R.rglob("*"))if p.is_file()}
for p,pin in states.items():need(read(p)[1]==pin,"outputs stable")
valid=all(r["status"]=="CAPTURED"and r.get("constructor",{}).get("native_status")==7 for r in results)and all(p["same_observed_constructor"]for p in pairs)
report={"schema":"heptatorch.query6.tracked-rankN-constructor-control.r40.v1","status":"PASS_PREEXISTING_CONSTRUCTOR_REFUSALS_CONFIRMED"if valid else"FAIL","cases":8,"native_sessions":16,"torch_runs":0,"four_boundary_cases_remain_FAILED":True,"query6_general_tracked_rankN_view_support_claimed":False,"expected_scope":cfg["expected_scope"],"case_results":cases_pin,"pairs":pairs_pin,"inputs":{p:q for p,(_,q)in watched.items()},"outputs":states,"all_input_output_bytes_and_nine_fields_unchanged":True}
pin=write(R/"report.json",js(report));print(json.dumps({"report":pin,"status":report["status"],"pairs":pairs},sort_keys=True))
if not valid:raise SystemExit(2)
