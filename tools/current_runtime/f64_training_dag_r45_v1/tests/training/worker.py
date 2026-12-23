import argparse,copy,hashlib,json,os,sys,traceback
from pathlib import Path

def need(ok,why):
 if not ok:raise AssertionError(why)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 b=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return{"path":str(path),**pin(b)}
ap=argparse.ArgumentParser()
ap.add_argument("--backend",choices=("native","torch"),required=True)
for k in("plan","output"):ap.add_argument("--"+k,type=Path,required=True)
ap.add_argument("--native",type=Path);ap.add_argument("--client14",type=Path);a=ap.parse_args()
plan=json.loads(a.plan.read_bytes());O=a.output.absolute();need(not O.exists(),"fresh worker output");O.mkdir(parents=True)
N=a.backend=="native"
if N:
 need(a.native is not None and a.client14 is not None,"native bindings")
 sys.path.insert(0,str(a.client14.absolute()));import heptatorch as lib
else:
 import torch as lib
 lib.set_num_threads(1);lib.set_num_interop_threads(1);lib.use_deterministic_algorithms(True)
def tensor(data,dt,s):return lib.tensor(data,dtype=dt,**({"session":s}if N else{}))
def values(t):return t.tolist()if N else t.detach().cpu().tolist()
def release(t):
 if N and not t._released:t.release()
def unique_release(items):
 seen=set()
 for t in items:
  if id(t)not in seen:seen.add(id(t));release(t)
def model_new(spec,dt,s):
 kw={"dtype":dt}
 if N:kw["session"]=s
 if spec["model"]=="linear":return lib.nn.Linear(3,2,**kw)
 return lib.nn.Sequential(lib.nn.Linear(3,3,**kw),lib.nn.ReLU(),lib.nn.Linear(3,2,**kw))
def load_model(m,record,dt,s):
 ts={k:tensor(v["values"],dt,s)for k,v in record.items()}
 for k,t in ts.items():need(list(t.shape)==record[k]["shape"]and t.dtype is dt,"checkpoint tensor identity")
 status=m.load_state_dict(ts,strict=True)
 need(not status.missing_keys and not status.unexpected_keys,"complete model checkpoint")
 unique_release(ts.values())
def snapshot_model(m,dt):
 sd=m.state_dict();out={}
 for k,v in sd.items():need(v.dtype is dt,"model dtype");out[k]={"shape":list(v.shape),"values":values(v)}
 unique_release(sd.values());return out
def serialize_optimizer(opt,dt):
 d=opt.state_dict();state={}
 for k,v in d["state"].items():
  need(set(v)=={"momentum_buffer"},"one momentum state")
  t=v["momentum_buffer"];need(t.dtype is dt and not t.requires_grad,"native momentum dtype/autograd")
  state[str(k)]={"shape":list(t.shape),"values":values(t)}
 return{"state":state,"param_groups":copy.deepcopy(d["param_groups"])}
def restore_optimizer(opt,d,dt,s):
 state={}
 for k,v in d["state"].items():
  t=tensor(v["values"],dt,s);need(list(t.shape)==v["shape"],"buffer checkpoint shape")
  state[int(k)]={"momentum_buffer":t}
 opt.load_state_dict({"state":state,"param_groups":copy.deepcopy(d["param_groups"])})
def run_segment(spec,segment,checkpoint=None):
 dt=getattr(lib,spec["dtype"]);D=O/spec["id"]/segment;D.mkdir(parents=True)
 s=lib.TensorSession(a.native,expected_sha256=plan["native"]["sha256"],trace_directory=D/"trace")if N else None
 model=None;opt=None;hooks=[];activations=[];inputs=[];snap=None;rows=[];audits=0
 try:
  model=model_new(spec,dt,s)
  initial=checkpoint["model"]if checkpoint else spec["initial"]
  load_model(model,initial,dt,s)
  ps=list(model.parameters());named=list(model.named_parameters())
  need(len(ps)==len(initial)and all(p.requires_grad and p.is_leaf and p.dtype is dt for p in ps),"actual trainable leaf parameters")
  opt=lib.optim.SGD(ps,**spec["optimizer"])
  if checkpoint:restore_optimizer(opt,checkpoint["optimizer"],dt,s)
  x=tensor(plan["input"],dt,s);y=tensor(plan["target"],dt,s);inputs=[x,y]
  for module in model.modules():hooks.append(module.register_forward_hook(lambda m,args,result:activations.append(result)))
  criterion=lib.nn.MSELoss(reduction="mean")
  start=plan["checkpoint_after"]if checkpoint else 0
  for step in range(start,plan["steps"]):
   opt.zero_grad(set_to_none=step%2==0)
   activations.clear();prediction=model(x);loss=criterion(prediction,y)
   loss_value=values(loss);prediction_value=values(prediction)
   loss.backward()
   grads={};grad_objects=[]
   for name,p in named:
    g=p.grad;need(g is not None and g.dtype is dt and list(g.shape)==list(p.shape),"actual backward gradient")
    grads[name]=values(g);grad_objects.append(g)
   unique_release(grad_objects)
   before_versions={name:p._version for name,p in named}
   if N:s.audit();audits+=1
   result=opt.step();need(result is None,"ordinary SGD step return")
   deltas={name:p._version-before_versions[name]for name,p in named}
   need(all(v==1 for v in deltas.values()),"each actual SGD parameter version increments once")
   parameters={name:values(p)for name,p in named}
   momentum={name:values(opt.state[p]["momentum_buffer"])for name,p in named}
   if N:s.audit();audits+=1
   rows.append({"step":step,"loss":loss_value,"prediction":prediction_value,"gradients":grads,"parameters":parameters,"momentum":momentum,"version_deltas":deltas})
   unique_release([loss,*reversed(activations)]);activations.clear()
   if not checkpoint and step+1==plan["checkpoint_after"]:
    snap={"model":snapshot_model(model,dt),"optimizer":serialize_optimizer(opt,dt)}
    put(D/"CHECKPOINT.json",snap)
  opt.zero_grad(set_to_none=True)
  for hook in hooks:hook.remove()
  hooks.clear()
  buffers=[v["momentum_buffer"]for v in opt.state.values()]
  unique_release([*buffers,*ps,*inputs])
  if N:s.audit();audits+=1;s.close()
  result={"status":"PASS_TRAINING_SEGMENT","steps":rows,"native_owner_audits":audits,"checkpoint":snap,"trace":str(D/"trace")if N else None}
  put(D/"REPORT.json",result);return result
 finally:
  for hook in hooks:hook.remove()
  if N and s is not None and not s.closed:s.close()
cases=[];errors=[]
for spec in plan["cases"]:
 try:
  full=run_segment(spec,"full")
  need(full["checkpoint"]is not None,"actual mid-training checkpoint")
  # Restore from the exact JSON bytes written before later training steps.
  checkpoint=json.loads((O/spec["id"]/"full/CHECKPOINT.json").read_bytes())
  resumed=run_segment(spec,"resumed",checkpoint)
  cases.append({"id":spec["id"],"dtype":spec["dtype"],"full":full,"resumed":resumed})
 except BaseException as exc:
  error={"id":spec["id"],"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
  errors.append(error);put(O/spec["id"]/"FAILURE.json",error)
provenance={"module":lib.__file__}
if not N:
 import torch.optim.sgd as torch_sgd
 provenance.update(version=lib.__version__,sgd_file=torch_sgd.__file__,sgd_source=pin(Path(torch_sgd.__file__).read_bytes()))
else:need(not any(k=="torch"or k.startswith("torch.")for k in sys.modules),"native worker never imported Torch")
result={"status":"PASS_ACTUAL_TRAINING_WORKER"if not errors else"FAIL_ACTUAL_TRAINING_WORKER","backend":a.backend,"cases":cases,"errors":errors,"provenance":provenance}
put(O/"REPORT.json",result);print(json.dumps({"status":result["status"],"cases":len(cases),"errors":[{"id":e["id"],"type":e["type"],"message":e["message"]}for e in errors]},sort_keys=True),flush=True)
raise SystemExit(1 if errors else 0)
