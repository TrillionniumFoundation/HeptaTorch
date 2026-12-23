import argparse,json,pathlib,struct,sys,traceback,hashlib
ap=argparse.ArgumentParser()
for k in("backend","output","image","client","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
if a.backend=="native":sys.path.insert(0,a.client);import heptatorch as ht
else:import torch as ht
def observe(t):
 values=t.tolist()
 def flat(v):
  if isinstance(v,list):return [x for e in v for x in flat(e)]
  return [v]
 v=flat(values);fmt="f"if str(t.dtype)=="torch.float32"else"d"
 return {"values":values,"raw":struct.pack("<"+fmt*len(v),*v).hex(),"dtype":str(t.dtype),"shape":list(t.shape),"stride":list(t.stride()),"version":t._version,"requires_grad":bool(t.requires_grad)}
import types
if a.backend=="native":
 owner_path=pathlib.Path(plan["owner_path"]);owner_raw=owner_path.read_bytes()
 assert len(owner_raw)==14175 and hashlib.sha256(owner_raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("sgd_original_owner");OWNER.__file__=str(owner_path);exec(compile(owner_raw,str(owner_path),"exec"),OWNER.__dict__)
def replay(case):
 before=case/"native";after=case/"replay";frames=(before/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=after)as r:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:r.exchange(body)
   except ht.NativeError:pass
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
 s=None;collector=None;objects=[];case=O/c["id"];row={"id":c["id"],"steps":[],"physical":[]};case.mkdir()
 try:
  dtype=getattr(ht,c["dtype"])
  if a.backend=="native":
   s=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native");p=s.tensor(c["parameter"],dtype=dtype,requires_grad=True);objects.append(p);buffer=None;opt=ht.optim.SGD([p],foreach=False,**c["options"]);collector=OWNER.Collector(s.native,case/"native"/"owners");collector.bind_root(p._handle)
  else:
   p=ht.tensor(c["parameter"],dtype=dtype,requires_grad=True);opt=ht.optim.SGD([p],foreach=False,**c["options"])
  g=None
  for i,values in enumerate(c["gradients"]):
   if a.backend=="native":ng=s.tensor(values,dtype=dtype);objects.append(ng)
   else:ng=ht.tensor(values,dtype=dtype)
   p.grad=ng
   if a.backend=="native"and g is not None:g.release()
   g=ng
   if a.backend=="native":
    before=collector.capture("before-step-"+str(i));old=0 if buffer is None else buffer._handle
    opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
    after=collector.capture("after-step-"+str(i));row["physical"].append(physical_step(before,after,p,g,buffer,old))
    if buffer is not None and all(x is not buffer for x in objects):objects.append(buffer)
   else:opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
   row["steps"].append({"parameter":observe(p),"gradient":observe(g),"buffer":None if buffer is None else observe(buffer)})

  if a.backend=="native":
   p.grad=None
   for t in reversed(objects):
    if not t._released:t.release()
   row["audit"]=s.audit();row["ownership"]=collector.finish_after_release()
  row["status"]="PASS_EXECUTION"
 except Exception as e:row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"traceback":traceback.format_exc()}
 finally:
  if s is not None:
   try:s.close()
   except Exception as e:row["close_error"]=repr(e);row["status"]="FAIL"
 if a.backend=="native"and row["status"]=="PASS_EXECUTION":
  try:row["replay"]=replay(case)
  except Exception as e:row["status"]="FAIL";row["replay_error"]={"message":str(e),"traceback":traceback.format_exc()}
 rows.append(row)
result={"backend":a.backend,"torch_version":getattr(ht,"__version__",None),"cases":rows,"executed":len(rows),"succeeded":sum(r["status"]=="PASS_EXECUTION"for r in rows)}
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"report":str(O/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"executed":len(rows),"succeeded":result["succeeded"]}))
sys.exit(0 if result["succeeded"]==len(rows)else 1)
