import argparse,collections,gc,hashlib,json,pathlib,struct,sys,traceback,types,warnings
ap=argparse.ArgumentParser()
for k in ("backend","output","client","image","expected","plan"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False)
plan=json.loads(pathlib.Path(a.plan).read_bytes());native=a.backend=="native"
if native:
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(plan["owner_path"]);raw=op.read_bytes()
 assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("assign_fixed_owner");OWNER.__file__=str(op);exec(compile(raw,str(op),"exec"),OWNER.__dict__)
else:
 import torch as ht
 ht.set_num_threads(1)
 assert ht.__version__=="2.15.0+cpu" and ht.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 assert not ht.__future__.get_swap_module_params_on_conversion()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def err(e):return {"type":type(e).__name__,"message":str(e)}
class StateModule(ht.nn.Module):
 def __init__(self):super().__init__()
class ExtraStateModule(StateModule):
 def get_extra_state(self):return self.extra
 def set_extra_state(self,value):self.extra=value
def replay(case,source):
 dst=source.parent/"replay";frames=(source/"requests.frames.bin").read_bytes();at=count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=dst,timeout=10)as sess:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at)
   assert magic==b"HTOWNR01" and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:sess.exchange(body)
   except ht.NativeError:pass
   count+=1
 for name in ("requests.frames.bin","responses.frames.bin"):assert (source/name).read_bytes()==(dst/name).read_bytes()
 report=json.loads((dst/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return {"frames":count,"all_wire_bytes_equal":True,"owner_reads":report["reads"]}
rows=[]
for c in plan["cases"]:
 case=O/c["id"];case.mkdir()
 sessions=[];collectors=[];owned=[];events=[];refs=collections.OrderedDict();stage="setup"
 r={"id":c["id"],"kind":c["kind"],"status":"PASS_OBSERVATION"}
 def keep(t):
  if isinstance(t,ht.Tensor):owned.append(t)
  return t
 def tensor(dtype,shape,role="source",requires=False,session_index=0,raw=None):
  dt=getattr(ht,dtype);fmt="f"if dtype=="float32"else"d"
  n=1
  for size in shape:n*=size
  values=plan["values"][role]
  raw=bytes.fromhex(raw)if raw is not None else b"".join(struct.pack("<"+fmt,values[i%len(values)])for i in range(n))
  if native:
   t=sessions[session_index].from_bytes(raw,shape,dtype=dt,requires_grad=requires);keep(t)
   if collectors[session_index]is None:
    col=OWNER.Collector(sessions[session_index].native,case/("session%d"%session_index)/"native/owners")
    collectors[session_index]=col;col.bind_root(t._handle)
  else:
   t=(ht.frombuffer(bytearray(raw),dtype=dt).clone().reshape(shape)if raw else ht.empty(shape,dtype=dt))
   t.requires_grad_(requires);keep(t)
  return t
 def parameter(t,requires):
  return keep(ht.nn.Parameter(t,requires_grad=requires))
 def snapshot(t,with_grad=True):
  if t is None:return None
  data=t.to_bytes()if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
  node=t.grad_fn
  result={"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),
   "dtype":"float32"if t.dtype==ht.float32 else"float64"if t.dtype==ht.float64 else str(t.dtype),
   "device":str(t.device),"raw":data.hex(),"requires_grad":bool(t.requires_grad),"leaf":bool(t.is_leaf),
   "version":t._version,"node":None if node is None else node.name(),"parameter":isinstance(t,ht.nn.Parameter)}
  if with_grad:
   g=t.grad;keep(g);result["grad"]=snapshot(g,False)if g is not None else None
  return result
 def module_items(m):
  out=collections.OrderedDict()
  for k,v in m.named_parameters(remove_duplicate=False):out["parameter:"+k]=v
  for k,v in m.named_buffers(remove_duplicate=False):out["buffer:"+k]=v
  return out
 def observe(m,checkpoint):
  entries=collections.OrderedDict(refs)
  entries.update(("module:"+k,v)for k,v in module_items(m).items())
  entries.update(("checkpoint:"+k,v)for k,v in checkpoint.items()if isinstance(v,ht.Tensor))
  for t in entries.values():keep(t)
  names=list(entries)
  identities=[[x,y]for i,x in enumerate(names)for y in names[i+1:]if entries[x]is entries[y]]
  state=m.state_dict(keep_vars=True)
  for v in state.values():keep(v)
  return {"tensors":{k:snapshot(v)for k,v in entries.items()},"identical":identities,
   "parameters":list(dict(m.named_parameters())),"all_parameters":list(dict(m.named_parameters(remove_duplicate=False))),
   "buffers":list(dict(m.named_buffers())),"state_keys":list(state),
   "nonpersistent":{name:sorted(mod._non_persistent_buffers_set)for name,mod in m.named_modules()},
   "extra":m.extra if isinstance(m,ExtraStateModule)else None}
 def capture(label):
  if native:
   for col in collectors:
    if col is not None:col.capture(label)
 def make_old(m,name,dtype,shape,requires,buffer=False,persistent=True):
  base=tensor(dtype,shape,"target",False)
  if buffer:value=base;value.requires_grad_(requires);m.register_buffer(name,value,persistent=persistent)
  else:value=parameter(base,requires);m.register_parameter(name,value)
  refs["old:"+name]=value;refs["old_base:"+name]=base
  return value
 def seed(t):
  if t.requires_grad and t.is_leaf:
   loss=keep(t.sum());loss.backward();keep(t.grad)
 try:
  if native:
   for i in range(2 if c["kind"]=="cross_session"else 1):
    d=case/("session%d"%i);d.mkdir()
    sessions.append(ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=d/"native",timeout=10))
    collectors.append(None)
  dtype=c["dtype"];kind=c["kind"];m=ExtraStateModule()if kind=="extra_state"else StateModule()
  if kind=="extra_state":m.extra={"version":"old"}
  checkpoint=collections.OrderedDict();assign=c.get("assign",True);strict=c.get("strict",True)
  if kind=="ownership_probe":
   base=tensor(dtype,[2],"source",True);p=parameter(base,c["target_requires"]);m.register_parameter("p",p)
   refs["old:p"]=p;refs["input"]=base;checkpoint["p"]=base
   before=observe(m,checkpoint)
   with ht.no_grad():base.fill_(plan["mutation_values"][0])
   changed=observe(m,checkpoint);capture("shared-after-fill")
   refs.pop("input");checkpoint.clear()
   if native:base.release()
   after_release=observe(m,checkpoint);capture("base-released-parameter-live")
   r["observation"]={"before":before,"changed":changed,"after_release":after_release}
  else:
   target_kind=c.get("target_kind","parameter")
   shape=[]if kind=="scalar_compat"else[2,2]if kind=="strided"else[2]
   target_requires=c.get("target_requires",True)if target_kind=="parameter"else False
   old=make_old(m,"p",dtype,shape,target_requires,buffer=target_kind=="buffer")
   source_dtype=c.get("source_dtype",dtype);source_shape=[1]if kind=="scalar_compat"else shape
   src=tensor(source_dtype,source_shape,"source",c.get("source_requires",False),
              session_index=1 if kind=="cross_session"else 0,raw=c.get("source_raw"))
   if kind=="strided":src=keep(src.transpose(0,1))
   if c.get("source_type")=="parameter":src=parameter(src,c.get("source_requires",False))
   checkpoint["p"]=src;refs["input"]=src
   if kind in ("parameter","scalar_compat"):
    seed(old)
    seed(src)
   if kind in ("shared_tensor","shared_parameter","shared_target","storage_aliases","missing","unexpected","shape_error","non_tensor","posthook_keys"):
    if kind=="shared_target":m.register_parameter("q",old);refs["old:q"]=old
    else:make_old(m,"q",dtype,[2],False)
    if kind=="shared_parameter":
     src=parameter(src,True);checkpoint["p"]=src;refs["input"]=src;checkpoint["q"]=src
    elif kind=="shared_tensor":checkpoint["q"]=src
    elif kind=="storage_aliases":checkpoint["q"]=keep(src.detach())
    else:checkpoint["q"]=tensor(dtype,[3]if kind=="shape_error"else[2],"second")
    if kind in ("missing","posthook_keys"):checkpoint.pop("q")
    if kind=="non_tensor":checkpoint["q"]="not-a-tensor"
    if kind in ("unexpected","posthook_keys"):
     checkpoint["unexpected"]=tensor(dtype,[2],"second");checkpoint["p.extra"]=tensor(dtype,[2],"second")
   if kind=="parameter_into_buffer":
    del m.p;refs["old:p"]=old
    m.register_buffer("p",refs["old_base:p"])
    refs["old:buffer"]=m.p
    src=parameter(src,True);checkpoint["p"]=src;refs["input"]=src
   if kind=="nested":
    child=StateModule();make_old(child,"weight",dtype,[2],False);m.child=child
    checkpoint["child.weight"]=tensor(dtype,[2],"second")
   if kind=="none_registered":
    m.register_parameter("none_parameter",None);m.register_buffer("none_buffer",None)
    checkpoint["none_parameter"]=tensor(dtype,[2],"second");checkpoint["none_buffer"]=tensor(dtype,[2],"second")
   if kind=="nonpersistent":
    make_old(m,"b",dtype,[2],False,buffer=True,persistent=False)
    checkpoint["b"]=tensor(dtype,[2],"second")
   if kind=="metadata_assign":
    checkpoint._metadata=collections.OrderedDict({"":{"version":1,"assign_to_params_buffers":True}});assign=False
   if kind=="prehook_copy":
    def pre(module,sd,prefix,metadata,strict,missing,unexpected,errors):
     events.append({"kind":"pre","prefix":prefix,"assign_before":metadata.get("assign_to_params_buffers"),"strict":strict})
     metadata["assign_to_params_buffers"]=False
    m.register_load_state_dict_pre_hook(pre)
   if kind=="posthook_keys":
    def post(module,incompatible):
     events.append({"kind":"post","missing_before":list(incompatible.missing_keys),"unexpected_before":list(incompatible.unexpected_keys)})
     incompatible.missing_keys.clear();incompatible.unexpected_keys.clear()
    m.register_load_state_dict_post_hook(post)
   if kind=="extra_state":checkpoint["_extra_state"]={"version":"new","items":[2,3]}
   if kind in ("state_keep_vars","state_detached"):
    checkpoint=m.state_dict(keep_vars=kind=="state_keep_vars")
    for value in checkpoint.values():keep(value)
   before=observe(m,checkpoint);capture("before-load");stage="load"
   try:
    result=m.load_state_dict(checkpoint,strict=strict,assign=assign)
    outcome={"kind":"return","missing":list(result.missing_keys),"unexpected":list(result.unexpected_keys)}
   except Exception as e:outcome={"kind":"raise","error":err(e)}
   after=observe(m,checkpoint);capture("after-load")
   for trained_parameter in m.parameters():seed(trained_parameter)
   after_training=observe(m,checkpoint);capture("after-assignment-backward")
   mutations=[];seen=set();stage="mutation"
   for key,value in checkpoint.items():
    if not isinstance(value,ht.Tensor)or id(value)in seen:continue
    seen.add(id(value))
    if len(mutations)==2:break
    with ht.no_grad():value.fill_(plan["mutation_values"][len(mutations)])
    mutations.append({"checkpoint_key":key,"state":observe(m,checkpoint)})
    capture("checkpoint-mutated-"+key)
   # All held pre-load Parameter objects remain usable until explicit release.
   current_ids={id(v)for v in module_items(m).values()}
   input_ids={id(v)for v in checkpoint.values()if isinstance(v,ht.Tensor)}
   release_ids={id(t)for key,t in refs.items()if key.startswith("old:")and id(t)not in current_ids|input_ids}
   released=[key for key,t in refs.items()if key.startswith("old:")and id(t)in release_ids]
   if native:
    done=set()
    for t in refs.values():
     if id(t)in release_ids and id(t)not in done:
      if not t._released:t.release()
      done.add(id(t))
   for key,t in list(refs.items()):
    if id(t)in release_ids:refs.pop(key)
   survived=observe(m,checkpoint);capture("held-old-objects-released")
   r["observation"]={"before":before,"outcome":outcome,"after":after,"after_training":after_training,"events":events,"mutations":mutations,"released_old":released,"survived":survived,
                      "checkpoint_metadata":getattr(checkpoint,"_metadata",None)}

 except Exception as e:
  r["status"]="FAIL_OBSERVATION";r["stage"]=stage;r["error"]=err(e);r["traceback"]=traceback.format_exc()
 finally:
  if native:
   try:
    for item in reversed(owned):
     if not item._released:item.release()
    r["ownership"]=[]
    for i,session in enumerate(sessions):
     assert session.audit()
     assert collectors[i]is not None
     r["ownership"].append(collectors[i].finish_after_release())
   except Exception as e:
    r["status"]="FAIL_OBSERVATION";r["cleanup_error"]={"error":err(e),"traceback":traceback.format_exc()}
   finally:
    for session in sessions:
     try:session.close()
     except Exception as e:r["status"]="FAIL_OBSERVATION";r.setdefault("close_errors",[]).append(err(e))
 if native:
  try:r["replays"]=[replay(case,case/("session%d"%i)/"native")for i in range(len(sessions))]
  except Exception as e:r["status"]="FAIL_OBSERVATION";r["replay_error"]={"error":err(e),"traceback":traceback.format_exc()}
 rows.append(r);dump(case/"RESULT.json",r)
forbidden=[name for name in sys.modules if native and(name=="torch"or name.startswith("torch.")or name=="numpy"or name.startswith("numpy."))]
assert not forbidden
report={"schema":"heptatorch.load-state-assign.fixed-observations.r46.v1","backend":a.backend,"python":sys.version,
 "torch_version":getattr(ht,"__version__",None),"torch_git":getattr(getattr(ht,"version",None),"git_version",None),
 "torch_build":None if native else ht.__config__.show(),"torch_cpu_capability":None if native else ht.backends.cpu.get_cpu_capability(),
 "torch_threads":None if native else ht.get_num_threads(),"cases":rows,"population":len(rows),
 "observed":sum(r["status"]=="PASS_OBSERVATION"for r in rows),"native_forbidden_imports":forbidden,
 "complete_native_owner_and_replay":native and all(r["status"]=="PASS_OBSERVATION" and r.get("ownership") and r.get("replays")for r in rows)}
dump(O/"REPORT.json",report)
print(json.dumps({"cases":len(rows),"observed":report["observed"],"report":pin((O/"REPORT.json").read_bytes())},sort_keys=True))
sys.exit(0 if report["observed"]==len(rows)else 1)
