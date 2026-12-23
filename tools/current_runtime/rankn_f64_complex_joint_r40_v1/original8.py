import hashlib,json,os,stat,struct,sys,traceback
from pathlib import Path
if not __debug__ or not sys.flags.isolated or not sys.flags.no_site:raise RuntimeError("isolated unoptimized required")
cfg=json.load(sys.stdin);R=Path(cfg["output"]);os.umask(0o077);R.mkdir(mode=0o700,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ph(p):return{k:str(getattr(p.lstat(),k))for k in F}
def read(p,e=None):
 p=Path(p);st=p.lstat();need(st.st_nlink==1 and stat.S_ISREG(st.st_mode)and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary")
 a=ph(p);b=p.read_bytes();need(a==ph(p)and len(b)==st.st_size,"stable full")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"fixed input")
 return b,{"path":str(p),**pin(b),"physical":a}
def checked(p,e):
 b,r=read(p,e);need(str(p)not in watch or watch[str(p)]==(b,r),"same input identity");watch[str(p)]=(b,r);return b
def put(p,b):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 rb,r=read(p);need(rb==b,"full readback");return r
put("source.py",cfg["script"].encode());put("request.json",js(cfg))
p=cfg["profile"];index=checked(p["client_index"]["path"],p["client_index"]);need(json.loads(index)==p["modules"],"13 source pins")
for name,expected in p["modules"].items():put("client/heptatorch/"+name,checked(Path(p["client"])/name,expected))
for item in p["products"].values():checked(item["path"],item)
sys.path.insert(0,str(R/"client"));import heptatorch as H
from heptatorch._native import NativeSession,NativeError
plan=[{"id":"nograd-two-views-"+dtype+"-r"+str(rank)+"-"+order,"dtype":dtype,"rank":rank,"release_order":order}for dtype in("float32","float64")for rank in(5,64)for order in("base_first","base_last")]
put("PLAN.json",js(plan));rows=[]
def err(e):return{"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)}
for case in plan:
 D=Path("cases")/case["id"];events=[];row={**case,"events":events,"semantic_lifetime":"RUNNING"};objects={};released=set();handles={}
 sess=H.TensorSession(p["products"]["image"]["path"],expected_sha256=p["products"]["image"]["sha256"],trace_directory=R/D/"native",timeout=10,deterministic_algorithms=True,fill_uninitialized_memory=True)
 def record(name,fn,encode=lambda x:x):
  try:v=fn();events.append({"action":name,"status":"RETURNED","value":encode(v)});return v
  except BaseException as e:events.append({"action":name,"status":"RAISED","error":err(e)});raise
 def audit(label):need(record(label,sess.audit)is True,"complete ownership audit")
 def snapshot(name):
  t=objects[name];m=t.metadata();raw=t.to_bytes()
  need(raw==expected and tuple(t.shape)==shape and tuple(t.stride())==strides,"exact shared geometry/data")
  need(t.requires_grad is True and t.is_leaf is True and t.retains_grad is False and t._version==0,"exact no-grad leaf state")
  need(m.storage_id==storage,"same retained base storage")
  return{"dtype":str(t.dtype),"shape":list(t.shape),"strides":list(t.stride()),"raw_hex":raw.hex(),"storage_id":m.storage_id,"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"version":t._version}
 try:
  shape=(1,)*case["rank"];strides=(1,)*case["rank"];dtype=getattr(H,case["dtype"]);expected=struct.pack("<f"if case["dtype"]=="float32"else"<d",1.5)
  objects["base"]=sess.from_bytes(expected,shape,dtype=dtype,requires_grad=True)
  handles["base"]=objects["base"]._handle;storage=objects["base"].metadata().storage_id
  with H.no_grad():
   objects["view1"]=objects["base"].as_strided(shape,strides,0);objects["view2"]=objects["base"].as_strided(shape,strides,0)
  handles.update({k:v._handle for k,v in objects.items()})
  for key in objects:record("initial."+key,lambda key=key:snapshot(key))
  audit("initial.audit")
  order=["base","view1","view2"]if case["release_order"]=="base_first"else["view1","view2","base"]
  for key in order:
   record("release."+key,objects[key].release);released.add(key);audit("after."+key+".audit")
   for remaining in objects:
    if remaining not in released:record("after."+key+"."+remaining,lambda key=remaining:snapshot(key))
  for key,h in handles.items():
   try:sess.native.command(96,h,4)
   except NativeError as e:need(e.status==1,"exact revoked public reference");events.append({"action":"revoked."+key,"status":e.status})
   else:raise AssertionError("released public owner still usable")
  row["semantic_lifetime"]="PASS"
 except BaseException as e:
  row["semantic_lifetime"]="FAIL";row["error"]=err(e);row["traceback"]=traceback.format_exc()
  for key,obj in reversed(list(objects.items())):
   if key not in released:
    try:obj.release();released.add(key);events.append({"action":"cleanup."+key,"status":"RETURNED"})
    except BaseException as cleanup:events.append({"action":"cleanup."+key,"status":"RAISED","error":err(cleanup)})
 finally:sess.close()
 rq=read(R/D/"native/requests.frames.bin")[0];rs=read(R/D/"native/responses.frames.bin")[0];transport=json.loads(read(R/D/"native/transport.json")[0]);need(transport["clean_eof"]and transport["exit_code"]==0,"native EOF/exit")
 replay=NativeSession(p["products"]["image"]["path"],expected_sha256=p["products"]["image"]["sha256"],trace_directory=R/D/"replay",timeout=10);at=0
 try:
  while at<len(rq):
   need(rq[at:at+8]==b"HTOWNR01","full frame magic");size=struct.unpack_from("<Q",rq,at+8)[0];frame=rq[at+16:at+16+size];need(len(frame)==size,"full frame payload")
   try:replay.exchange(frame)
   except NativeError:pass
   at+=16+size
 finally:replay.close()
 rqr=read(R/D/"replay/requests.frames.bin")[0];rsr=read(R/D/"replay/responses.frames.bin")[0];rt=json.loads(read(R/D/"replay/transport.json")[0])
 need(rq==rqr and rs==rsr and rt["clean_eof"]and rt["exit_code"]==0,"all raw wire equal")
 row["wire_replay"]=True;row["clean_native_and_replay_termination"]=True;put(D/"result.json",js(row));rows.append(row)
for name,(b,r)in watch.items():need(read(name)==(b,r),"all original input bytes and nine fields")
outputs={str(f):read(f)[1]for f in sorted(R.rglob("*"))if f.is_file()}
for f,r in outputs.items():need(read(f)[1]==r,"all output bytes and nine fields")
passed=sum(x["semantic_lifetime"]=="PASS"for x in rows)
report={"schema":"heptatorch.nograd-two-view-release-order8.r40.v1","status":"PASS"if passed==8 else"FAILURES_PRESERVED","cases":8,"passed":passed,"all_wire_replay_equal":True,"native_sessions":16,"Torch_executed":False,"scope":"native ownership contracts; fixed original32 carries Torch parity","rows":rows,"inputs":{k:r for k,(_,r)in watch.items()},"outputs":outputs}
rp=put("report.json",js(report));print(json.dumps({"report":rp,"passed":passed,"cases":8,"status":report["status"],"failed":[{"id":r["id"],"error":r.get("error")}for r in rows if r["semantic_lifetime"]!="PASS"]},sort_keys=True))
if passed!=8:raise SystemExit(2)
