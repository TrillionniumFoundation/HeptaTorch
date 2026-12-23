import argparse,json,pathlib,struct,sys,traceback,hashlib
ap=argparse.ArgumentParser()
for k in("backend","output","image","client","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
if a.backend=="native":sys.path.insert(0,a.client);import heptatorch as h
else:import torch as h
def obs(t):
 if t is None:return None
 values=t.tolist();flat=[]
 def visit(x):
  if isinstance(x,list):
   for y in x:visit(y)
  else:flat.append(x)
 visit(values);fmt="f"if str(t.dtype)=="torch.float32"else"d"
 return{"dtype":str(t.dtype),"shape":list(t.shape),"stride":list(t.stride()),"raw":struct.pack("<"+fmt*len(flat),*flat).hex(),"version":t._version,"requires_grad":bool(t.requires_grad)}
import types
if a.backend=="native":
 owner_path=pathlib.Path(plan["owner_path"]);owner_raw=owner_path.read_bytes()
 assert len(owner_raw)==14175 and hashlib.sha256(owner_raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("sgd_original_owner");OWNER.__file__=str(owner_path);exec(compile(owner_raw,str(owner_path),"exec"),OWNER.__dict__)
def replay(case):
 before=case/"native";after=case/"replay";frames=(before/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(h.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=after)as r:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:r.exchange(body)
   except h.NativeError:pass
   count+=1
 assert at==len(frames)
 for name in("requests.frames.bin","responses.frames.bin"):assert(before/name).read_bytes()==(after/name).read_bytes()
 report=json.loads((after/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return{"frames":count,"every_request_response_byte_equal":True,"complete_owner":report}
def physical_step(before,after,p,g,b,old):
 bm,am=before["memory"],after["memory"];pn=bm.node(p._handle);gn=bm.node(g._handle)
 assert pn==am.node(p._handle)and gn==am.node(g._handle),"all84 parameter/gradient descriptor words"
 pv=bm.row(3,pn[28]);av=am.row(3,pn[28]);expected=list(pv);expected[2]+=1;assert tuple(expected)==av,"parameter actual Version table increment"
 assert bm.row(3,gn[28])==am.row(3,gn[28]),"gradient Version unchanged"
 if b is not None:
  bn=am.node(b._handle);assert bn[4]==bn[5]==0 and bn[25]==1 and bn[72]==pn[72],"detached public native buffer"
  assert bn[27]not in(pn[27],gn[27])and bn[28]not in(pn[28],gn[28]),"independent buffer Storage and Version"
  if old:
   assert bn==bm.node(old),"all84 existing buffer words"
   v=list(bm.row(3,bn[28]));v[2]+=2;assert tuple(v)==am.row(3,bn[28]),"buffer two in-place Version bumps"
  else:assert am.row(3,bn[28])[2]==0,"new buffer Version zero"
 return{"all84_parameter_gradient_buffer":True,"all8_tables_captured":True,"version_table_exact":True,"buffer_independent":True}
rows=[]
for c in plan["cases"]:
 s=None;collector=None;objects=[];case=O/c["id"];case.mkdir();row={"id":c["id"],"steps":[]}
 try:
  if a.backend=="native":s=h.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native")
  def make(values,dtype,req=False):
   t=s.tensor(values,dtype=dtype,requires_grad=req)if s is not None else h.tensor(values,dtype=dtype,requires_grad=req)
   objects.append(t);return t
  dtypes=[h.float32,h.float64]if c["dtype"]=="mixed"else[getattr(h,c["dtype"])]*2
  ps=[make([1.,2.,-3.],dtypes[0],True),make([-2.,.5,4.],dtypes[1],True)]
  if s is not None:collector=OWNER.Collector(s.native,case/"native"/"owners");collector.bind_root(ps[0]._handle)
  config={"lr":.1,"momentum":.9,"dampening":0.,"weight_decay":0.,"nesterov":False,"maximize":False,"foreach":False}
  if c["mode"]=="nesterov":config.update(momentum=.5,nesterov=True)
  if c["mode"]=="combined":config.update(dampening=.25,weight_decay=.1,maximize=True)
  opt=h.optim.SGD([{"params":[ps[0]]},{"params":[ps[1]],"lr":.05}],**config);grads=[None,None]
  def step(label,values):
   for i,vs in enumerate(values):
    old=grads[i];grads[i]=None if vs is None else make(vs,dtypes[i])
    ps[i].grad=grads[i]
    if s is not None and old is not None and not old._released:old.release()
   if collector is not None:collector.capture("before-"+label)
   loss=opt.step(lambda:17)
   if collector is not None:collector.capture("after-"+label)
   assert loss==17
   for p in ps:
    b=opt.state.get(p,{}).get("momentum_buffer")
    if b is not None and all(t is not b for t in objects):objects.append(b)
   row["steps"].append({"label":label,"parameters":[obs(p)for p in ps],"gradients":[obs(g)for g in grads],"buffers":[obs(opt.state.get(p,{}).get("momentum_buffer"))for p in ps]})
  step("first",[[.25,-.5,1.5],[-1.,0.,.5]])
  step("skip-second",[[.5,.25,-.125],None])
  saved=opt.state_dict()
  encoded={"param_groups":saved["param_groups"],"state":{str(k):{"momentum_buffer":obs(v["momentum_buffer"])}for k,v in saved["state"].items()}}
  payload=(json.dumps(encoded,sort_keys=True,indent=2)+"\n").encode();checkpoint=O/(c["id"]+"-checkpoint.json");checkpoint.write_bytes(payload);assert checkpoint.read_bytes()==payload
  row["checkpoint"]={"groups":encoded["param_groups"],"buffers":encoded["state"]}
  opt.param_groups[0]["lr"]=.2
  step("advance",[[.125,.5,-.25],[.5,-.25,.125]])
  decoded=json.loads(checkpoint.read_bytes());state={}
  for k,v in decoded["state"].items():
   info=v["momentum_buffer"];raw=bytes.fromhex(info["raw"]);dtype=getattr(h,info["dtype"].split(".")[-1]);shape=tuple(info["shape"])
   if s is not None:
    from heptatorch._tensor import _literal
    b=s._wrap(s.native.request([_literal(raw,shape,dtype,0)])[0])
   else:b=h.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape)
   objects.append(b);state[int(k)]={"momentum_buffer":b}
  opt.load_state_dict({"param_groups":decoded["param_groups"],"state":state})
  step("loaded-next",[[.75,-.125,.5],[.25,.5,-.75]])
  if c["mode"]=="group_switch":
   for group in opt.param_groups:group.update(momentum=0.,weight_decay=0.,maximize=False,nesterov=False)
   step("momentum-disabled",[[.5,.5,.5],[.25,.25,.25]])
   for group in opt.param_groups:group.update(momentum=.9)
   step("momentum-resumed",[[.25,-.5,.5],[.125,-.25,.25]])
  opt.zero_grad(set_to_none=False)
  row["zeroed"]=[]
  for p in ps:
   g=p.grad;row["zeroed"].append(obs(g))
  opt.zero_grad(set_to_none=True)
  row["cleared"]=[p.grad is None for p in ps]
  if s is not None:
   for t in reversed(objects):
    if not t._released:t.release()
   row["audit"]=s.audit();row["ownership"]=collector.finish_after_release()
  row["status"]="PASS_EXECUTION"
 except Exception as e:row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"traceback":traceback.format_exc()}
 finally:
  if s is not None:
   try:s.close()
   except Exception as e:row["status"]="FAIL";row["close_error"]=str(e)
 if a.backend=="native"and row["status"]=="PASS_EXECUTION":
  try:row["replay"]=replay(case)
  except Exception as e:row["status"]="FAIL";row["replay_error"]={"message":str(e),"traceback":traceback.format_exc()}
 rows.append(row)
result={"backend":a.backend,"torch_version":getattr(h,"__version__",None),"cases":rows,"succeeded":sum(c["status"]=="PASS_EXECUTION"for c in rows)}
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"report":str(O/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"executed":len(rows),"succeeded":result["succeeded"]}))
sys.exit(0 if result["succeeded"]==len(rows)else 1)
