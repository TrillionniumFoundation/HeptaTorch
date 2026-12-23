import argparse,hashlib,importlib,json,stat,struct,sys,traceback,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
HELPER=R/"tools/current_runtime/public_lowrank_leafview_rebase_grad_r45_v1/reference16/original_helper.py"
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(x,m):
 if not x:raise AssertionError(m)
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
p=argparse.ArgumentParser(allow_abbrev=False)
for k in("client","binary","output"):p.add_argument("--"+k,type=Path,required=True)
p.add_argument("--expected-image-sha256",required=True);a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated invocation")
a.output.mkdir(parents=True,exist_ok=False);w={}
def read(p):
 s=p.lstat();b=p.read_bytes();q={k:str(getattr(s,k))for k in F};need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and q=={k:str(getattr(p.lstat(),k))for k in F},"stable input")
 v={**pin(b),"physical":q};need(str(p)not in w or w[str(p)]==v,"unchanged input");w[str(p)]=v;return b
image=read(a.binary);need(pin(image)["sha256"]==a.expected_image_sha256,"actual image")
read(Path(__file__));hr=read(HELPER);need(pin(hr)["sha256"]=="acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b","original helper")
base=types.ModuleType("original_replay_helper");base.__file__=str(HELPER);exec(compile(hr,str(HELPER),"exec"),base.__dict__)
cp={p.name:pin(read(p))for p in sorted((a.client/"heptatorch").glob("*.py"))};need(len(cp)==14,"complete public client")
sys.path.insert(0,str(a.client));api=importlib.import_module("heptatorch");save(a.output/"inputs-before.json",w)
results=[]
for name in("gradient-reference-role","graph-parent-and-saved-roles"):
 d=a.output/"cases"/name;d.mkdir(parents=True);session=None;owned=[];errors=[];events=[];row={"id":name,"status":"FAIL"}
 try:
  session=api.TensorSession(a.binary,expected_sha256=a.expected_image_sha256,trace_directory=d/"native",timeout=15);ow=session._wrap
  def wrap(response,*,rankn=False):
   prev=session._tensors.get(response.value);v=ow(response,rankn=rankn)
   if prev is None:owned.append(v)
   return v
  session._wrap=wrap
  flat=session.from_bytes(struct.pack("<6d",1,2,3,4,5,6),(6,),dtype=api.float64,requires_grad=False)
  aliases=[]
  for i in range(3):
   v=flat.as_strided((2,3),(3,1),0);v.requires_grad_(True);aliases.append(v)
  leaf=session.from_bytes(struct.pack("<6d",2,3,4,5,6,7),(6,),dtype=api.float64,requires_grad=True)
  def observe(label):
   meta=flat.metadata();need(session.audit(),"complete actual native audit")
   events.append({"label":label,"flat":flat._handle,"leaf":leaf._handle,"aliases":[x._handle for x in aliases],"flat_requires_grad":meta.requires_grad,"flat_version":meta.version,"flat_storage_id":meta.storage_id,"flat_storage_hex":flat.to_bytes().hex(),"native_audit":True})
  observe("before")
  if name=="gradient-reference-role":
   leaf.grad=flat;g=leaf.grad;need(g is not None and g.to_bytes()==flat.to_bytes()and g.metadata().storage_id==flat.metadata().storage_id,"real shared gradient binding")
   observe("gradient-role-held");leaf.grad=None;need(leaf.grad is None,"actual gradient binding dropped");observe("gradient-role-dropped")
  else:
   product=leaf*flat;need(product.to_bytes()==struct.pack("<6d",2,6,12,20,30,42),"actual native product values");observe("graph-held")
   product.release();observe("graph-released")
  row["status"]="PASS"
 except BaseException as e:row["error"]={"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None),"traceback":traceback.format_exc()}
 finally:
  def clean(label,f):
   try:f()
   except BaseException as e:errors.append({"step":label,"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)})
  if session is not None:
   clean("audit-before-release",lambda:need(session.audit(),"audit before cleanup"))
   for tensor in reversed(owned):
    if not tensor._released:clean("release-"+str(tensor._handle),tensor.release)
   clean("audit-after-release",lambda:need(session.audit(),"audit after cleanup"))
   for h in sorted({x._handle for x in owned}):
    def revoke(h=h):
     try:session.native.command(96,h,4)
     except api.NativeError as e:need(e.status==1,"exact revoked status")
     else:raise AssertionError("handle remains public")
    clean("revoke-"+str(h),revoke)
   clean("close",session.close)
  row["lifetime"]={"status":"PASS"if not errors else"FAIL","errors":errors,"wrappers":len(owned)};row["events"]=events
  if errors:row["status"]="FAIL"
 try:
  row["replayed_frames"]=base.replay(a.binary,a.expected_image_sha256,d/"replay",d/"native",api.NativeSession,api.NativeError);row["wire_replay"]=True
  for side in("native","replay"):
   t=json.loads((d/side/"transport.json").read_bytes());need(t["exit_code"]==0 and t["clean_eof"],"complete owned transport")
 except BaseException as e:row["wire_replay"]=False;row["status"]="FAIL";row["replay_error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
 save(d/"result.json",row);results.append(row)
for path in list(w):read(Path(path))
save(a.output/"inputs-after.json",w)
report={"schema":"heptatorch.lowrank-f64-physical-role.public-native.r45.v2","status":"PASS"if all(x["status"]=="PASS"for x in results)else"FAILURES_PRESERVED","cases":2,"passed":sum(x["status"]=="PASS"for x in results),"failed":sum(x["status"]!="PASS"for x in results),"lifetime_passed":sum(x["lifetime"]["status"]=="PASS"for x in results),"wire_replay_passed":sum(x.get("wire_replay")is True for x in results),"scope":"Independent actual public construction/gradient assignment/graph holds with complete native audit and cleanup; establishes legal ownership roles, does not change original mutation-control expectations or classify unmatched counters as globally valid.","image":pin(image),"client":cp,"all_inputs_unchanged":True,"results":results}
save(a.output/"report.json",report);print(json.dumps({"status":report["status"],"passed":report["passed"],"failed":report["failed"],"lifetime_passed":report["lifetime_passed"],"wire_replay_passed":report["wire_replay_passed"],"report":pin((a.output/"report.json").read_bytes()),"errors":[x.get("error")for x in results]},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS"else 2)
