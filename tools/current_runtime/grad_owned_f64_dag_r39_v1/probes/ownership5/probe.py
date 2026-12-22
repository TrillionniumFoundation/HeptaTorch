import argparse,hashlib,importlib,importlib.util,json,sys
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument("--profile",type=Path,required=True);parser.add_argument("--plan",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1");out=args.output;out.mkdir(exist_ok=False)
def js(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b)
source=Path(__file__).read_bytes()
profile=json.loads(args.profile.read_bytes());runner_path=root/"frozen-v2/source/runner.py";spec=importlib.util.spec_from_file_location("reader",runner_path);reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader);watch={}
for name,pin in profile["modules"].items():
 _,r=reader.read(Path(profile["bindings"])/name,pin);watch[r["path"]]=r
for pin in profile["products"].values():
 _,r=reader.read(Path(pin["path"]),pin);watch[r["path"]]=r
plan=[{"id":"back1-get1","backwards":1,"getters":1},{"id":"back1-get2","backwards":1,"getters":2},{"id":"back1-get3","backwards":1,"getters":3},{"id":"back2-get1","backwards":2,"getters":1},{"id":"back2-get2","backwards":2,"getters":2}]
actual=json.loads(args.plan.read_bytes());assert actual==plan
for path in(args.profile,args.plan,Path(__file__),runner_path):
 _,row=reader.read(path);watch[row["path"]]=row
put(out/"plan.json",js(plan));put(out/"inputs-before.json",js(watch));put(out/"run.py",source)
sys.path.insert(0,str(Path(profile["bindings"]).parent));api=importlib.import_module("heptatorch");rows=[];image=profile["products"]["image"]
for case in plan:
 d=out/"traces"/case["id"]
 with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=d)as session:
  t=session.from_bytes(bytes.fromhex("0000803f00000040"),(2,),dtype=api.float32,requires_grad=True);seed=session.from_bytes(bytes.fromhex("0000803f0000803f"),(2,),dtype=api.float32)
  for i in range(case["backwards"]):t.backward(seed,retain_graph=i+1<case["backwards"])
  getters=[];first=None
  for i in range(case["getters"]):
   g=t.grad
   if first is None:first=g
   getters.append({"index":i,"same_python_object":g is first,"handle":str(g._handle),"version":g.metadata().version,"logical_hex":g.to_bytes().hex()})
  audit_before=session.audit();handles=[("gradient",first._handle),("seed",seed._handle),("leaf",t._handle)]
  first.release();seed.release();t.release();audit_after=session.audit();revoked=[]
  for name,handle in handles:
   try:session.native.command(96,handle,0);revoked.append({"label":name,"status":"LIVE"})
   except api.NativeError as e:revoked.append({"label":name,"status":"REJECTED","native_status":e.status})
 row={**case,"getters_observed":getters,"audit_before":audit_before,"audit_after":audit_after,"revocation":revoked,"transport":reader.protocol(d)};rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
after={}
for path,old in watch.items():
 _,r=reader.read(Path(path),old);assert r==old;after[path]=r
put(out/"inputs-after.json",js(after));put(out/"report.json",js({"schema":"heptatorch.gradient-owned-reference-control5.r38.v1","status":"COMPLETE_ACTUAL_NATIVE_OWNERSHIP_OBSERVATIONS","cases":rows,"native_image":image,"whole_source_bytes_and_nine_fields_unchanged":True,"Torch_executed":False,"native_sessions":5,"automatic_retry":False,"old2080_unchanged":True}))
