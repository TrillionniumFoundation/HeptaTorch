import argparse,hashlib,json,os,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for x in("backend","plan","output"):p.add_argument("--"+x,required=True)
p.add_argument("--native");p.add_argument("--client14");a=p.parse_args()
P=json.loads(Path(a.plan).read_bytes());O=Path(a.output);O.mkdir(parents=True,exist_ok=False);N=a.backend=="native"
if N:
 sys.path.insert(0,a.client14);import heptatorch as L
else:
 import torch as L
 L.set_num_threads(1);L.set_num_interop_threads(1)
def put(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
def val(t):return t.tolist()if N else t.detach().tolist()
rows=[]
for c in P["cases"]:
 s=None;keep=[];stage="session";row={"id":c["id"],"spec":c}
 try:
  D=O/c["id"];D.mkdir()
  s=L.TensorSession(a.native,expected_sha256=P["native"]["sha256"],trace_directory=D/"trace")if N else None
  def make(data,req=False):
   t=L.tensor(data,dtype=L.float64,requires_grad=req,**({"session":s}if N else{}));keep.append(t);return t
  stage="factories"
  x=make([[0.5,-0.25,0.125],[0.25,0.5,-0.375]],c["input_grad"])
  w=make([[0.25,-0.125,0.375],[-0.25,0.5,0.125]],True)
  b=make([0.0625,-0.125],True)if c["bias"]else None
  target=make([[0.125,-0.25],[0.25,0.125]])
  ps=[("weight",w)]+([("bias",b)]if b is not None else[])
  stage="parameters"
  if c["kind"]=="parameter":
   w=L.nn.Parameter(w);keep.append(w)
   if b is not None:b=L.nn.Parameter(b);keep.append(b)
   ps=[("weight",w)]+([("bias",b)]if b is not None else[])
  elif c["kind"]=="module":
   kw={"dtype":L.float64,"bias":c["bias"]}
   if N:kw["session"]=s
   m=L.nn.Linear(3,2,**kw);keep.extend(m.parameters())
   with L.no_grad():
    m.weight.copy_(w)
    if b is not None:m.bias.copy_(b)
   w=m.weight;b=m.bias;ps=list(m.named_parameters())
  row["leaves"]={name:{"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"shape":list(t.shape),"version":t._version}for name,t in ps}
  stage="forward"
  y=m(x)if c["kind"]=="module"else(s.linear(x,w,b)if N else L.nn.functional.linear(x,w,b));keep.append(y)
  if c.get("relu",False):
   stage="relu";z=y.relu();keep.append(z);y=z
  row["output"]=val(y)
  stage="loss"
  loss=y.sum()if c["loss"]=="sum"else L.nn.MSELoss(reduction="mean")(y,target);keep.append(loss)
  row["loss"]=val(loss);row["loss_leaf"]={"requires_grad":loss.requires_grad,"is_leaf":loss.is_leaf,"shape":list(loss.shape)}
  seed=make(1.0)if c["explicit"]else None
  stage="backward";loss.backward(seed)
  row["gradients"]={}
  for name,t in [("input",x),*ps]:
   if not t.requires_grad:continue
   g=t.grad
   if g is None:raise AssertionError("missing gradient "+name)
   keep.append(g);row["gradients"][name]=val(g)
  stage="audit"
  if N:s.audit()
  row["status"]="PASS_DIAGNOSTIC_CASE"
 except BaseException as e:
  row.update(status="FAIL_DIAGNOSTIC_CASE",stage=stage,error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 finally:
  if N and s is not None and not s.closed:
   try:
    seen=set()
    for t in reversed(keep):
     if id(t)not in seen:
      seen.add(id(t))
      if not t._released:t.release()
    s.audit();row["cleanup_audit"]=True
   except BaseException as e:row["cleanup_error"]={"type":type(e).__name__,"message":str(e)}
   s.close()
 rows.append(row);put(O/c["id"]/"REPORT.json",row)
if N:
 if any(k=="torch"or k.startswith("torch.")for k in sys.modules):raise AssertionError("native imported Torch")
result={"status":"DIAGNOSTIC_COMPLETE_WITH_ALL_RESULTS_PRESERVED","backend":a.backend,"cases":rows,"passed":sum(x["status"].startswith("PASS")for x in rows),"failed":sum(x["status"].startswith("FAIL")for x in rows),"module":L.__file__}
put(O/"REPORT.json",result);print(json.dumps({"backend":a.backend,"passed":result["passed"],"failed":result["failed"]}),flush=True)
