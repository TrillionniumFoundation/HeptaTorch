import argparse,contextlib,hashlib,json,os,struct,sys,traceback,types,warnings
from pathlib import Path
ap=argparse.ArgumentParser()
for k in ("backend","plan","output","client","native","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();P=json.loads(Path(a.plan).read_bytes());O=Path(a.output);O.mkdir(parents=True,exist_ok=False);N=a.backend=="native"
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,v):
 b=enc(v)
 with Path(p).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert Path(p).read_bytes()==b
if N:
 sys.path.insert(0,a.client);import heptatorch as L
 p=Path(P["owner"]["path"]);b=p.read_bytes();assert len(b)==P["owner"]["bytes"]and hashlib.sha256(b).hexdigest()==P["owner"]["sha256"]
 OWNER=types.ModuleType("nll_existing_owner");OWNER.__file__=str(p);exec(compile(b,str(p),"exec"),OWNER.__dict__)
else:
 import torch as L
 assert L.version.git_version==P["torch_git"]and L.__version__==P["torch_version"]
 assert not os.environ.get("ATEN_CPU_CAPABILITY")
 L.set_num_threads(1);L.set_num_interop_threads(1)
def err(e):return dict(type=type(e).__name__,message=str(e))
def tensor(spec,s):
 dtype=getattr(L,spec.get("dtype","float32"));raw=bytes.fromhex(spec["raw"]);shape=spec["base_shape"]
 if N:t=s.from_bytes(raw,shape,dtype=dtype,requires_grad=False)
 elif raw:t=L.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape)
 else:t=L.empty(shape,dtype=dtype)
 if spec.get("layout")=="transpose":t=t.transpose(*spec["dims"])
 elif spec.get("layout")=="gapped":t=t.as_strided(spec["shape"],spec["stride"],spec["offset"])
 return t.requires_grad_(spec.get("requires_grad",False))
def snap(t,graph=False):
 if t is None:return None
 b=t.to_bytes()if N else bytes(t.detach().contiguous().reshape(-1).view(L.uint8).tolist())
 r=dict(raw=b.hex(),shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=str(t.dtype),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=t._version)
 if graph:
  try:
   g=t.grad_fn;h=t.grad_fn;r["grad_fn"]=dict(name=None if g is None else type(g).__name__,same_object=g is h)
  except Exception as e:r["grad_fn_error"]=err(e)
 return r
def storage(t):return t.metadata().storage_id if N else t.untyped_storage()._cdata
def canon(v):
 if isinstance(v,L.Tensor):return dict(tensor=snap(v))
 if type(v)is float:return dict(f64=struct.pack("<d",v).hex())
 if isinstance(v,dict):return{str(k):canon(x)for k,x in v.items()}
 if isinstance(v,tuple):return dict(tuple=[canon(x)for x in v])
 if isinstance(v,list):return[canon(x)for x in v]
 if v is None or type(v)in(bool,int,str):return v
 return dict(type=type(v).__name__)
def replay(D):
 src=D/"native";dst=D/"replay";raw=(src/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(L.NativeSession)(a.native,expected_sha256=a.expected,trace_directory=dst,timeout=10)as s:
  while at<len(raw):
   magic,n=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01"and at+16+n<=len(raw);body=raw[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except L.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=count,owner_reads=r["reads"],all_wire_bytes_equal=True)
rows=[]
for c in P["cases"]:
 D=O/c["id"];D.mkdir();row=dict(id=c["id"],status="CAPTURED");s=collector=None;ledger=[];diagnostics=[];ob={};root=x=target=weight=out=module=None;stage="session"
 try:
  if N:
   s=L.TensorSession(a.native,expected_sha256=a.expected,trace_directory=D/"native",timeout=10);wrap=s._wrap
   def traced_wrap(response,*,rankn=False):
    t=wrap(response,rankn=rankn);ledger.append(t);return t
   s._wrap=traced_wrap
  stage="inputs";root=tensor(c["input"],s);x=root;target=tensor(c["target"],s);weight=None if c["weight"]is None else tensor(c["weight"],s)
  if N:collector=OWNER.Collector(s.native,D/"native"/"owners");collector.bind_root(root._handle)
  if c.get("chain")=="clone":x=root.clone()
  elif c.get("chain")=="mul":x=root*1.5
  def observe():
   r={}
   for name,t in (("root",root),("input",x),("target",target),("weight",weight),("output",out)):
    try:r[name]=snap(t,graph=name in("input","output"))
    except Exception as e:r[name]=dict(snapshot_error=err(e))
   try:r["root_gradient"]=snap(root.grad)
   except Exception as e:r["root_gradient"]=dict(snapshot_error=err(e))
   return r
  ob["before"]=observe();kwargs=dict(c.get("kwargs",{}));kwargs["weight"]=weight
  stage="forward"
  with warnings.catch_warnings(record=True)as ws:
   warnings.simplefilter("always")
   try:
    xin=x;tin=target
    if c.get("error")=="input_non_tensor":xin=[1.0,2.0]
    if c.get("error")=="target_non_tensor":tin=[0,1]
    if c.get("error")=="weight_non_tensor":kwargs["weight"]=[1.0,1.0,1.0,1.0]
    cm=L.no_grad()if c.get("no_grad")else contextlib.nullcontext()
    with cm:
     if c["frontend"]=="module":
      module=L.nn.NLLLoss(**kwargs)
      out=module(xin)if c.get("error")=="missing_target"else module(xin,tin)
     else:out=L.nn.functional.nll_loss(xin,**kwargs)if c.get("error")=="missing_target"else L.nn.functional.nll_loss(xin,tin,**kwargs)
    ob["forward"]=dict(status="RETURNED")
   except Exception as e:ob["forward"]=dict(status="RAISED",error=err(e));diagnostics.append(dict(stage=stage,traceback=traceback.format_exc()))
   ob["forward"]["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws]
  if module is not None:
   try:
    ob["module"]=dict(repr=repr(module),training=module.training,reduction=module.reduction,ignore_index=module.ignore_index,parameters=list(module.named_parameters()),buffers={n:snap(t)for n,t in module.named_buffers()},weight_same_object=module.weight is weight)
   except Exception as e:ob["module"]=dict(error=err(e))
  ob["after_forward"]=observe()
  if N:collector.capture("after-forward")
  ob["events"]=[]
  if out is not None and c["kind"]=="module_lifecycle":
   for ai,action in enumerate(c["module_actions"]):
    stage="module-"+str(ai);ev=dict(action=action)
    try:
     if action=="state":
      sd=module.state_dict();ev["state"]={k:snap(t)for k,t in sd.items()};ev["weight_alias"]=(storage(sd["weight"])==storage(weight))if"weight"in sd else None;ev["same_tensor"]=sd.get("weight")is weight
     elif action=="train_eval":
      ev["eval_same"]=module.eval()is module;ev["eval_training"]=module.training;ev["train_same"]=module.train()is module;ev["train_training"]=module.training
     elif action=="load":
      if weight is None:sd={}
      else:
       clone=weight.clone()
       with L.no_grad():clone.fill_(0.75)
       sd={"weight":clone}
      loaded=module.load_state_dict(sd);ev["load"]=dict(missing_keys=list(loaded.missing_keys),unexpected_keys=list(loaded.unexpected_keys));ev["weight"]=snap(module.weight);new=module(x,target);ev["new_output"]=snap(new,True)
     elif action=="load_bad_shape":
      bad=tensor(c["bad_weight"],s)
      module.load_state_dict({"weight":bad})
     elif action=="load_unexpected":module.load_state_dict({"extra":root})
     elif action=="load_missing":module.load_state_dict({})
     else:raise AssertionError(action)
     ev["status"]="RETURNED"
    except Exception as e:ev.update(status="RAISED",error=err(e));diagnostics.append(dict(stage=stage,traceback=traceback.format_exc()))
    ob["events"].append(ev)
    if N:collector.capture("after-module-"+str(ai))
  elif out is not None and c["kind"]=="saved":
   stage="mutation";victim={"input":x,"target":target,"weight":weight,"output":out}[c["mutate"]];ev=dict(action="mutate-"+c["mutate"])
   try:
    with L.no_grad():victim.fill_(c["mutation_value"])
    ev["status"]="RETURNED"
   except Exception as e:ev.update(status="RAISED",error=err(e));diagnostics.append(dict(stage=stage,traceback=traceback.format_exc()))
   ev["after"]=observe();ob["events"].append(ev)
   if N:collector.capture("after-mutation")
  if out is not None and c.get("backward",False)and c["kind"]!="module_lifecycle":
   count=2 if c.get("repeat")else 1
   for bi in range(count):
    stage="backward-"+str(bi);ev=dict(action="backward",iteration=bi)
    try:
     seed=tensor(c["seed"],s)
     with warnings.catch_warnings(record=True)as ws:
      warnings.simplefilter("always")
      try:ret=out.backward(seed,retain_graph=bi+1<count);ev.update(status="RETURNED",return_value=canon(ret))
      except Exception as e:ev.update(status="RAISED",error=err(e));diagnostics.append(dict(stage=stage,traceback=traceback.format_exc()))
      ev["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws]
    except Exception as e:ev.update(status="RAISED",error=err(e));diagnostics.append(dict(stage=stage,traceback=traceback.format_exc()))
    ev["after"]=observe();ob["events"].append(ev)
    if N:collector.capture("after-backward-"+str(bi))
  ob["final"]=observe();row["semantic"]=ob
 except Exception as e:row.update(status="CAPTURE_FAILED",stage=stage,error=err(e),traceback=traceback.format_exc(),partial_semantic=ob)
 finally:
  if s is not None:
   try:
    for t in reversed(ledger):
     if not t._released:t.release()
    row["audit"]=s.audit();row["owner"]=collector.finish_after_release()if collector else None
   except Exception as e:row.update(status="CAPTURE_FAILED",cleanup_error=err(e),cleanup_traceback=traceback.format_exc())
   finally:
    try:s.close()
    except Exception as e:row.update(status="CAPTURE_FAILED",close_error=err(e))
  if s is not None:
   try:row["replay"]=replay(D)
   except Exception as e:row.update(status="CAPTURE_FAILED",replay_error=err(e),replay_traceback=traceback.format_exc())
 row["diagnostics"]=diagnostics;rows.append(row);put(D/"RESULT.json",row)
foreign=[n for n in sys.modules if N and(n=="torch"or n.startswith("torch.")or n=="numpy"or n.startswith("numpy."))];assert not foreign
report=dict(schema="heptatorch.nllloss-public-f32.observations.r46.v1",backend=a.backend,plan_sha256=hashlib.sha256(Path(a.plan).read_bytes()).hexdigest(),python=sys.version,torch_git=None if N else L.version.git_version,cpu=None if N else L.backends.cpu.get_cpu_capability(),cases=rows,captured=sum(r["status"]=="CAPTURED"for r in rows),native_imported_oracle_modules=foreign)
put(O/"REPORT.json",report);print(json.dumps(dict(cases=len(rows),captured=report["captured"],report_sha256=hashlib.sha256((O/"REPORT.json").read_bytes()).hexdigest()),sort_keys=True))
sys.exit(0 if report["captured"]==len(rows)else 1)
