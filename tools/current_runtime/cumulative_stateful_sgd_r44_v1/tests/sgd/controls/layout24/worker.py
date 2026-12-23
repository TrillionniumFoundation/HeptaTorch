import argparse,json,pathlib,struct,sys,traceback,hashlib,types
ap=argparse.ArgumentParser()
for k in("backend","output","image","client","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
if a.backend=="native":sys.path.insert(0,a.client);import heptatorch as h
else:import torch as h
def obs(t):
 if a.backend=="native":meta,raw=t._values()
 else:raw=bytes(t.detach().contiguous().reshape(-1).view(h.uint8).tolist())
 return{"dtype":str(t.dtype),"shape":list(t.shape),"stride":list(t.stride()),"raw":raw.hex(),"version":t._version,"requires_grad":bool(t.requires_grad)}
def shaped(shape,x=.25):
 if not shape:return x
 return[shaped(shape[1:],x)for _ in range(shape[0])]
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
 s=None;collector=None;before_owner=None;owned=[];case=O/c["id"];case.mkdir();row={"id":c["id"],"steps":[]};p=g=buffer=None
 try:
  if a.backend=="native":s=h.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native")
  dt=getattr(h,c["dtype"])
  def keep(t):owned.append(t);return t
  def make(v):return keep(s.tensor(v,dtype=dt)if s is not None else h.tensor(v,dtype=dt))
  k=c["kind"]
  if k=="scalar":p=make(1.5)
  elif k=="transpose":p=keep(make([[1.,2.,3.],[4.,5.,6.]]).transpose(0,1))
  elif k=="rank3":p=keep(make([[[1.,2.],[3.,4.]],[[5.,6.],[7.,8.]]]).permute(2,0,1))
  elif k=="rank4":p=keep(make([[[[1.,2.],[3.,4.]]],[[[5.,6.],[7.,8.]]]]).permute(0,2,3,1))
  elif k=="non_dense":p=keep(make([1.,2.,3.,4.,5.,6.]).as_strided((3,),(2,)))
  elif k=="empty":p=make([[],[]])
  elif k=="partial_buffer_parameter":p=keep(make([1.,2.,3.,4.]).narrow(0,0,3))
  else:p=make([1.,2.,3.])
  g=make(shaped(tuple(p.shape)))
  if k=="zero_stride_gradient":g=keep(make([.25]).as_strided(tuple(p.shape),(0,)))
  if k=="partial_buffer_gradient":
   base=make([.25,.5,.75,1.]);g=keep(base.narrow(0,0,3));buffer=keep(base.narrow(0,1,3))
  elif k=="partial_buffer_parameter":buffer=keep(owned[0].narrow(0,1,3))
  elif k=="buffer_parameter":buffer=p
  elif k=="buffer_gradient":buffer=g
  else:buffer=None
  if s is not None:collector=OWNER.Collector(s.native,case/"native"/"owners");collector.bind_root(p._handle)
  p.grad=g;opt=h.optim.SGD([p],lr=.1,momentum=.5,foreach=False)
  if buffer is not None:opt.state[p]={"momentum_buffer":buffer}
  row["before"]={"parameter":obs(p),"gradient":obs(g),"buffer":None if buffer is None else obs(buffer)}
  for i in range(3):
   if collector is not None:before_owner=collector.capture("before-step-"+str(i))
   opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
   if collector is not None:collector.capture("after-step-"+str(i))
   if buffer is not None and all(t is not buffer for t in owned):owned.append(buffer)
   row["steps"].append({"parameter":obs(p),"gradient":obs(g),"buffer":None if buffer is None else obs(buffer)})
  row["status"]="PASS_EXECUTION"
 except Exception as e:
  row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"traceback":traceback.format_exc()}
  if c["kind"].startswith("partial_") and type(e) is RuntimeError and str(e)==plan["partial_overlap_message"]:
   row["status"]="EXPECTED_NATIVE_ATOMIC_ERROR"if s is not None else"EXPECTED_TORCH_ERROR"
   row["after_error"]={"parameter":obs(p),"gradient":obs(g),"buffer":obs(buffer)}
   if collector is not None:
    after_owner=collector.capture("after-overlap-error")
    row["atomic_full_owner_rollback"]=before_owner["raw"]==after_owner["raw"]and before_owner["record"]["pointer"]==after_owner["record"]["pointer"]
 finally:
  if s is not None:
   try:
    if p is not None:p.grad=None
    for t in reversed(owned):
     if not t._released:t.release()
    row["audit"]=s.audit()
    if collector is not None:row["ownership"]=collector.finish_after_release()
   except Exception as e:row["status"]="FAIL";row["cleanup_error"]={"message":str(e),"traceback":traceback.format_exc()}
   finally:s.close()
 if s is not None and row["status"] in("PASS_EXECUTION","EXPECTED_NATIVE_ATOMIC_ERROR"):
  try:row["replay"]=replay(case)
  except Exception as e:row["status"]="FAIL";row["replay_error"]={"message":str(e),"traceback":traceback.format_exc()}
 rows.append(row)
r={"backend":a.backend,"torch_version":getattr(h,"__version__",None),"cases":rows,"succeeded":sum(c["status"] in("PASS_EXECUTION","EXPECTED_NATIVE_ATOMIC_ERROR","EXPECTED_TORCH_ERROR")for c in rows)};b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"report":str(O/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"succeeded":r["succeeded"]}));sys.exit(0 if r["succeeded"]==len(rows)else 1)
