import argparse,importlib,importlib.util,json,sys
from pathlib import Path
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
p=argparse.ArgumentParser();p.add_argument("--profile",type=Path,required=True);p.add_argument("--plan",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1");out=a.output;out.mkdir(parents=True,exist_ok=False)
runner_path=root/"frozen-v2/source/runner.py";spec=importlib.util.spec_from_file_location("reader",runner_path);reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
raw,pr=reader.read(a.profile);profile=json.loads(raw);watch={pr["path"]:pr};raw,pl=reader.read(a.plan);plan=json.loads(raw);watch[pl["path"]]=pl
assert len(plan)==13 and len({c["id"]for c in plan})==13
for path in(Path(__file__),runner_path):
 _,r=reader.read(path);watch[r["path"]]=r
for name,pin in profile["modules"].items():
 _,r=reader.read(Path(profile["bindings"])/name,pin);watch[r["path"]]=r
for pin in profile["products"].values():
 _,r=reader.read(Path(pin["path"]),pin);watch[r["path"]]=r
put(out/"inputs-before.json",js(watch));put(out/"plan.json",js(plan))
sys.path.insert(0,str(Path(profile["bindings"]).parent));api=importlib.import_module("heptatorch");rows=[];image=profile["products"]["image"]
for case in plan:
 d=out/"traces"/case["id"];held=[];events=[];revoked=[];errors=[]
 def own(label,t):
  if not any(v is t for _,v in held):held.append((label,t))
  return t
 with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=d)as session:
  try:
   dtype=getattr(api,case["dtype"]);shape=tuple(case["shape"]);ctor=case["constructor"]
   if ctor=="from_bytes":base=own("base",session.from_bytes(bytes.fromhex("0000803f00000040"),shape,dtype=dtype,requires_grad=True))
   elif ctor=="tensor":base=own("base",session.tensor([1,2],dtype=dtype,requires_grad=True))
   elif ctor=="full":base=own("base",session.full(shape,2,dtype=dtype,requires_grad=True))
   elif ctor=="ones":base=own("base",session.ones(shape,dtype=dtype,requires_grad=True))
   elif ctor=="zeros":base=own("base",session.zeros(shape,dtype=dtype,requires_grad=True))
   else:raise AssertionError("fixed constructor")
   target=case["target"]
   if target=="leaf":t=base
   elif target=="scan":t=own("target",base.cumsum(0))
   elif target=="clone":t=own("target",base.clone())
   elif target=="transpose":t=own("target",base.transpose(0,1))
   elif target=="mul":t=own("target",base*base)
   elif target=="sum":t=own("target",base.sum())
   else:raise AssertionError("fixed target")
   if target!="leaf":t.retain_grad()
   seed=own("seed",session.ones(tuple(t.shape),dtype=dtype));t.backward(seed)
   first=None
   for i in range(2):
    g=t.grad
    if g is None:raise AssertionError("fixed retained gradient absent")
    if first is None:first=own("gradient",g)
    else:own("second_gradient",g)
    events.append({"index":i,"same_python_object":g is first,"handle":str(g._handle),"version":g.metadata().version,"logical_hex":g.to_bytes().hex(),"rankn":g._rankn})
   audit_before=session.audit()
  except Exception as e:
   errors.append({"stage":"body","type":type(e).__name__,"message":str(e)});audit_before=session.audit()
  for label,t in reversed(held):
   handle=t._handle
   try:t.release();events.append({"stage":"release","label":label,"handle":str(handle),"status":"RETURNED"})
   except Exception as e:errors.append({"stage":"release:"+label,"type":type(e).__name__,"message":str(e)})
   revoked.append((label,handle))
  audit_after=session.audit();checks=[]
  for label,handle in revoked:
   try:
    row=session.native.command(96,handle,0);checks.append({"label":label,"handle":str(handle),"status":"LIVE","value":str(row.value),"payload_hex":row.payload.hex()})
   except api.NativeError as e:checks.append({"label":label,"handle":str(handle),"status":"REJECTED","native_status":e.status})
 row={"case":case,"events":events,"errors":errors,"audit_before":audit_before,"audit_after":audit_after,"revocation":checks,"transport":reader.protocol(d)};rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
after={}
for path,old in watch.items():
 _,r=reader.read(Path(path),old);assert r==old;after[path]=r
put(out/"inputs-after.json",js(after));put(out/"report.json",js({"schema":"heptatorch.gradient-reference-constructor-control13.r38.v1","status":"COMPLETE_ACTUAL_NATIVE_OWNERSHIP_OBSERVATIONS","cases":rows,"native_image":image,"whole_source_bytes_and_nine_fields_unchanged":True,"Torch_executed":False,"native_sessions":len(rows),"automatic_retry":False,"old2080_and_ownership5_unchanged":True,"not_a_numerical_qualification":True}))
