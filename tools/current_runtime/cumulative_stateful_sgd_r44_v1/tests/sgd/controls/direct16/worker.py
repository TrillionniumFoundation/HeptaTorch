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
rows=[]
for c in plan["cases"]:
 s=None;objects=[];row={"id":c["id"],"steps":[]}
 try:
  dtype=getattr(ht,c["dtype"])
  if a.backend=="native":
   s=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=O/(c["id"]+"-trace"));p=s.tensor(c["parameter"],dtype=dtype,requires_grad=True);objects.append(p);buffer=None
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
    o=c["options"];payload=struct.pack("<4d2Q",o["lr"],o["momentum"],o["dampening"],o["weight_decay"],int(o["nesterov"]),int(o["maximize"]));old=0 if buffer is None else buffer._handle
    response=s.native.request([(61130,2,p._handle,old,ht.Payload(payload,8))])[0]
    assert not response.payload
    if old:assert response.value==old
    elif response.value:buffer=s._wrap(response);objects.append(buffer)
   else:opt.step();buffer=opt.state.get(p,{}).get("momentum_buffer")
   row["steps"].append({"parameter":observe(p),"gradient":observe(g),"buffer":None if buffer is None else observe(buffer)})

  if a.backend=="native":
   p.grad=None
   for t in reversed(objects):
    if not t._released:t.release()
   row["audit"]=s.audit()
  row["status"]="PASS_EXECUTION"
 except Exception as e:row["status"]="FAIL";row["error"]={"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"traceback":traceback.format_exc()}
 finally:
  if s is not None:
   try:s.close()
   except Exception as e:row["close_error"]=repr(e);row["status"]="FAIL"
 rows.append(row)
result={"backend":a.backend,"torch_version":getattr(ht,"__version__",None),"cases":rows,"executed":len(rows),"succeeded":sum(r["status"]=="PASS_EXECUTION"for r in rows)}
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps({"report":str(O/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"executed":len(rows),"succeeded":result["succeeded"]}))
sys.exit(0 if result["succeeded"]==len(rows)else 1)
