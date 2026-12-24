import argparse,contextlib,hashlib,json,math,os,pathlib,stat,struct,sys,traceback,warnings
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("backend","plan","output"):ap.add_argument("--"+n,required=True)
ap.add_argument("--native");ap.add_argument("--client14");a=ap.parse_args()
P=json.loads(pathlib.Path(a.plan).read_bytes());O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);N=a.backend=="native"
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def bind(p):
 p=pathlib.Path(p).resolve();s=p.stat();ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and ph=={k:str(getattr(p.stat(),k))for k in F};row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row
def put(p,x):
 b=enc(x)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
if N:
 sys.path.insert(0,a.client14);import heptatorch as L
 from heptatorch._native import NativeError,NativeSession
 import types
 _helpers=pathlib.Path(__file__).with_name("helpers")
 owner_observer=types.ModuleType("layernorm_original_owner_observer");owner_observer.__file__=str(_helpers/"owner_observer.py")
 exec(compile((_helpers/"owner_observer.py").read_bytes(),owner_observer.__file__,"exec"),owner_observer.__dict__)
 def require(value,message):
  if not value:raise ValueError(message)
 exec(compile((_helpers/"replay.py").read_bytes(),str(_helpers/"replay.py"),"exec"),globals())
 oracle_info=None
else:
 import torch as L
 import torch.nn.modules.normalization as torch_normalization
 import torch.nn.functional as torch_functional
 import torch.testing._comparison as torch_comparison
 L.set_num_threads(1);L.set_num_interop_threads(1)
 for p in(L.__file__,L._C.__file__,L.version.__file__,torch_normalization.__file__,torch_functional.__file__,torch_comparison.__file__,pathlib.Path(L.__file__).parent/"lib/libtorch_cpu.so",pathlib.Path(L.__file__).parent/"lib/libc10.so"):bind(p)
 tolerances={n:dict(zip(("rtol","atol"),torch_comparison.default_tolerances(getattr(L,n),getattr(L,n))))for n in("float32","float64")}
 oracle_info=dict(version=L.__version__,cpu_capability=L.backends.cpu.get_cpu_capability(),threads=L.get_num_threads(),interop_threads=L.get_num_interop_threads(),build_config=L.__config__.show(),default_tolerances=tolerances)
def finite_json(v):
 if isinstance(v,float):
  if math.isnan(v):return{"special":"nan"}
  if math.isinf(v):return{"special":"+inf"if v>0 else"-inf"}
 if isinstance(v,list):return[finite_json(x)for x in v]
 return v
def eps_value(v):return float(v)if isinstance(v,str)else v
def dtype_name(t):
 if t.dtype==L.float32:return"float32"
 if t.dtype==L.float64:return"float64"
 raise AssertionError("unexpected tested dtype")
def raw(t):
 if N:return t.to_bytes().hex()
 return bytes(t.detach().contiguous().reshape(-1).view(L.uint8).tolist()).hex()
def snap(t,gradient=True):
 if t is None:return None
 fn=t.grad_fn;g=t.grad if gradient else None
 r=dict(shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=dtype_name(t),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=int(t._version),grad_fn=None if fn is None else dict(type=type(fn).__name__,name=fn.name(),held_identity=fn is t.grad_fn),values=finite_json(t.tolist()if N else t.detach().tolist()),raw_hex=raw(t))
 if gradient:r["gradient"]=snap(g,False)
 return r
rows=[]
for case in P["cases"]:
 D=O/case["id"];D.mkdir();row=dict(id=case["id"],spec=case,complete=False);s=None;ledger={};audits=[];stage="session";collector=None;initial_owner=None
 try:
  if N:
   s=L.TensorSession(a.native,expected_sha256=P["native"]["sha256"],trace_directory=D/"native",timeout=10);original=s._wrap
   def tracked(row,*,rankn=False):
    t=original(row,rankn=rankn);ledger.setdefault(t._handle,t)
    if collector is not None and collector.root is None:collector.bind_root(t._handle)
    return t
   s._wrap=tracked;audits.append(s.audit())
   collector=owner_observer.Collector(s.native,D/"native"/"owners");initial_owner=collector.capture("session-created")
  def capture():
   if N:
    for h,t in list(s._tensors.items()):ledger.setdefault(h,t)
  def tensor(values,shape,requires=False,dtype=None):
   dt=getattr(L,case["dtype"])if dtype is None else dtype
   if N:
    bits=struct.pack("<"+("f"if dt==L.float32 else"d")*len(values),*values);return s.from_bytes(bits,shape,dtype=dt,requires_grad=requires)
   return L.tensor(values,dtype=dt).reshape(shape).detach().requires_grad_(requires)
  def fixture(shape,requires=False,pattern="mixed",dtype=None):
   count=math.prod(shape);values=[0.25 if pattern=="constant"else((i*7)%17-8)/8 for i in range(count)];return tensor(values,shape,requires,dtype)
  def audit():
   if N:
    capture();audits.append(s.audit());collector.capture("audit-%04d"%len(audits))
  def make_module(norm,**extra):
   kw=dict(device="cpu",dtype=getattr(L,case["dtype"]),**extra)
   if N:kw["session"]=s
   m=L.nn.LayerNorm(norm,**kw);capture();return m
  def module_state(m):
   if m is None:return None
   state=m.state_dict();capture()
   return dict(repr=repr(m),extra_repr=m.extra_repr(),normalized_shape=list(m.normalized_shape),eps=finite_json(m.eps),elementwise_affine=m.elementwise_affine,training=m.training,parameter_names=[n for n,_ in m.named_parameters()],buffer_names=[n for n,_ in m.named_buffers()],state_keys=list(state),state={n:snap(t,False)for n,t in state.items()},weight=snap(m.weight),bias=snap(m.bias))
  family=case["family"];semantic={};row["semantic"]=semantic
  if family=="constructor":
   stage="constructor";m=make_module(case["normalized_shape"]);semantic["module"]=module_state(m);row.update(outcome="return",complete=True);audit()
  else:
   stage="input";shape=case["shape"];x=fixture(shape,case["requires_grad"],case.get("pattern","mixed"))
   if case.get("layout")=="transpose":
    x=fixture([shape[1],shape[0]],False,case["pattern"]).transpose(0,1).detach().requires_grad_(case["requires_grad"])
   norm=list(case["normalized_shape"]);eps=eps_value(case.get("eps",1e-5));m=None;weight=bias=None
   stage="constructor"
   if family=="invalid"and case["invalid"]in("weight_mismatch","bias_mismatch"):
    weight=fixture([2]if case["invalid"]=="weight_mismatch"else norm,True);bias=fixture([2]if case["invalid"]=="bias_mismatch"else norm,True)
   elif family=="functional":
    if case["weight"]:weight=tensor([1+(i%5-2)/8 for i in range(math.prod(norm))],norm,case["weight_requires_grad"])
    if case["bias"]:bias=tensor([(i%3-1)/8 for i in range(math.prod(norm))],norm,case["bias_requires_grad"])
   else:
    if family=="invalid":
     bad=case["invalid"]
     if bad=="empty_normalized":norm=[]
     elif bad=="trailing_mismatch":norm=[2]
     elif bad=="rank_mismatch":norm=[2,2,3]
    kw=dict(eps=eps,elementwise_affine=case.get("elementwise_affine",True),bias=case.get("bias",True))
    if family=="invalid"and case["invalid"]=="dtype_mismatch":
     kw["dtype"]=L.float64 if case["dtype"]=="float32"else L.float32
     kw["device"]="cpu"
     if N:kw["session"]=s
     m=L.nn.LayerNorm(norm,**kw);capture()
    else:m=make_module(norm,**kw)
    semantic["initial_module"]=module_state(m)
    weight,bias=m.weight,m.bias
    if family!="invalid":
     with L.no_grad():
      if weight is not None:weight.copy_(tensor([1+(i%5-2)/8 for i in range(math.prod(norm))],norm,False,weight.dtype))
      if bias is not None:bias.copy_(tensor([(i%3-1)/8 for i in range(math.prod(norm))],norm,False,bias.dtype))
   capture();semantic["before"]=dict(input=snap(x),weight=snap(weight),bias=snap(bias),module=module_state(m));audit()
   if family=="reset":
    stage="reset_parameters"
    with L.no_grad():
     m.weight.add_(0.125);m.bias.add_(0.125)
    semantic["mutated_module"]=module_state(m);m.reset_parameters();semantic["reset_module"]=module_state(m);audit()
   else:
    stage="forward"
    with L.no_grad()if family=="no_grad"else contextlib.nullcontext():
     y=L.nn.functional.layer_norm(x,norm,weight,bias,eps)if m is None else m(x)
    if y.requires_grad:y.retain_grad()
    capture();semantic["after_forward"]=dict(output=snap(y),input=snap(x),weight=snap(weight),bias=snap(bias));audit()
    if family=="saved":
     stage="saved_setup";loss=y.square().sum();loss.retain_grad();seed=tensor([((i*5)%13-6)/16 for i in range(math.prod(shape))],shape)
     mutation=case["mutation"];semantic["saved_before"]=dict(output=snap(y),loss=snap(loss),input=snap(x),weight=snap(weight),bias=snap(bias))
     if mutation=="freed":
      loss.backward();semantic["after_first_backward"]=dict(output=snap(y),loss=snap(loss),input=snap(x),weight=snap(weight),bias=snap(bias))
     else:
      target={"input":x,"weight":weight,"bias":bias}[mutation]
      with L.no_grad():target.add_(0.125)
     semantic["before_checked_backward"]=dict(output=snap(y),loss=snap(loss),input=snap(x),weight=snap(weight),bias=snap(bias));stage="checked_backward"
     try:loss.backward();semantic["checked_backward"]=dict(outcome="return")
     except RuntimeError as e:semantic["checked_backward"]=dict(outcome="raise",type=type(e).__name__,message=str(e))
     semantic["after_checked_backward"]=dict(output=snap(y),loss=snap(loss),input=snap(x),weight=snap(weight),bias=snap(bias));audit()
    elif y.requires_grad:
     stage="backward";seed=tensor([((i*5)%13-6)/16 for i in range(math.prod(shape))],shape);y.backward(seed);capture()
     semantic["after_backward"]=dict(output=snap(y),input=snap(x),weight=snap(weight),bias=snap(bias));audit()
   row.update(outcome="return",complete=True)
 except BaseException as e:
  row.update(outcome="raise",complete=True,error=dict(type=type(e).__name__,message=str(e),stage=stage))
  if N:
   try:capture();audits.append(s.audit());collector.capture("case-error")
   except BaseException as ae:row["error_audit"]=dict(type=type(ae).__name__,message=str(ae))
 finally:
  if N and s is not None:
   try:
    capture();releases=[]
    for handle,t in reversed(list(ledger.items())):
     already=t._released
     if not already:t.release()
     releases.append(dict(handle=handle,already_released=already))
    audits.append(s.audit());revoked=[]
    for handle in sorted(ledger):
     try:s.native.command(96,handle,4)
     except NativeError as e:assert e.status==1;revoked.append(dict(handle=handle,status=1))
     else:raise AssertionError("public tensor handle remains live after cleanup")
    row["lifetime"]=dict(audits=audits,releases=releases,revoked=revoked,all_handles_revoked=True)
   except BaseException as e:row["lifetime_error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   try:
    if collector.root is not None:row["owner"]=collector.finish_after_release()
    else:
     require(not ledger and case["family"]=="constructor","zero-root exception only for the six original constructor refusals")
     terminal_owner=collector.capture("constructor-refusal-cleanup")
     require(initial_owner["raw"]==terminal_owner["raw"]and initial_owner["record"]["pointer"]==terminal_owner["record"]["pointer"],"constructor refusal preserves every owner byte and pointer")
     index=owner_observer.put_json(collector.directory/"index.json",collector.records)
     row["owner"]=dict(full_owner_reads=len(collector.records),no_tensor_ever_created=True,full_owner_bytes_and_pointer_unchanged=True,all_eight_tables_checked=True,index=index)
     owner_observer.put_json(collector.directory/"SUMMARY.json",row["owner"])
   except BaseException as e:
    row["owner_error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    if collector is not None and not(collector.directory/"index.json").exists():owner_observer.put_json(collector.directory/"index.json",collector.records)
   s.close();row["transport"]=json.loads((D/"native/transport.json").read_bytes())
   try:
    replay_frames=replay(a.native,P["native"]["sha256"],D/"replay",D/"native",owner_observer.replay_type(NativeSession),NativeError)
    replay_owner=json.loads((D/"replay/full-owner-replay.json").read_bytes());require(replay_owner["status"]=="PASS"and replay_owner["reads"]==replay_owner["expected_reads"],"all captured owner states replayed")
    row["fresh_replay"]=dict(frames=replay_frames,complete_request_and_response_bytes_equal=True,owner=replay_owner)
   except BaseException as e:row["fresh_replay_error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())

 rows.append(row);put(D/"REPORT.json",row)
if N:assert not any(n=="torch"or n.startswith("torch.")for n in sys.modules)
for p in list(watch):bind(p)
assert len(rows)==180 and [x["id"]for x in rows]==[x["id"]for x in P["cases"]]and all(x["complete"]for x in rows)
report=dict(schema="heptatorch.layernorm.normal-api.actual-population.r46.v1",status="COMPLETE_POPULATION_CAPTURED",backend=a.backend,module=L.__file__,cases=rows,case_count=len(rows),return_count=sum(x["outcome"]=="return"for x in rows),raise_count=sum(x["outcome"]=="raise"for x in rows),oracle=oracle_info,oracle_inputs=watch,all_oracle_input_bytes_and9_stable=True)
put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],backend=a.backend,cases=180,returns=report["return_count"],raises=report["raise_count"]),sort_keys=True),flush=True)
