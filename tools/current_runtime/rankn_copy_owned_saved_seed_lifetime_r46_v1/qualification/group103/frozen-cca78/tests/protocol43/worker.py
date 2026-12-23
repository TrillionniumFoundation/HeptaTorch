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
put(O/"worker.py",q["worker"].encode());put(O/"REQUEST.json",enc(q));plans=json.loads(read(q["plan"]["path"],q["plan"]));assert len(plans)==43 and sum(p["kind"]=="reject"for p in plans)==39
if q["backend"]=="torch":
 import torch as h
 lock=json.loads(read(q["oracle_lock"]["path"],q["oracle_lock"]))["oracle"];assert h.__version__==lock["version"]and h.version.git_version==lock["git_commit"]and h.backends.cpu.get_cpu_capability()=="AVX2";h.set_num_threads(1)
else:
 sys.path.insert(0,q["client"]);import heptatorch as h
 client=Path(q["client"]);assert sorted(p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file())==sorted(q["client_pins"])
 for rel,e in q["client_pins"].items():read(client/rel,e)
 read(q["image"]["path"],q["image"]);read(q["owner_client"]["path"],q["owner_client"]);OWNER=module(q["owner"]["path"],q["owner"],"selection_gradfn_owner");REPLAY=module(q["replay"]["path"],q["replay"],"selection_gradfn_replay")
def meta(t):
 if t is None:return None
 if q["backend"]=="torch":return dict(shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),raw=t.detach().contiguous().numpy().tobytes().hex(),version=t._version,requires_grad=t.requires_grad,is_leaf=t.is_leaf)
 p=t.metadata();return dict(shape=list(p.shape),stride=list(p.strides),offset=t.storage_offset(),raw=t.to_bytes().hex(),version=p.version,requires_grad=p.requires_grad,is_leaf=p.is_leaf)
def desc(node):return None if node is None else dict(type=type(node).__name__,name=node.name())
rows=[]
for plan in plans:
 D=O/plan["id"];D.mkdir();s=None;c=None;kept=[];row=dict(id=plan["id"],kind=plan["kind"],status="RUNNING",checks=[])
 def keep(x):kept.append(x);return x
 def same(before,after,label,pointer_required=True):
  assert before["raw"]==after["raw"],"full owner bytes changed "+label
  pointer_equal=before["record"]["pointer"]==after["record"]["pointer"]
  assert not pointer_required or pointer_equal,"owner pointer changed "+label
  row["checks"].append(dict(label=label,complete_owner_readonly=True,all8_tables_and84_words=True,pointer_unchanged=pointer_equal,pointer_required=pointer_required))
 def rejected(call,status,label):
  before=c.capture(label+"-before");actual=None
  try:call()
  except h.NativeError as e:actual=e.status
  after=c.capture(label+"-after");same(before,after,label)
  row["checks"][-1].update(expected_status=status,actual_status=actual)
  assert actual==status,(label,actual,status)
 def query(t,label):
  before=c.capture(label+"-before");node=t.grad_fn;again=t.grad_fn;after=c.capture(label+"-after");same(before,after,label);assert node is again
  return node
 try:
  s=h.TensorSession(q["image"]["path"],expected_sha256=q["image"]["sha256"],trace_directory=D/"native");c=OWNER.Collector(s.native,D/"native/owners")
  x=keep(s.tensor([[1.,2.,3.,4.],[5.,6.,7.,8.]],dtype=h.float64,requires_grad=True));c.bind_root(x._handle);initial=c.capture("independent-root-constructor");node=initial["memory"].node(x._handle)
  assert node[51]==node[5]==0 and node[4]==node[30]==node[38]==1 and node[72]==4
  row["phase"]="control"
  if plan["kind"]=="reject":
   handles={"root":x._handle,"storage":node[27]};source=plan.get("source")
   if source:
    if source=="float32":t=keep(s.tensor([[1.,2.],[3.,4.]],dtype=h.float32,requires_grad=True))
    elif source=="untracked":t=keep(s.tensor([[1.,2.],[3.,4.]],dtype=h.float64))
    elif source=="numel257":t=keep(s.tensor(list(map(float,range(257))),dtype=h.float64,requires_grad=True))
    elif source=="rank5":t=keep(s.tensor([[[[[1.,2.]]]]],dtype=h.float64,requires_grad=True))
    elif source=="scalar":t=keep(s.tensor(1.,dtype=h.float64,requires_grad=True))
    else:raise AssertionError(source)
    handles["source"]=t._handle
   if "stale"in plan["fields"]:
    t=keep(s.tensor([9.,10.],dtype=h.float64,requires_grad=True));handles["stale"]=t._handle;t.release()
   fields=[handles[v]if isinstance(v,str)and v in handles else int(v)for v in plan["fields"]];command=[plan["opcode"],*fields]
   rejected(lambda:s.native.request([command]),plan["expected_status"],"single-rejected-frame")
   first=[61134,2,3,x._handle,1,1,0,0]
   rejected(lambda:s.native.request([first,command]),plan["expected_status"],"allocated-group-then-rejected-frame")
   before=c.capture("capability-after-rejections-before");cap=s.native.command(61000,1);after=c.capture("capability-after-rejections-after");same(before,after,"session-after-rejections",pointer_required=False);assert cap.value==int(q["feature_word"])and not cap.payload
  elif plan["kind"]=="capability":
   before=c.capture("capability-before");cap=s.native.command(61000,1);after=c.capture("capability-after");same(before,after,"capability",pointer_required=False);assert cap.value==int(plan["expected_word"])and not cap.payload;row["feature_word"]=str(cap.value)
  else:
   group=keep(s._wrap(s.native.command(61134,plan["version"],3,x._handle,1,plan["provenance"],0,0)))
   state=c.capture("group-descriptor");g=state["memory"].node(group._handle);gi=state["memory"].row(1,group._handle)[6]
   assert g[5]==60135 and g[20]==plan["provenance"] and g[23]==0
   row["group_descriptor"]=dict(index=gi,kind=g[5],provenance=g[20],birth=g[40],epoch=g[79])
   rejected(lambda:group.grad_fn,5,"incomplete-group-query")
   first=keep(group.narrow(1,0,2));rejected(lambda:first.grad_fn,5,"partially-filled-group-query")
   second=keep(group.narrow(1,2,2))
   state=c.capture("complete-group-descriptor");assert state["memory"].node(group._handle)[23]==4
   if plan["node"] is None:
    for label,t in [("legacy-group",group),("legacy-first-child",first),("legacy-second-child",second)]:rejected(lambda t=t:t.grad_fn,7,label)
   else:
    held=query(group,"complete-group-query")
    assert type(held).__name__==plan["node"]and held.name()==plan["node"]
    for label,t in [("first-child",first),("second-child",second)]:assert query(t,label)is held
    row["node"]=dict(type=type(held).__name__,name=held.name(),group_and_siblings_same_identity=True)
   group.release();loss=keep(first.sum());loss.backward();grad=keep(x.grad);assert grad.to_bytes()==struct.pack("<8d",1.,1.,0.,0.,1.,1.,0.,0.)
   row["root_gradient"]=grad.to_bytes().hex()
   if plan["node"] is not None:assert query(first,"post-backward")is held
  row["status"]="PASS"
 except BaseException as e:row.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),native_status=getattr(e,"status",None),traceback=traceback.format_exc()))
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
  if errors:row["status"]="FAIL"
 if s and(D/"native/transport.json").is_file():
  try:
   transport=json.loads((D/"native/transport.json").read_bytes());assert transport["exit_code"]==0 and transport["clean_eof"]
   frames=REPLAY.replay(Path(q["image"]["path"]),q["image"]["sha256"],D/"replay",D/"native",OWNER.replay_type(h.NativeSession),h.NativeError);rr=json.loads((D/"replay/full-owner-replay.json").read_bytes());assert rr["status"]=="PASS"
   row["wire_owner_replay"]=dict(equal=True,frames=frames,full_reads=rr["reads"])
  except BaseException as e:row["status"]="FAIL";row["wire_owner_replay"]=dict(equal=False,error=repr(e),traceback=traceback.format_exc())
 rows.append(row);put(D/"REPORT.json",enc(row));print(json.dumps(dict(id=row["id"],status=row["status"],life=row.get("ownership",{}).get("only_descriptor_pages_remain"),replay=row.get("wire_owner_replay",{}).get("equal"))),flush=True)
for p,e in list(wat.items()):read(p,e)
passed=sum(r["status"]=="PASS"for r in rows);report=dict(schema="heptatorch.f64-group-gradfn.protocol43.r43.v1",status="PASS_F64_GROUP_PROTOCOL43"if passed==43 else"FAIL_F64_GROUP_PROTOCOL43",count=len(rows),passed=passed,failed=[r["id"]for r in rows if r["status"]!="PASS"],cases=rows,image=q["image"],all_input_bytes_and_nine_fields_unchanged=True,inputs=wat,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(report=rp,count=len(rows),passed=passed,status=report["status"],failed=report["failed"])),flush=True)
sys.exit(0 if passed==43 else 1)
