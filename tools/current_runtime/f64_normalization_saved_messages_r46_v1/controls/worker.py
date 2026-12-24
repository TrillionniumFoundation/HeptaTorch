import argparse,hashlib,json,math,pathlib,pickle,struct,sys,traceback,types,warnings
ap=argparse.ArgumentParser()
for key in ("backend","output","image","client","expected"):ap.add_argument("--"+key,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
native=a.backend=="native"
if native:
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(plan["owner_path"]);raw=op.read_bytes()
 assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("normalization_fixed_owner");OWNER.__file__=str(op);exec(compile(raw,str(op),"exec"),OWNER.__dict__)
else:
 import torch as ht
 ht.set_num_threads(1)
 assert ht.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def error(e):return {"type":type(e).__name__,"message":str(e)}
def observe(t):
 if t is None:return None
 raw=t._values()[1] if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 out={"words":list(struct.unpack("<%dQ"%(len(raw)//8),raw)),"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),"dtype_float64":t.dtype is ht.float64,"version":t._version,"requires_grad":bool(t.requires_grad),"is_leaf":bool(t.is_leaf)}
 try:
  node=t.grad_fn;out["grad_fn"]=None if node is None else node.name()
  out["grad_fn_identity_stable"]=node is t.grad_fn
 except Exception as e:out["grad_fn_error"]=error(e)
 return out
def module_state(m):
 return {"name":m._get_name(),"repr":repr(m),"extra_repr":m.extra_repr(),"constants":getattr(m,"__constants__",None),"has_dim":hasattr(m,"dim"),"dim":getattr(m,"dim",None),"training":m.training,"parameters":list(dict(m.named_parameters())),"buffers":list(dict(m.named_buffers())),"state_keys":list(m.state_dict()),"children":list(dict(m.named_children()))}
def instantiate(c):
 cls=getattr(ht.nn,c["module"])
 return cls() if c["module"]=="Softmax2d" or c.get("omit_dim") else cls(c.get("dim"))
def tensor(raw,shape,requires,session):
 if native:return session.from_bytes(raw,shape,dtype=ht.float64,requires_grad=requires)
 t=(ht.frombuffer(bytearray(raw),dtype=ht.float64).clone().reshape(shape) if raw else ht.empty(shape,dtype=ht.float64))
 return t.requires_grad_(requires)
def grad(t,owned):
 g=t.grad
 if g is not None:owned.append(g)
 return observe(g)
def replay(case):
 src=case/"native";dst=case/"replay";frames=(src/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=dst,timeout=10)as session:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01" and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:session.exchange(body)
   except ht.NativeError:pass
   count+=1
 for name in ("requests.frames.bin","responses.frames.bin"):assert (src/name).read_bytes()==(dst/name).read_bytes()
 report=json.loads((dst/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return {"frames":count,"all_wire_bytes_equal":True,"owner_reads":report["reads"]}
rows=[]
for c in plan["cases"]:
 case=O/c["id"];case.mkdir();r={"id":c["id"],"kind":c["kind"],"status":"PASS_OBSERVATION"};session=collector=None;owned=[];stage="constructor"
 try:
  with warnings.catch_warnings(record=True)as captured:
   warnings.simplefilter("always")
   if c["kind"]=="config":
    m=instantiate(c);obs={"initial":module_state(m)}
    assert m.eval() is m;obs["eval_training"]=m.training
    assert m.train() is m;obs["train_training"]=m.training
    if c.get("restore_missing_dim"):
     state=m.__dict__.copy();state.pop("dim",None);state["training"]=False
     restored=type(m).__new__(type(m));restored.__setstate__(state);obs["restored"]=module_state(restored)
    if c.get("pickle"):
     restored=pickle.loads(pickle.dumps(m));obs["pickled"]=module_state(restored)
    r["outcome"]={"kind":"return","module":obs}
   else:
    stage="input"
    if native:session=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native",timeout=10)
    raw=bytes.fromhex(c["raw"]);root=tensor(raw,c["root_shape"],c["mode"]!="plain",session);owned.append(root)
    if native:
     collector=OWNER.Collector(session.native,case/"native"/"owners");collector.bind_root(root._handle)
    inp=root
    if "view" in c:
     v=c["view"];inp=root.as_strided(v["shape"],v["stride"],v["offset"]);owned.append(inp)
     if inp.requires_grad:inp.retain_grad()
    root_before=observe(root);input_before=observe(inp);stage="constructor";m=instantiate(c)
    obs={"module":module_state(m),"root_before":root_before,"input_before":input_before}
    events=[];handles=[]
    if c.get("hooks"):
     def pre(mod,args):events.append({"stage":"pre","same_module":mod is m,"same_input":args[0]is inp})
     def post(mod,args,out):events.append({"stage":"post","same_module":mod is m,"same_input":args[0]is inp,"shape":list(out.shape)})
     handles=[m.register_forward_pre_hook(pre),m.register_forward_hook(post)]
    stage="forward"
    with ht.no_grad() if c["mode"]=="no_grad" else ht.enable_grad():out=m(inp)
    owned.append(out);obs["output"]=observe(out);obs["root_after_forward"]=observe(root)
    assert root_before==obs["root_after_forward"],"normalization leaves input data and metadata unchanged"
    if native:collector.capture("after-forward")
    obs["gradients"]=[]
    if c["mode"]=="tracked":
     out.retain_grad()
     count=out.numel();seed_raw=b"".join(struct.pack("<d",((i%5)-2)*0.125)for i in range(count))
     seed=tensor(seed_raw,list(out.shape),False,session);owned.append(seed)
     obs["before_mutation"]={"root":observe(root),"input":observe(inp),"output":observe(out)}
     target=None
     if c["scenario"]=="input_mutation":target=inp
     elif c["scenario"]=="output_mutation":target=out
     elif c["scenario"]=="output_alias_mutation":
      target=out.as_strided(list(out.shape),list(out.stride()),out.storage_offset());owned.append(target)
     if target is not None:
      stage="mutation"
      with ht.no_grad():target.add_(0.25)
     obs["after_mutation"]={"root":observe(root),"input":observe(inp),"output":observe(out),"alias":observe(target)if c["scenario"]=="output_alias_mutation"else None}
     if native:collector.capture("after-mutation")
     passes=2 if c["scenario"]=="freed_second_backward"else 1
     for index in range(passes):
      stage="backward-"+str(index);answer={"index":index}
      try:out.backward(seed,retain_graph=False);answer["result"]={"kind":"return"}
      except Exception as exc:answer["result"]={"kind":"raise","error":error(exc)}
      answer["root"]=grad(root,owned);answer["input"]=grad(inp,owned);answer["output_gradient"]=grad(out,owned);answer["output"]=observe(out)
      obs["gradients"].append(answer)
      if native:collector.capture(stage)
    else:raise AssertionError("Saved24 cases must remain tracked")
    for handle in handles:handle.remove()
    obs["hook_events"]=events;r["outcome"]={"kind":"return","observation":obs}
   r["warnings"]=[{"category":type(w.message).__name__,"message":str(w.message),"filename":w.filename,"lineno":w.lineno}for w in captured]
 except Exception as e:
  r["outcome"]={"kind":"raise","stage":stage,"error":error(e)}
  r["exception_traceback"]=traceback.format_exc()
  if "captured" in locals():r["warnings"]=[{"category":type(w.message).__name__,"message":str(w.message),"filename":w.filename,"lineno":w.lineno}for w in captured]
 finally:
  if session is not None:
   try:
    for item in reversed(owned):
     if not item._released:item.release()
    r["audit"]=session.audit();r["ownership"]=collector.finish_after_release()if collector else None
   except Exception as e:r["status"]="FAIL_OBSERVATION";r["cleanup_error"]={"error":error(e),"traceback":traceback.format_exc()}
   finally:
    try:session.close()
    except Exception as e:r["status"]="FAIL_OBSERVATION";r["close_error"]=error(e)
 if session is not None:
  try:r["replay"]=replay(case)
  except Exception as e:r["status"]="FAIL_OBSERVATION";r["replay_error"]={"error":error(e),"traceback":traceback.format_exc()}
 rows.append(r)
 (case/"RESULT.json").write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
report={"backend":a.backend,"python":sys.version,"torch_version":getattr(ht,"__version__",None),"torch_git":getattr(getattr(ht,"version",None),"git_version",None),"cases":rows,"observed":sum(r["status"]=="PASS_OBSERVATION"for r in rows),"native_sessions":sum("replay"in r for r in rows),"native_imported_oracle_modules":[name for name in sys.modules if native and (name=="torch"or name.startswith("torch.")or name=="numpy"or name.startswith("numpy."))]}
assert not report["native_imported_oracle_modules"]
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(raw)
print(json.dumps({"cases":len(rows),"observed":report["observed"],"native_sessions":report["native_sessions"],"report":pin(raw)},sort_keys=True))
sys.exit(0 if report["observed"]==len(rows)else 1)
