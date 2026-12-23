import argparse,json,os,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in("backend","plan","output"):p.add_argument("--"+k,required=True)
p.add_argument("--native");p.add_argument("--client14");a=p.parse_args()
P=json.loads(Path(a.plan).read_bytes());O=Path(a.output);O.mkdir(parents=True,exist_ok=False);N=a.backend=="native"
if N:
 sys.path.insert(0,a.client14);import heptatorch as L
else:
 import torch as L
 L.set_num_threads(1);L.set_num_interop_threads(1)
def put(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def value(t):return t.tolist()if N else t.detach().tolist()
rows=[]
for c in P["cases"]:
 D=O/c["id"];D.mkdir();s=None;keep=[];row={"id":c["id"],"spec":c};stage="session"
 try:
  s=L.TensorSession(a.native,expected_sha256=P["native"]["sha256"],trace_directory=D/"trace")if N else None
  def hold(t):keep.append(t);return t
  def make(v,req=False):return hold(L.tensor(v,dtype=L.float64,requires_grad=req,**({"session":s}if N else{})))
  def linear(x,w,b):return hold(s.linear(x,w,b)if N else L.nn.functional.linear(x,w,b))
  stage="factory"
  x=make([[-0.5,0.25],[0.75,-0.125]],True);w=make([[0.25,-0.125],[0.375,0.5]],True)
  b=make([0.0625,-0.125],True);v=make([[0.5,0.25],[-0.125,0.375]],True);bias=make([0.125,-0.0625],True)
  params=[("input",x),("weight",w),("bias",b),("weight2",v),("bias2",bias)]
  stage="forward";g=c["graph"];z=None
  if g=="relu":z=hold(x.relu());y=z
  elif g in("linear_relu","mlp"):
   h=linear(x,w,b);z=hold(h.relu());y=linear(z,v,bias)if g=="mlp"else z
  elif g=="shared_relu":z=hold(x.relu());y=hold(z+z)
  elif g=="shared_matmul":z=hold(x@w);y=hold(z+z)
  elif g=="same_operand":y=hold(x@x);z=y
  elif g=="transposed":y=hold(hold(x.transpose(0,1))@hold(w.transpose(0,1)));z=y
  elif g=="clone_view":y=hold(hold(hold(x.clone()).transpose(0,1))@hold(w.transpose(0,1)));z=y
  elif g=="matmul":y=hold(x@w);z=y
  else:raise AssertionError("undeclared graph")
  if c["retain"]:z.retain_grad()
  loss=hold(y.sum());row["semantic"]={"output":value(y),"loss":value(loss),"snapshots":[],"backward_raised":False}
  def snapshot():
   result={}
   for name,t in params+([("retained",z)]if c["retain"]else[]):
    grad=t.grad
    if grad is not None:hold(grad)
    result[name]={"data":value(t),"version":t._version,"gradient":None if grad is None else value(grad)}
   return result
  behavior=c["behavior"];stage="mutation"
  if behavior in("mutate_output","mutate_alias"):
   alias=hold(z.detach())if behavior=="mutate_alias"else z
   with L.no_grad():alias.add_(0.25)
  elif behavior=="mutate_input":
   with L.no_grad():x.add_(0.25)
  stage="backward"
  if behavior in("repeat","freed"):
   loss.backward(retain_graph=behavior=="repeat");row["semantic"]["snapshots"].append(snapshot())
  caught=None
  try:loss.backward()
  except RuntimeError as e:caught=e
  row["semantic"]["backward_raised"]=caught is not None
  if caught is not None:row["error_detail"]={"type":type(caught).__name__,"message":str(caught),"native_status":getattr(caught,"status",None)}
  if (caught is not None)!=c["expect_error"]:raise AssertionError("backward exception contract: "+str(caught))
  row["semantic"]["snapshots"].append(snapshot())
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
 rows.append(row);put(D/"REPORT.json",row)
if N and any(k=="torch"or k.startswith("torch.")for k in sys.modules):raise AssertionError("native imported Torch")
result={"status":"COMPLETE_ALL_GRAPH_CONTRACT_RESULTS_RECORDED","backend":a.backend,"module":L.__file__,"version":getattr(L,"__version__",None),"cases":rows,"passed":sum(r["status"]=="PASS_DIAGNOSTIC_CASE"for r in rows),"failed":sum(r["status"]!="PASS_DIAGNOSTIC_CASE"for r in rows)}
put(O/"REPORT.json",result);print(json.dumps({"backend":a.backend,"passed":result["passed"],"failed":result["failed"]}),flush=True)
