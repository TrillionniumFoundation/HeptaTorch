import argparse,contextlib,hashlib,importlib.util,json,os,struct,sys,traceback,warnings,zlib
from pathlib import Path
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--backend",choices=("native","torch"),required=True);ap.add_argument("--client");ap.add_argument("--binary");ap.add_argument("--binary-sha");ap.add_argument("--observer");ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();O=a.output;O.mkdir(parents=True,exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def js(p,v):return put(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def flatten(v):
 if isinstance(v,(list,tuple)):
  for x in v:yield from flatten(x)
 else:yield v
if a.backend=="native":
 sys.path.insert(0,str(Path(a.client).resolve()));import heptatorch as T
 from heptatorch import _functional as F
 raw=Path(a.observer).read_bytes();assert hashlib.sha256(raw).hexdigest()=="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
 spec=importlib.util.spec_from_file_location("merge_owner_reader",a.observer);own=importlib.util.module_from_spec(spec);spec.loader.exec_module(own)
 class Reader(own.OwnerSession):
  def __init__(self,native):self.pid=native._process.pid;self.process=native._process;self.base=None
  def poll(self):return self.process.poll()
else:
 import torch as T
 import torch.nn.functional as F
 T.set_num_threads(1)
def metadata(x):
 vals=x.tolist();flat=list(flatten(vals));dtype=str(x.dtype)
 fmt={"torch.float32":"f","torch.float64":"d","torch.int64":"q","torch.bool":"?"}[dtype]
 return {"shape":list(x.shape),"stride":list(x.stride()),"values":vals,"logical_bytes_hex":struct.pack("<"+fmt*len(flat),*flat).hex(),"dtype":dtype,"requires_grad":bool(x.requires_grad),"is_leaf":bool(x.is_leaf),"version":int(x._version)}
results=[]
for plan in json.loads(a.plan.read_text()):
 name=plan["id"];D=O/name;D.mkdir();records={"id":name,"family":plan["family"],"backend":a.backend};retained=[];owner_checks=[];native_session=None
 cm=T.TensorSession(a.binary,expected_sha256=a.binary_sha,trace_directory=D/"wire")if a.backend=="native"else contextlib.nullcontext(None)
 try:
  with warnings.catch_warnings(record=True)as captured,cm as session:
   native_session=session;dtype=getattr(T,plan.get("dtype","float32")if plan.get("dtype")!="mixed"else"float32")
   def tensor(values,dt=None,grad=False):
    x=(session.tensor(values,dtype=dt or dtype,requires_grad=grad)if session else T.tensor(values,dtype=dt or dtype,requires_grad=grad));retained.append(x);return x
   def keep(x):retained.append(x);return x
   family=plan["family"]
   if family=="partition":
    kind=plan["kind"];values=[[1,2,3,4,5,6],[7,8,9,10,11,12]]if kind!="empty_chunk"else[[],[]]
    if plan["dtype"]=="bool":values=[[bool(v%2)for v in row]for row in values]
    grad=plan["dtype"]in("float32","float64")and kind!="empty_chunk";base=tensor(values,grad=grad);x=keep(base.transpose(0,1))if kind=="transpose_chunk"else base
    if kind=="split_size":ys=x.split(4,dim=1)
    elif kind=="split_sections":ys=T.split(x,[2,0,4],dim=-1)
    elif kind=="decreasing_indices":ys=x.tensor_split([4,1,-1,20],dim=1)
    elif kind=="empty_chunk":ys=T.chunk(x,3,dim=1)
    elif kind=="transpose_chunk":ys=x.chunk(4,dim=0)
    else:raise AssertionError(kind)
    retained.extend(ys);records["outputs"]=[metadata(y)for y in ys]
    if grad:
     total=None
     for y in ys:
      term=keep(y.sum());total=term if total is None else keep(total+term)
     total.backward();g=base.grad;retained.append(g);records["gradient"]=metadata(g)
   elif family=="l1":
    kind=plan["kind"];base=tensor([[1.25,-2.0,4.0],[0.5,3.0,-1.0]],grad=True)
    target=base if kind=="self"else tensor([[0.25,-1.0,2.0]]if kind=="broadcast"else[[0.25,-1.0,2.0],[1.5,1.0,-1.0]],grad=True)
    kwargs={"reduction":plan["reduction"]}
    if kind=="weighted":kwargs["weight"]=tensor([[1.0,2.0,0.5],[1.0,0.25,2.0]])
    y=keep(F.l1_loss(base,target,**kwargs));records["output"]=metadata(y)
    loss=keep(y.sum())if plan["reduction"]=="none"else y;loss.backward()
    g=base.grad;retained.append(g);records["gradient"]=metadata(g)
    if target is not base:
     g=target.grad;retained.append(g);records["target_gradient"]=metadata(g)
   elif family=="alpha":
    x=tensor([[1.0,-2.0,3.0],[4.0,-5.0,6.0]],grad=True);other=tensor([0.25,0.5,-1.0],grad=True);method=getattr(x,plan["operation"]);y=keep(method(other,alpha=0.125));records["output"]=metadata(y);loss=keep(y.sum());loss.backward()
    gx=x.grad;gy=other.grad;retained.extend((gx,gy));records["gradients"]=[metadata(gx),metadata(gy)]
   elif family=="layout":
    x=tensor([[1.,2.,3.],[4.,5.,6.]],grad=True);v=keep(x.transpose(0,1))
    y=keep(v.clone(memory_format=getattr(T,plan["format"])));records["output"]=metadata(y);records["contiguous"]=y.is_contiguous();loss=keep(y.sum());loss.backward();g=x.grad;retained.append(g);records["gradient"]=metadata(g)
   elif family=="grad_mode":
    x=tensor([1.0,2.0,3.0],grad=True)
    with T.no_grad():y=keep(x+2.0);records["disabled"]=metadata(y);records["disabled_flag"]=T.is_grad_enabled()
    z=keep(x*2.0);records["enabled"]=metadata(z);records["enabled_flag"]=T.is_grad_enabled();loss=keep(z.sum());loss.backward();g=x.grad;retained.append(g);records["gradient"]=metadata(g)
   elif family=="grad_mode_matrix":
    layout=plan["layout"]
    values={"scalar":2.5,"vector":[1.0,-2.0,3.5],"broadcast":[[1.,2.,3.],[4.,5.,6.]],"transpose":[[1.,2.,3.],[4.,5.,6.]],"rank3":[[[1.,2.],[3.,4.]],[[5.,6.],[7.,8.]]],"rank4":[[[[1.,2.],[3.,4.]]],[[[5.,6.],[7.,8.]]]],"empty":[[],[]],"large":[float(i%7)-3.0 for i in range(257)],"offset":[[1.,2.,3.,4.],[5.,6.,7.,8.]]}[layout]
    base=tensor(values,grad=plan["left_grad"]);left=base
    if layout=="transpose":left=keep(base.transpose(0,1))
    if layout=="offset":left=keep(base.narrow(1,1,2))
    if plan.get("computed"):left=keep(left*1.25)
    right=left if plan.get("self")else tensor([2.,3.,4.]if layout=="broadcast"else 2.,grad=plan["right_grad"])
    records["inputs_before"]=[metadata(left),metadata(right)]
    records["input_gradfn_before"]=[left.grad_fn is None,right.grad_fn is None]
    operation=plan["operation"]
    with T.no_grad():
     y=keep(getattr(left,operation)(right));records["disabled"]=metadata(y);records["disabled_gradfn_none"]=y.grad_fn is None;records["inside_mode"]=T.is_grad_enabled()
     with T.no_grad():records["nested_disabled_mode"]=T.is_grad_enabled()
     records["after_nested_mode"]=T.is_grad_enabled()
     factory=tensor([7.,8.],grad=True);records["factory_exception"]=metadata(factory)
     with T.enable_grad():
      auxiliary=tensor([1.,2.,3.],grad=True);enabled=keep(auxiliary*2.);records["nested_enabled"]=metadata(enabled);records["nested_enabled_mode"]=T.is_grad_enabled()
     records["restored_disabled_mode"]=T.is_grad_enabled()
    records["outside_mode"]=T.is_grad_enabled();records["inputs_after"]=[metadata(left),metadata(right)];records["input_gradfn_after"]=[left.grad_fn is None,right.grad_fn is None]
    records["base_gradient_absent"]=base.grad is None
    loss=keep(y.sum())
    try:loss.backward();records["disabled_backward_error"]=None
    except BaseException as error:records["disabled_backward_error"]={"type":type(error).__name__,"message":str(error)}
    enabled_loss=keep(enabled.sum());enabled_loss.backward();g=auxiliary.grad;retained.append(g);records["enabled_gradient"]=metadata(g)
    records["final_mode"]=T.is_grad_enabled()
   elif family=="gradfn_binary":
    left=tensor([[1.0,-2.0,3.5],[4.0,5.0,-6.0]],grad=plan["left_grad"])
    right=tensor([2.0,4.0,8.0]if plan["broadcast"]else[[2.0,4.0,8.0],[2.0,4.0,8.0]],grad=plan["right_grad"])
    y=keep(getattr(left,plan["operation"])(right));records["output"]=metadata(y)
    first=y.grad_fn;second=y.grad_fn
    records["name"]=first.name()if first is not None else None;records["type"]=type(first).__name__ if first is not None else None;records["held_identity"]=first is second
    if first is not None:
     try:first._identity=(0,0,0);records["immutable_error"]=None
     except BaseException as error:records["immutable_error"]=type(error).__name__
    else:records["immutable_error"]=None
    records["identity_after_other_read"]=first is y.grad_fn
    if plan["left_grad"]or plan["right_grad"]:
     loss=keep(y.sum());loss.backward(retain_graph=True);records["left_gradient"]=metadata(left.grad)if plan["left_grad"]else None;records["right_gradient"]=metadata(right.grad)if plan["right_grad"]else None
     records["name_after_backward"]=first.name();records["held_identity_after_backward"]=first is y.grad_fn
   elif family=="sgd":
    types=[T.float32,T.float64]if plan["dtype"]=="mixed"else[dtype];params=[tensor([1.25,-2.0,4.0],dt=t,grad=True)for t in types];groups=[{"params":[p],"lr":0.1+2.0**-40 if p.dtype is T.float64 else 0.125}for p in params];opt=T.optim.SGD(groups,lr=0.125);records["steps"]=[];cached=[]
    for p in params:
     seed=tensor([0.25,-2.0,3.0],dt=p.dtype);p.backward(seed,retain_graph=True)
     if plan["cached"]:cached.append(p.grad)
    retained.extend(cached);pending={};watching=[False]
    if session:
     reader=Reader(session.native);original=session.native.command;sequence=[0]
     def snapshot(label):
      data=reader.owner();raw=data.pop("bytes");entry={"label":label,"pointer":data["pointer"],"length":data["length"],"raw":pin(raw)};entry["compressed"]=put(D/"owners"/(str(sequence[0])+"-"+label+".zlib"),zlib.compress(raw,9));sequence[0]+=1;return raw,entry
     def traced(opcode,*fields):
      if not watching[0]:return original(opcode,*fields)
      if opcode==91:
       before,bp=snapshot("before-getter");row=original(opcode,*fields);after,ap=snapshot("after-getter");owner_checks.append({"before":bp,"after":ap,"returned":row.value})
       if row.value:pending[row.value]=(before,len(owner_checks)-1)
       return row
      row=original(opcode,*fields)
      if opcode in(41,147):
       handle=fields[0]if opcode==41 else fields[2]if len(fields)>2 and fields[:2]==(1,5)else None
       if handle in pending:
        before,index=pending.pop(handle);after,rp=snapshot("after-release");owner_checks[index]["release"]=rp;owner_checks[index]["whole_owner_restored"]=before==after
        if plan["cached"]:assert before==after,"cached optimizer getter must restore the entire owner"
      return row
     session.native.command=traced
    def observed(fn,*args,**kw):
     watching[0]=True
     try:return fn(*args,**kw)
     finally:watching[0]=False
    for step in range(3):
     observed(opt.step);records["steps"].append([metadata(p)for p in params])
    observed(opt.zero_grad,set_to_none=False);zeroed=[p.grad for p in params];retained.extend(zeroed);records["zeroed"]=[metadata(g)for g in zeroed]
    observed(opt.zero_grad,set_to_none=True);records["grad_none"]=[p.grad is None for p in params]
    if session:
     session.native.command=original
     assert not pending,"optimizer left a temporary gradient reference outstanding"
     records["owner_checks"]=owner_checks
    records["cached_after_zero"]=[metadata(g)for g in cached]
    state=opt.state_dict();opt.load_state_dict(state);records["state_roundtrip"]={"group_count":len(state["param_groups"]),"rates":[g["lr"]for g in state["param_groups"]],"state_empty":state["state"]=={}}
   else:raise AssertionError(family)
   records["warnings"]=[{"category":w.category.__name__,"message":str(w.message)}for w in captured]
  records["status"]="PASS_EXECUTION"
 except BaseException as error:
  records.update(status="FAIL_EXECUTION",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
  if owner_checks:records["owner_checks"]=owner_checks
 if native_session:
  records["native_exit"]=native_session.native._process.returncode;records["native_attempted"]=native_session.native._attempted;records["native_completed"]=native_session.native._completed
 js(D/"case.json",records);results.append(records)
 print(json.dumps({"case":name,"status":records["status"]}),flush=True)
version={"backend":a.backend,"torch_version":T.__version__ if a.backend=="torch"else None,"torch_git":getattr(T.version,"git_version",None)if a.backend=="torch"else None,"python":sys.version,"executable":sys.executable}
if a.backend=="torch":version["torch_C"]={"path":T._C.__file__,**pin(Path(T._C.__file__).read_bytes())}
report={"schema":"heptatorch.live14.actual-differential.r43.v1","version":version,"cases":len(results),"executed":sum(r["status"]=="PASS_EXECUTION"for r in results),"results":results};rp=js(O/"REPORT.json",report);print(json.dumps({"report":rp,"cases":len(results),"executed":report["executed"]}),flush=True)
