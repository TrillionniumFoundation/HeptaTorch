#!/usr/bin/env python3
"""Real isolated client methods with metadata substitutes only; no tensor execution."""
import hashlib,json,os,resource,signal,sys,threading,time,traceback,types,warnings
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def put(p,d):
 b=(json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output")
 need(p.read_bytes()==b,"complete output readback")
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expired(*x):raise TimeoutError("pure client controls15 wall")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15);start,cpu=time.monotonic(),time.process_time()
 report=dict(status="FAIL",native_executed=False,Torch_executed=False,source_VM_executed=False,metadata_substitutes_only=True,damaged_Owner_or_wire_executed=False,checks=[]);raws={}
 try:
  client=R/"source-v1/client";manifest=json.loads((R/"source-v1/CLIENT14_MANIFEST.json").read_bytes())
  for name,want in manifest.items():
   b=(client/"heptatorch"/name).read_bytes();need(pin(b)==want,"whole fixed candidate14");raws[name]=b
  sys.path.insert(0,str(client));import heptatorch as h
  class Session:
   def __init__(self):self._gate=threading.RLock()
   def _handle(self,p):need(p._session is self and not p._released,"normal same-session metadata substitute");return p._handle
  session=Session()
  class T:
   def __init__(self,n):self._handle=n;self._session=session;self._released=False;self.device="cpu"
   def metadata(self):return types.SimpleNamespace(dtype=h.float32,is_leaf=True,shape=(2,))
  h.optim.Tensor=T
  p,q,bp,bq=[T(n)for n in range(1,5)]
  expected="optimizer contains a parameter group with duplicate parameters; in future, this will cause an error; see github.com/pytorch/pytorch/issues/40967 for more information"
  def call(fn):
   with warnings.catch_warnings(record=True)as w:
    warnings.simplefilter("always");err=None;value=None
    try:value=fn()
    except Exception as e:err=e
    ws=[dict(category=type(x.message).__name__,message=str(x.message))for x in w]
   return value,err,ws
  def ws_ok(w,n):need(w==[dict(category="UserWarning",message=expected)]*n,"exact duplicate warning count/category/message")
  opt,e,w=call(lambda:h.optim.SGD([p,p],momentum=.5));need(e is None and opt.param_groups[0]["params"]==[p,p],"same-group occurrences retained");ws_ok(w,1);report["checks"].append("same_group_constructor_order_and_warning")
  unique,e,w=call(lambda:h.optim.SGD([p,q]));need(e is None,"unique allowed");ws_ok(w,0);report["checks"].append("unique_constructor_no_warning")
  _,e,w=call(lambda:h.optim.SGD([dict(params=[p]),dict(params=[p,p])]))
  need(type(e)is ValueError and str(e)=="some parameters appear in more than one parameter group","cross-group rejection preserved");ws_ok(w,1);report["checks"].append("cross_group_rejection_and_prior_warning")
  _,e,w=call(lambda:opt.add_param_group(dict(params=[q,q])));need(e is None and opt.param_groups[1]["params"]==[q,q],"new duplicate group");ws_ok(w,1);report["checks"].append("add_group_warns_only_new_group")
  opt.state[p]={"momentum_buffer":bp};opt.state[q]={"momentum_buffer":bq}
  saved,e,w=call(opt.state_dict);need(e is None and [g["params"]for g in saved["param_groups"]]==[[1,1],[3,3]]and set(saved["state"])=={1,3},"shared last-occurrence checkpoint ids");ws_ok(w,0);report["checks"].append("checkpoint_last_occurrence_shared_ids")
  _,e,w=call(opt._snapshot);need(e is None,"unchanged metadata snapshot");ws_ok(w,0);report["checks"].append("snapshot_no_repeat_warning")
  _,e,w=call(lambda:opt.load_state_dict(saved));need(e is None and opt.state[p]["momentum_buffer"]is bp and opt.state[q]["momentum_buffer"]is bq,"same shared momentum objects on restore");ws_ok(w,0);report["checks"].append("duplicate_id_restore_shared_state_no_warning")
  before_groups=opt.param_groups[:];before_state=opt.state
  _,e,w=call(lambda:opt.add_param_group(dict(params=[p])))
  need(type(e)is ValueError and str(e)=="some parameters appear in more than one parameter group"and opt.param_groups==before_groups and opt.state is before_state,"atomic cross-group add failure");ws_ok(w,0);report["checks"].append("cross_group_add_unchanged_state")
  tri,e,w=call(lambda:h.optim.SGD([p,p,q]));need(e is None,"interleaved metadata case");ws_ok(w,1);need(tri.state_dict()["param_groups"][0]["params"]==[1,1,2],"exact last occurrence ids");report["checks"].append("three_occurrence_checkpoint_numbering")
  named,e,w=call(lambda:h.optim.SGD([("p.first",p),("p.again",p)]));need(e is None,"named repeated parameter");ws_ok(w,1)
  ns=named.state_dict();need(ns["param_groups"][0]["params"]==[1,1]and ns["param_groups"][0]["param_names"]==["p.first","p.again"],"named checkpoint")
  _,e,w=call(lambda:named.load_state_dict(ns));need(e is None,"named restore");ws_ok(w,0);need(named.param_groups[0]["param_names"]is not ns["param_groups"][0]["param_names"],"original deep-copy names");report["checks"].append("named_occurrences_checkpoint_deepcopy")
  need(all((client/"heptatorch"/n).read_bytes()==b for n,b in raws.items()),"whole client unchanged");report["inputs"]={n:pin(b)for n,b in raws.items()};report["status"]="PASS_TEN_PURE_CLIENT_BOUNDARY_CONTROLS"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(out/"REPORT.json",report);print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

