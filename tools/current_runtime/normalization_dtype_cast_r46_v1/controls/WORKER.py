import argparse,hashlib,json,os,pathlib,struct,sys,traceback,types,warnings
ap=argparse.ArgumentParser()
for k in ("backend","plan","output","client","native","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();P=json.loads(pathlib.Path(a.plan).read_bytes());O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);native=a.backend=="native"
if native:
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(P["owner"]["path"]);b=op.read_bytes();assert len(b)==P["owner"]["bytes"] and hashlib.sha256(b).hexdigest()==P["owner"]["sha256"]
 OWNER=types.ModuleType("normalization_cast_owner");OWNER.__file__=str(op);exec(compile(b,str(op),"exec",dont_inherit=True,optimize=0),OWNER.__dict__)
else:
 import torch as ht
 assert ht.version.git_version==P["torch_git"]
 ht.set_num_threads(1);assert not os.environ.get("ATEN_CPU_CAPABILITY")
def err(e):return {"type":type(e).__name__,"message":str(e)}
def observe(t):
 if t is None:return None
 raw=t._values()[1] if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 bits=32 if t.dtype is ht.float32 else 64
 node=t.grad_fn
 return dict(words=list(struct.unpack("<%d%s"%(len(raw)//(bits//8),"I"if bits==32 else"Q"),raw)),bits=bits,shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=str(t.dtype),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=t._version,grad_fn=None if node is None else node.name(),grad_fn_identity_stable=node is t.grad_fn,retains_grad=bool(t.retains_grad))
def tensor(raw,shape,dtype,requires,session):
 if native:return session.from_bytes(raw,shape,dtype=dtype,requires_grad=requires)
 t=ht.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape)if raw else ht.empty(shape,dtype=dtype)
 return t.requires_grad_(requires)
def gradient(t,owned):
 g=t.grad
 if g is not None:owned.append(g)
 return observe(g)
def replay(case):
 src=case/"native";dst=case/"replay";raw=(src/"requests.frames.bin").read_bytes();at=0;frames=0
 with OWNER.replay_type(ht.NativeSession)(a.native,expected_sha256=a.expected,trace_directory=dst,timeout=10)as session:
  while at<len(raw):
   magic,n=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01"and at+16+n<=len(raw)
   body=raw[at+16:at+16+n];at+=16+n
   try:session.exchange(body)
   except ht.NativeError:pass
   frames+=1
 for n in("requests.frames.bin","responses.frames.bin"):assert(src/n).read_bytes()==(dst/n).read_bytes()
 report=json.loads((dst/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return dict(frames=frames,owner_reads=report["reads"],all_wire_bytes_equal=True)
rows=[]
for c in P["cases"]:
 case=O/c["id"];case.mkdir();r={"id":c["id"],"status":"PASS_OBSERVATION"};s=collector=None;owned=[];stage="input"
 try:
  with warnings.catch_warnings(record=True)as captured:
   warnings.simplefilter("always")
   if native:s=ht.TensorSession(a.native,expected_sha256=a.expected,trace_directory=case/"native",timeout=10)
   sd=getattr(ht,c["source_dtype"]);dd=getattr(ht,c["destination_dtype"])
   root=tensor(bytes.fromhex(c["raw"]),c["root_shape"],sd,c["mode"]!="plain",s);owned.append(root);inp=root
   if native:collector=OWNER.Collector(s.native,case/"native"/"owners");collector.bind_root(root._handle)
   if c.get("transpose") is not None:
    inp=root.transpose(*c["transpose"]);owned.append(inp)
    if inp.requires_grad:inp.retain_grad()
   obs={"root_before":observe(root),"input_before":observe(inp)};stage="forward"
   kw={"dim":c["dim"]}
   if not c.get("omit_dtype"):kw["dtype"]=dd
   try:
    with ht.no_grad()if c["mode"]=="no_grad"else ht.enable_grad():out=getattr(ht.nn.functional,c["operation"])(inp,**kw)
    owned.append(out);obs["forward"]={"kind":"return","output":observe(out)}
   except Exception as e:out=None;obs["forward"]={"kind":"raise","error":err(e)}
   obs["root_after_forward"]=observe(root);obs["input_after_forward"]=observe(inp)
   if native:collector.capture("after-forward")
   if out is not None and c["mode"]=="tracked":
    out.retain_grad();obs["retained_output"]=observe(out)
    seed=tensor(bytes.fromhex(c["seed"]),c["output_shape"],dd,False,s);owned.append(seed)
    scenario=c.get("scenario","ordinary")
    if scenario in("input_mutation","output_mutation","output_alias_mutation"):
     stage="mutation";target=root if scenario=="input_mutation"else out
     if scenario=="output_alias_mutation":target=out.detach();owned.append(target)
     try:
      with ht.no_grad():target.fill_(2)
      obs["mutation"]={"kind":"return"}
     except Exception as e:obs["mutation"]={"kind":"raise","error":err(e)}
     obs["root_after_mutation"]=observe(root);obs["output_after_mutation"]=observe(out)
     if native:collector.capture("after-mutation")
    obs["backwards"]=[]
    retains=(True,False)if scenario=="ordinary"else((False,False)if scenario=="freed_second_backward"else(False,))
    for i,retain in enumerate(retains):
     stage="backward-"+str(i)
     try:out.backward(seed,retain_graph=retain);outcome={"kind":"return"}
     except Exception as e:outcome={"kind":"raise","error":err(e)}
     obs["backwards"].append({"outcome":outcome,"root_gradient":gradient(root,owned),"input_gradient":gradient(inp,owned),"output_gradient":gradient(out,owned),"root":observe(root),"output":observe(out)})
     if native:collector.capture(stage)
   else:
    obs["root_gradient"]=gradient(root,owned)
   r["observation"]=obs
   r["warnings"]=[{"category":type(w.message).__name__,"message":str(w.message)}for w in captured]
 except Exception as e:r.update(status="FAIL_OBSERVATION",stage=stage,error=err(e),traceback=traceback.format_exc())
 finally:
  if s is not None:
   try:
    for t in reversed(owned):
     if not t._released:t.release()
    r["audit"]=s.audit();r["owner"]=collector.finish_after_release()if collector else None
   except Exception as e:r.update(status="FAIL_OBSERVATION",cleanup_error=err(e),cleanup_traceback=traceback.format_exc())
   finally:
    try:s.close()
    except Exception as e:r.update(status="FAIL_OBSERVATION",close_error=err(e))
 if s is not None:
  try:r["replay"]=replay(case)
  except Exception as e:r.update(status="FAIL_OBSERVATION",replay_error=err(e),replay_traceback=traceback.format_exc())
 rows.append(r);(case/"RESULT.json").write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
foreign=[n for n in sys.modules if native and(n=="torch"or n.startswith("torch.")or n=="numpy"or n.startswith("numpy."))];assert not foreign
report=dict(backend=a.backend,python=sys.version,torch_git=None if native else ht.version.git_version,cpu=None if native else ht.backends.cpu.get_cpu_capability(),torch_build=None if native else ht.__config__.show(),cases=rows,observed=sum(r["status"]=="PASS_OBSERVATION"for r in rows),native_imported_oracle_modules=foreign)
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"observed":report["observed"],"cases":len(rows),"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}))
sys.exit(0 if report["observed"]==len(rows)else 1)
