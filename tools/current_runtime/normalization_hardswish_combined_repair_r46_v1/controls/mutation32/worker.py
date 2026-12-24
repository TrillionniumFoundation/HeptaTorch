import argparse,hashlib,json,math,os,pathlib,struct,sys,traceback,types
ap=argparse.ArgumentParser()
for k in ("backend","plan","output","client","native","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();P=json.loads(pathlib.Path(a.plan).read_bytes());O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);native=a.backend=="native"
if native:
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(P["owner"]["path"]);b=op.read_bytes();assert len(b)==P["owner"]["bytes"] and hashlib.sha256(b).hexdigest()==P["owner"]["sha256"]
 OWNER=types.ModuleType("tensor_normalization_owner");OWNER.__file__=str(op);exec(compile(b,str(op),"exec",dont_inherit=True,optimize=0),OWNER.__dict__)
else:
 import torch as ht
 assert ht.version.git_version==P["torch_git"];ht.set_num_threads(1);assert not os.environ.get("ATEN_CPU_CAPABILITY")
def err(e):return {"type":type(e).__name__,"message":str(e)}
def observe(t):
 if t is None:return None
 b=t._values()[1] if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 node=t.grad_fn
 return dict(raw=b.hex(),shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=str(t.dtype),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=t._version,grad_fn=None if node is None else node.name())
def literal(raw,shape,dtype,requires,session):
 if native:return session.from_bytes(raw,shape,dtype=dtype,requires_grad=requires)
 if raw:return ht.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape).requires_grad_(requires)
 return ht.empty(shape,dtype=dtype,requires_grad=requires)
def replay(case):
 src=case/"native";dst=case/"replay";raw=(src/"requests.frames.bin").read_bytes();at=0;frames=0
 with OWNER.replay_type(ht.NativeSession)(a.native,expected_sha256=a.expected,trace_directory=dst,timeout=10) as session:
  while at<len(raw):
   magic,n=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01" and at+16+n<=len(raw)
   body=raw[at+16:at+16+n];at+=16+n
   try:session.exchange(body)
   except ht.NativeError:pass
   frames+=1
 for name in ("requests.frames.bin","responses.frames.bin"):assert (src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=frames,owner_reads=r["reads"],all_wire_bytes_equal=True)
rows=[]
for c in P["cases"]:
 case=O/c["id"];case.mkdir();r={"id":c["id"],"status":"PASS_OBSERVATION"};s=collector=None;owned=[];stage="input"
 try:
  if native:s=ht.TensorSession(a.native,expected_sha256=a.expected,trace_directory=case/"native",timeout=10)
  dtype=getattr(ht,c["input_dtype"]);target=getattr(ht,c["output_dtype"])
  x=literal(bytes.fromhex(c["input_raw"]),c["shape"],dtype,True,s);owned.append(x)
  if native:collector=OWNER.Collector(s.native,case/"native"/"owners");collector.bind_root(x._handle)
  w=literal(bytes.fromhex(c["weight_raw"]),[c["shape"][-1]],dtype,True,s);owned.append(w)
  b=literal(bytes.fromhex(c["bias_raw"]),[c["shape"][-1]],dtype,True,s);owned.append(b)
  ob={"initial":{"input":observe(x),"weight":observe(w),"bias":observe(b)}};stage="layernorm"
  z=ht.nn.functional.layer_norm(x,[c["shape"][-1]],w,b,eps=c["eps"]);owned.append(z);ob["layernorm_output"]=observe(z)
  stage="hardswish";same=ht.nn.functional.hardswish(z,inplace=True);ob["inplace_same_object"]=same is z
  stage="normalization";y=getattr(ht.nn.functional,c["operation"])(z,dim=-1,dtype=target);owned.append(y)
  tensors={"input":x,"weight":w,"bias":b,"activation":z,"output":y}
  ob["before"]={name:observe(t)for name,t in tensors.items()}
  if native:collector.capture("after-chain")
  stage="mutation"
  with ht.no_grad():changed=tensors[c["mutation"]].fill_(c["fill_value"])
  ob["mutation_same_object"]=changed is tensors[c["mutation"]];ob["after_mutation"]={name:observe(t)for name,t in tensors.items()}
  if native:collector.capture("after-mutation")
  stage="backward";seed=literal(bytes.fromhex(c["seed_raw"]),c["shape"],target,False,s);owned.append(seed)
  try:y.backward(seed);ob["backward_error"]=None
  except Exception as e:ob["backward_error"]=err(e)
  ob["gradients"]={}
  for name,t in (("input",x),("weight",w),("bias",b)):
   g=t.grad
   if g is not None:owned.append(g)
   ob["gradients"][name]=observe(g)
  ob["after_backward"]={name:observe(t)for name,t in tensors.items()}
  if native:collector.capture("after-backward")
  r["observation"]=ob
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
report=dict(schema="heptatorch.normalization-hardswish-mutation32.observations.r46.v1",backend=a.backend,python=sys.version,torch_git=None if native else ht.version.git_version,cpu=None if native else ht.backends.cpu.get_cpu_capability(),cases=rows,observed=sum(r["status"]=="PASS_OBSERVATION"for r in rows),native_imported_oracle_modules=foreign)
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"observed":report["observed"],"cases":len(rows),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}))
sys.exit(0 if report["observed"]==len(rows)else 1)
