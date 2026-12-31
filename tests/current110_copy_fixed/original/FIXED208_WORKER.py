import argparse,inspect,hashlib,json,pathlib,struct,sys,traceback,types,warnings
ap=argparse.ArgumentParser()
for key in("backend","output","image","client","expected","repository","installation","wheel","pip_install"):ap.add_argument("--"+key,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin);native=a.backend=="native"
if native:
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(plan["owner_path"]);raw=op.read_bytes()
 assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("hardswish_fixed_owner");OWNER.__file__=str(op);exec(compile(raw,str(op),"exec"),OWNER.__dict__)
else:
 import torch as ht
 ht.set_num_threads(1)
 assert ht.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 installation_raw=pathlib.Path(a.installation).read_bytes()
 assert len(installation_raw)==9408 and hashlib.sha256(installation_raw).hexdigest()=="cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865"
 INSTALLATION=types.ModuleType("copy_phase64_original_installation");INSTALLATION.__file__=a.installation
 exec(compile(installation_raw,a.installation,"exec"),INSTALLATION.__dict__)
 installation_state=INSTALLATION.begin(a.repository,O,ht,a.wheel,a.pip_install)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def error(e):return {"type":type(e).__name__,"message":str(e)}
def observe(t):
 if t is None:return None
 raw=t._values()[1]if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 width=4 if t.dtype is ht.float32 else 8;fmt="I"if width==4 else"Q"
 out={"words":list(struct.unpack("<%d%s"%(len(raw)//width,fmt),raw)),"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),"dtype":"float32"if width==4 else"float64","version":t._version,"requires_grad":bool(t.requires_grad),"is_leaf":bool(t.is_leaf)}
 node=t.grad_fn;out["grad_fn"]=None if node is None else node.name();out["grad_fn_identity_stable"]=node is t.grad_fn
 return out
def tensor(raw,shape,requires,session,dtype):
 d=getattr(ht,dtype)
 if native:return session.from_bytes(raw,shape,dtype=d,requires_grad=requires)
 t=(ht.frombuffer(bytearray(raw),dtype=d).clone().reshape(shape).clone()if raw else ht.empty(shape,dtype=d))
 return t.requires_grad_(requires)
def grad(t,owned):
 g=t.grad
 if g is not None:owned.append(g)
 return observe(g)
def replay(case):
 src=case/"native";dst=case/"replay";frames=(src/"requests.frames.bin").read_bytes();at=count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=dst,timeout=10)as session:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:session.exchange(body)
   except ht.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 report=json.loads((dst/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return {"frames":count,"all_wire_bytes_equal":True,"owner_reads":report["reads"]}
def view(base,c):
 v=c["view"];kind=v["kind"]
 if kind=="none":return base
 if kind=="transpose":return base.transpose(0,1)
 if kind=="narrow":return base.narrow(1,1,2)
 if kind=="select":return base.select(1,1)
 if kind=="expand":return base.expand(2,3)
 if kind=="strided":return base.as_strided(v["shape"],v["stride"],v["offset"])
 raise AssertionError(kind)
def module_state(m):
 return {"name":m._get_name(),"repr":repr(m),"extra_repr":m.extra_repr(),"constants":getattr(m,"__constants__",None),"inplace":m.inplace,"training":m.training,"parameters":list(dict(m.named_parameters())),"buffers":list(dict(m.named_buffers())),"state_keys":list(m.state_dict()),"children":list(dict(m.named_children()))}
rows=[]
for c in plan["cases"]:
 case=O/c["id"];case.mkdir();r={"id":c["id"],"kind":c["kind"],"status":"PASS_OBSERVATION"};session=collector=None;owned=[];stage="input";obs={}
 try:
  with warnings.catch_warnings(record=True)as captured:
   warnings.simplefilter("always")
   if native:session=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native",timeout=10)
   tracked=c["mode"]!="plain";root=tensor(bytes.fromhex(c["raw"]),c["root_shape"],tracked,session,c["dtype"]);owned.append(root)
   if native:collector=OWNER.Collector(session.native,case/"native"/"owners");collector.bind_root(root._handle)
   stage="input-construction";base=root*1.0 if c["mode"]=="nonleaf"else root
   if base is not root:owned.append(base)
   with ht.no_grad()if c.get("scenario")=="no_grad_created_view"else ht.enable_grad():inp=view(base,c)
   if inp is not base:owned.append(inp)
   retain_before=c.get("scenario")=="retains_before"
   if retain_before:inp.retain_grad()
   external=None
   if c.get("scenario")=="external_saved":external=inp*inp;owned.append(external)
   obs={"root_before":observe(root),"base_before":observe(base),"input_before":observe(inp),"api":c["api"]}
   if c["api"]=="module":
    m=ht.nn.Hardswish(inplace=True);obs["module"]=module_state(m)
    call=lambda:m(inp)
   else:call=lambda:ht.nn.functional.hardswish(inp,inplace=True)
   stage="forward"
   if native:before=collector.capture("before-forward")
   try:
    with ht.no_grad()if c["mode"]=="no_grad"else ht.enable_grad():out=call()
   except Exception as e:
    if native:
     after=collector.capture("after-forward-refusal")
     assert before["raw"]==after["raw"]and before["record"]["pointer"]==after["record"]["pointer"],"forward refusal preserves complete Owner bytes and pointer"
     r["forward_refusal_atomic"]=True
    obs["forward"]={"kind":"raise","error":error(e)}
    obs["root_after"]=observe(root);obs["base_after"]=observe(base);obs["input_after"]=observe(inp)
    r["outcome"]={"kind":"observed","observation":obs}
   else:
    owned.append(out);obs["forward"]={"kind":"return","same_object":out is inp}
    if native:collector.capture("after-forward")
    obs["root_after"]=observe(root);obs["base_after"]=observe(base);obs["input_after"]=observe(inp)
    obs["events"]=[]
    scenario=c.get("scenario","ordinary")
    if scenario=="twice_inplace":
     again=call();owned.append(again);obs["events"].append({"stage":"second-forward","same_object":again is inp,"input":observe(inp),"base":observe(base)})
     if native:collector.capture("after-second-forward")
    if scenario=="output_mutated":
     with ht.no_grad():out.add_(1.0)
     obs["events"].append({"stage":"output-mutated","input":observe(inp),"base":observe(base)})
     if native:collector.capture("after-output-mutation")
    if c["mode"]=="nonleaf":
     if not retain_before:out.retain_grad()
     target=external if external is not None else out
     seed=tensor(bytes.fromhex(c["seed_raw"]),list(target.shape),False,session,c["dtype"]);owned.append(seed)
     repeats=(True,False)if scenario in("ordinary","retained_second")else(False,False)if scenario=="freed_second"else(False,)
     for index,retain in enumerate(repeats):
      stage="backward-"+str(index)
      try:
       target.backward(seed,retain_graph=retain);event={"stage":stage,"kind":"return"}
      except Exception as e:event={"stage":stage,"kind":"raise","error":error(e)}
      if native:collector.capture(stage)
      event["root_grad"]=grad(root,owned);event["input_grad"]=grad(inp,owned);event["input"]=observe(inp);event["root"]=observe(root);obs["events"].append(event)
    else:obs["root_grad"]=grad(root,owned)
    r["outcome"]={"kind":"observed","observation":obs}
   r["warnings"]=[{"category":type(w.message).__name__,"message":str(w.message)}for w in captured]
 except Exception as e:
  r["outcome"]={"kind":"raise","stage":stage,"error":error(e),"partial_observation":obs};r["exception_traceback"]=traceback.format_exc()
  if "captured"in locals():r["warnings"]=[{"category":type(w.message).__name__,"message":str(w.message)}for w in captured]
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
 rows.append(r);(case/"RESULT.json").write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
report={"primary_functional_source":inspect.getsource(ht.nn.functional.hardswish)if not native else None,"primary_module_source":inspect.getsource(ht.nn.Hardswish)if not native else None,"schema":"heptatorch.hardswish-inplace.fixed208.r46.v1","backend":a.backend,"python":sys.version,"torch_version":getattr(ht,"__version__",None),"torch_git":getattr(getattr(ht,"version",None),"git_version",None),"torch_build":ht.__config__.show()if not native else None,"torch_cpu":ht.backends.cpu.get_cpu_capability()if not native else None,"threads":ht.get_num_threads()if not native else None,"cases":rows,"observed":sum(r["status"]=="PASS_OBSERVATION"for r in rows),"native_sessions":sum("replay"in r for r in rows),"native_imported_oracle_modules":[name for name in sys.modules if native and(name=="torch"or name.startswith("torch.")or name=="numpy"or name.startswith("numpy."))]}
assert not report["native_imported_oracle_modules"]
report["immutable_installation"]=INSTALLATION.finish(installation_state,ht)if not native else None
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(raw);print(json.dumps({"cases":len(rows),"observed":report["observed"],"native_sessions":report["native_sessions"],"report":pin(raw)},sort_keys=True));sys.exit(0 if report["observed"]==len(rows)else 1)
