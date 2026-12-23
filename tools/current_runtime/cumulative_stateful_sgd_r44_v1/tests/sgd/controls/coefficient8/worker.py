import argparse,json,pathlib,struct,sys,traceback,hashlib
ap=argparse.ArgumentParser()
for k in("backend","output","image","client","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
if a.backend=="native":sys.path.insert(0,a.client);import heptatorch as ht
else:import torch as ht
def observe(t):
 if a.backend=="native":meta,raw=t._values()
 else:raw=bytes(t.detach().contiguous().view(ht.uint8).tolist())
 return {"raw":raw.hex(),"dtype":str(t.dtype),"shape":list(t.shape),"stride":list(t.stride()),"version":t._version,"requires_grad":bool(t.requires_grad)}
def make(bits,dtype,requires=False):
 width=4 if str(dtype)=="torch.float32"else 8;raw=b"".join(int(x,16).to_bytes(width,"little")for x in bits)
 if a.backend=="native":
  from heptatorch._tensor import _literal
  return s._wrap(s.native.request([_literal(raw,(len(bits),),dtype,int(requires))])[0])
 return ht.frombuffer(bytearray(raw),dtype=dtype).clone().requires_grad_(requires)
rows=[]
for c in plan["cases"]:
 s=None;objects=[];row={"id":c["id"],"steps":[]}
 try:
  dtype=getattr(ht,c["dtype"])
  if a.backend=="native":
   s=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=O/(c["id"]+"-trace"));p=make(c["parameter"],dtype,True);objects.append(p);buffer=None;opt=ht.optim.SGD([p],foreach=False,**c["options"])
  else:
   p=make(c["parameter"],dtype,True);opt=ht.optim.SGD([p],foreach=False,**c["options"])
  g=None
  for i,values in enumerate(c["gradients"]):
   if a.backend=="native":ng=make(values,dtype);objects.append(ng)
   else:ng=make(values,dtype)
   p.grad=ng
   if a.backend=="native"and g is not None:g.release()
   g=ng
   current_buffer=opt.state.get(p,{}).get("momentum_buffer");row["before_step"]={"parameter":observe(p),"gradient":observe(g),"buffer":None if current_buffer is None else observe(current_buffer)}
   if a.backend=="native":
    opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
    if buffer is not None and all(x is not buffer for x in objects):objects.append(buffer)
   else:opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
   row["steps"].append({"parameter":observe(p),"gradient":observe(g),"buffer":None if buffer is None else observe(buffer)})

  if a.backend=="native":
   p.grad=None
   for t in reversed(objects):
    if not t._released:t.release()
   row["audit"]=s.audit()
  row["status"]="PASS_EXECUTION"
 except Exception as e:
  row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"traceback":traceback.format_exc()}
  current_buffer=opt.state.get(p,{}).get("momentum_buffer");row["after_error"]={"parameter":observe(p),"gradient":observe(g),"buffer":None if current_buffer is None else observe(current_buffer)}
 finally:
  if s is not None:
   try:s.close()
   except Exception as e:row["close_error"]=repr(e);row["status"]="FAIL"
 rows.append(row)
result={"backend":a.backend,"torch_version":getattr(ht,"__version__",None),"cases":rows,"executed":len(rows),"succeeded":sum(r["status"]=="PASS_EXECUTION"for r in rows)}
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"report":str(O/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"executed":len(rows),"succeeded":result["succeeded"]}))
sys.exit(0 if result["succeeded"]==len(rows)else 1)
