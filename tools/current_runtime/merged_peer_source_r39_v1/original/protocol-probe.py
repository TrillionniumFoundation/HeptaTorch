import importlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1");out=root/"warning-protocol-v1";out.mkdir(exist_ok=False);cfg=json.load(sys.stdin)
spec=importlib.util.spec_from_file_location("fixed_reader",root/"frozen-v2/source/runner.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.put(out/"plan.json",m.js(cfg["plan"]));m.put(out/"probe.py",cfg["source"].encode());m.put(out/"request.json",m.js(cfg))
watch={}
def bind(p,pin=None):
 b,row=m.read(p,pin);watch[str(p)]=row;return b
profile=json.loads(bind(root/"frontend-warning-v1/profile.json",{"bytes":3329,"sha256":"1e58f61fdd90179857f3841d7e49e9284d7405fffeab9b060ad27e7d3c326b59"}))
for name,p in profile["modules"].items():bind(Path(profile["bindings"])/name,p)
for p in profile["products"].values():bind(Path(p["path"]),p)
sys.path.insert(0,str(Path(profile["bindings"]).parent));api=importlib.import_module("heptatorch")
assert api.MAX_BODY_BYTES==cfg["plan"]["transport_body_limit"]
image=profile["products"]["image"];results=[];held=[];all_released=[];cleanups=[]
def result(case,**data):
 row={"id":case,"status":"PASS",**data};results.append(row);m.put(out/"results"/(case+".json"),m.js(row))
def own(label,t):
 held.append((label,t));return t
def query(session):
 r=session.native.command(60133);assert r.opcode==60133
 return r.value,r.payload
def reject(session,expected,commands):
 try:session.native.request(commands)
 except api.NativeError as e:
  assert e.status==expected,(e.status,expected);return e.status
 raise AssertionError("request unexpectedly succeeded")
def metadata(t):
 v=t.metadata()
 return {"shape":list(v.shape),"strides":list(v.strides),"storage_id":v.storage_id,"version_id":v.version_id,"version":v.version,"offset":v.storage_offset_bytes,"capacity":v.storage_bytes,"logical_hex":t.to_bytes().hex()}
def zero_leaf(s,prefix):
 r=own(prefix+"-root",s.ones((24,),dtype=api.float32))
 v=own(prefix+"-view",r.as_strided((1,3),(0,1),0))
 x=own(prefix+"-leaf",v.detach().requires_grad_(True))
 g=own(prefix+"-seed",s.ones((1,3),dtype=api.float32));return x,g
def release_all(s):
 rows=[]
 while held:
  label,t=held.pop();h=t._handle;t.release();rows.append({"label":label,"handle":h});all_released.append((label,h))
 assert s.audit()
 for row in rows:assert reject(s,1,[(96,row["handle"],0)])==1
 cleanups.append(rows);return rows
try:
 with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=out/"trace")as s:
  assert query(s)==(0,b"");result("initial-empty",value=0,payload_bytes=0)
  for operand in range(7):
   fields=[0]*7;fields[operand]=1;reject(s,7,[(60133,*fields)]);assert query(s)==(0,b"")
  result("each-reserved-operand-empty",rejections=7,native_status=7)
  x,g=zero_leaf(s,"normal")
  r=s.native.command(57,x._handle,g._handle,1);assert r.payload==b""and query(s)==(0,b"");result("first-backward-empty")
  s.native.command(57,x._handle,g._handle,1);event=query(s);assert event[0]==1 and len(event[1])==144
  expected=(2,2,1,3,0,0,0,1,0,0,1,3,0,0,0,1,0,0)
  assert struct.unpack("<18Q",event[1])==expected
  result("second-backward-snapshot",value=event[0],payload_hex=event[1].hex())
  before=metadata(x);storage=s.native.command(96,x._handle,3)
  for i in range(3):assert query(s)==event
  assert metadata(x)==before and s.native.command(96,x._handle,3)==storage and s.audit()
  result("repeat-read-only",reads=3,metadata_unchanged=True,storage_public_query_unchanged=True)
  for operand in range(7):
   fields=[0]*7;fields[operand]=1;reject(s,7,[(60133,*fields)]);assert query(s)==event
  result("each-reserved-operand-event",rejections=7,native_status=7,snapshot_unchanged=True)
  rows=s.native.request([(60133,)]*5957)
  assert len(rows)==5957 and all((r.value,r.payload)==event for r in rows)
  assert 32+sum(32+len(r.payload)for r in rows)==1048464 and query(s)==event
  result("max-fitting-event-responses",records=len(rows),response_body_bytes=1048464)
  reject(s,3,[(60133,)]*5958);assert query(s)==event and metadata(x)==before and s.audit()
  result("one-more-event-response",records=5958,native_status=3,snapshot_unchanged=True,atomic_metadata_unchanged=True)
  reject(s,1,[(57,0,0,0)]);assert query(s)==event
  result("ordinary-invalid-backward-atomic-rollback",native_status=1,snapshot_unchanged=True)
  grad=own("normal-gradient",x.grad);assert grad is not None
  released=release_all(s);assert query(s)==event
  result("snapshot-after-all-original-objects-released",released=len(released),snapshot_unchanged=True)
  y,seed=zero_leaf(s,"partial")
  r=s.native.command(58,y._handle,seed._handle,1);assert r.value==0 and len(r.payload)==32 and query(s)==(0,b"")
  result("success-partial-backward-clears-prior-event",payload_bytes=32,query_value=0)
  r=s.native.command(58,y._handle,seed._handle,1);assert r.value==0 and len(r.payload)==32 and query(s)==event
  result("partial-second-backward-event",payload_bytes=32,event_bytes=144)
  z=own("compliant-leaf",s.ones((3,),dtype=api.float32).requires_grad_(True));zg=own("compliant-seed",s.ones((3,),dtype=api.float32))
  s.native.command(57,z._handle,zg._handle,1);assert query(s)==(0,b"")
  result("compliant-normal-backward-clears-prior-event",query_value=0)
  own("partial-gradient",y.grad);own("compliant-gradient",z.grad);release_all(s);assert query(s)==(0,b"")and s.audit()
  result("complete-audit-and-released-handles",released=len(all_released),native_status=1,audit=True)
 assert [r["id"]for r in results]==[r["id"]for r in cfg["plan"]["tests"]]
 transport=m.protocol(out/"trace")
 for path,row in watch.items():assert m.read(Path(path),row)[1]==row
 report={"schema":"heptatorch.gradient-layout-event.protocol-boundaries.r39.v1","status":"PASS","cases":len(results),"results":results,"transport":transport,"all_input_bytes_nine_fields_unchanged":True,"plan":m.read(out/"plan.json")[1],"probe":m.read(out/"probe.py")[1],"native_image":image,"declaration_based_protocol_checks":True,"Torch_oracle_claim":False,"full_pytorch_rewrite_complete":False}
 m.put(out/"inputs.json",m.js(watch));m.put(out/"report.json",m.js(report));print(json.dumps({"report":m.read(out/"report.json")[1],"cases":len(results),"transport":transport},sort_keys=True),flush=True)
except BaseException:
 m.put(out/"failure.json",m.js({"completed":len(results),"traceback":traceback.format_exc(),"results":results,"cleanup":cleanups}));raise
