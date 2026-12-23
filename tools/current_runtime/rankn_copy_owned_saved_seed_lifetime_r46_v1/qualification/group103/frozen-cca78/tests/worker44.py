import hashlib,importlib.util,json,os,pathlib,stat,struct,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");wat={}
def read(p,e=None):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents));s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;a={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert a=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 v=dict(**pin(b),physical=a);assert str(p)not in wat or wat[str(p)]==v;wat[str(p)]=v;return b
def module(p,e,name):
 b=read(p,e);m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
put(O/"worker.py",q["worker"].encode());put(O/"REQUEST.json",enc(q));plans=json.loads(read(q["plan"]["path"],q["plan"]));assert len(plans)==44 and sum(p["scope"]=="direct"for p in plans)==24
if q["backend"]=="torch":
 import torch as h
 lock=json.loads(read(q["oracle_lock"]["path"],q["oracle_lock"]))["oracle"];assert h.__version__==lock["version"]and h.version.git_version==lock["git_commit"]and h.backends.cpu.get_cpu_capability()=="AVX2";h.set_num_threads(1)
else:
 sys.path.insert(0,q["client"]);import heptatorch as h
 client=Path(q["client"]);assert sorted(p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file())==sorted(q["client_pins"])
 for rel,e in q["client_pins"].items():read(client/rel,e)
 read(q["image"]["path"],q["image"]);OWNER=module(q["owner"]["path"],q["owner"],"selection_gradfn_owner");REPLAY=module(q["replay"]["path"],q["replay"],"selection_gradfn_replay")
def meta(t):
 if t is None:return None
 if q["backend"]=="torch":return dict(shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),raw=t.detach().contiguous().numpy().tobytes().hex(),version=t._version,requires_grad=t.requires_grad,is_leaf=t.is_leaf)
 p=t.metadata();return dict(shape=list(p.shape),stride=list(p.strides),offset=t.storage_offset(),raw=t.to_bytes().hex(),version=p.version,requires_grad=p.requires_grad,is_leaf=p.is_leaf)
def desc(node):return None if node is None else dict(type=type(node).__name__,name=node.name())
rows=[]
for plan in plans:
 D=O/plan["id"];D.mkdir();s=None;c=None;kept=[];row=dict(id=plan["id"],scope=plan["scope"],status="RUNNING",semantic={},query_checks=[]);sem=row["semantic"]
 def keep(x):kept.append(x);return x
 def query(t,label):
  before=c.capture(label+"-before")if c else None
  try:g=t.grad_fn;again=t.grad_fn
  except BaseException:
   if c:
    after=c.capture(label+"-rejected");assert before["raw"]==after["raw"]and before["record"]["pointer"]==after["record"]["pointer"];row["query_checks"].append(dict(label=label,complete_raw_and_pointer_rollback=True))
   raise
  if c:
   after=c.capture(label+"-after");assert before["raw"]==after["raw"];row["query_checks"].append(dict(label=label,complete_owner_readonly=True,all8_tables_and84_words=True))
  return g,again
 try:
  if q["backend"]=="native":
   s=h.TensorSession(q["image"]["path"],expected_sha256=q["image"]["sha256"],trace_directory=D/"native");c=OWNER.Collector(s.native,D/"native/owners")
   x=keep(s.tensor(plan["values"],dtype=h.float64,requires_grad=True));c.bind_root(x._handle);state=c.capture("independent-root-constructor");values=state["memory"].node(x._handle)
   assert values[51]==values[5]==0 and values[4]==values[30]==values[38]==1 and values[72]==4
   sem["constructor"]=dict(base_is_none=values[51]==0,metadata=meta(x))
  else:
   x=keep(h.tensor(plan["values"],dtype=h.float64,requires_grad=True));assert x._base is None and x.is_leaf
   sem["constructor"]=dict(base_is_none=x._base is None,metadata=meta(x))
  source=x if plan["source"]=="leaf"else keep(x*2.)
  if plan["transpose"]:source=keep(source.transpose(0,1))
  sem["source_before"]=meta(source)
  if plan["scope"]=="direct":
   if plan["operation"]=="select":target=keep(source.select(plan["axis"],plan["start"]))
   else:target=keep(source.narrow(plan["axis"],plan["start"],plan["length"]))
  else:
   if "argument"in plan:parts=getattr(source,plan["operation"])(plan["argument"],dim=plan["axis"])
   else:parts=source.split(2,dim=1)if plan["operation"]=="split"else source.split([1,3],dim=1)
   kept.extend(parts);target=parts[0]
  sem["target_before"]=meta(target);row["phase"]="first_query";held,again=query(target,"initial-query")
  sem["first_node"]=desc(held);sem["repeated_identity"]=again is held;assert held is not None
  if plan["scope"]=="group":sem["sibling_identity"]=all(t.grad_fn is held for t in parts)
  row["phase"]="backward";loss=keep(target.sum());loss.backward();grad=keep(x.grad);sem["root_gradient"]=meta(grad);sem["target_after"]=meta(target)
  row["phase"]="post_backward_query";after,again=query(target,"post-backward-query");sem["post_node"]=desc(after);sem["held_node_after"]=desc(held);sem["post_same_identity"]=after is held;sem["post_repeated_identity"]=after is again
  row["status"]="PASS_EXECUTION"
 except BaseException as e:row.update(status="FAIL_EXECUTION",error=dict(type=type(e).__name__,message=str(e),native_status=getattr(e,"status",None),traceback=traceback.format_exc()))
 finally:
  errors=[]
  if s:
   try:row["audit_before_release"]=s.audit()
   except BaseException as e:errors.append(dict(audit_before=repr(e)))
   done=set()
   for t in reversed(kept):
    if t is not None and id(t)not in done:
     done.add(id(t))
     try:
      if not t._released:t.release()
     except BaseException as e:errors.append(dict(release=repr(e)))
   try:row["audit_after_release"]=s.audit()
   except BaseException as e:errors.append(dict(audit_after=repr(e)))
   if c:
    try:row["ownership"]=c.finish_after_release()
    except BaseException as e:errors.append(dict(owner=repr(e),traceback=traceback.format_exc()))
   try:s.close()
   except BaseException as e:errors.append(dict(close=repr(e)))
  row["cleanup_errors"]=errors
  if errors:row["status"]="FAIL_EXECUTION"
 if s and(D/"native/transport.json").is_file():
  try:
   transport=json.loads((D/"native/transport.json").read_bytes());assert transport["exit_code"]==0 and transport["clean_eof"]
   frames=REPLAY.replay(Path(q["image"]["path"]),q["image"]["sha256"],D/"replay",D/"native",OWNER.replay_type(h.NativeSession),h.NativeError);rr=json.loads((D/"replay/full-owner-replay.json").read_bytes());assert rr["status"]=="PASS"
   row["wire_owner_replay"]=dict(equal=True,frames=frames,full_reads=rr["reads"])
  except BaseException as e:row["status"]="FAIL_EXECUTION";row["wire_owner_replay"]=dict(equal=False,error=repr(e),traceback=traceback.format_exc())
 rows.append(row);put(D/"REPORT.json",enc(row));print(json.dumps(dict(id=row["id"],status=row["status"],phase=row.get("phase"),life=row.get("ownership",{}).get("only_descriptor_pages_remain"),replay=row.get("wire_owner_replay",{}).get("equal"))),flush=True)
for p,e in list(wat.items()):read(p,e)
report=dict(status="CAPTURE_COMPLETE",backend=q["backend"],cases=rows,count=len(rows),executed=sum(r["status"]=="PASS_EXECUTION"for r in rows),all_input_bytes_and_nine_fields_unchanged=True,inputs=wat)
if q["backend"]=="torch":report["torch"]=dict(version=h.__version__,git=h.version.git_version,capability=h.backends.cpu.get_cpu_capability())
else:report["image"]=q["image"]
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(report=rp,count=len(rows),executed=report["executed"],backend=q["backend"])),flush=True)
