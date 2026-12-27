"""Prepare exact client delta and replay only frozen warning contracts; no native or Torch."""
import ast,base64,contextlib,dataclasses,hashlib,importlib.util,json,math,os,pathlib,stat,sys,threading,time,traceback,types,warnings,zlib
P=pathlib.Path
CFG=json.loads(P(sys.argv[1]).read_bytes());D=P(sys.argv[2]);D.mkdir(exist_ok=False)
READS={};RAW={};OUT={"schema":"r47.complex32-warning-client-source-model.v1","status":"RUNNING","native_executed":False,"torch_executed":False,"roles":{}}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def pmeta(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not p.is_symlink()
 with p.open("rb")as f:
  a=pmeta(os.fstat(f.fileno()));assert stat.S_ISREG(a["st_mode"])and a["st_nlink"]==1
  b=f.read();assert a==pmeta(os.fstat(f.fileno()))==pmeta(p.stat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 READS[str(p)]={"pin":e,"physical":a};RAW[str(p)]=b;return b
def put(rel,obj):
 b=obj if isinstance(obj,bytes)else enc(obj);p=D/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def audit(event,args):
 if event.startswith(("subprocess.","socket.","ctypes.dlopen"))or event in("os.system","os.exec","os.posix_spawn","pty.spawn"):raise RuntimeError("source model forbids native/network: "+event)
sys.addaudithook(audit)
def defs(src):
 t=ast.parse(src);out={}
 def walk(nodes,prefix=""):
  for n in nodes:
   if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
    key=prefix+n.name
    if not isinstance(n,ast.ClassDef):out[key]=ast.get_source_segment(src,n)
    walk(n.body,key+".")
 walk(t.body);return out
def module_at(name,root):
 pkg=types.ModuleType(name);pkg.__path__=[str(root/"heptatorch")];sys.modules[name]=pkg
 s=importlib.util.spec_from_file_location(name+"._tensor",root/"heptatorch/_tensor.py")
 m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def normal(x):
 if x is None or type(x)in(bool,int,float,str):return x
 if isinstance(x,(bytes,bytearray,memoryview)):return {"bytes_hex":bytes(x).hex()}
 if isinstance(x,(tuple,list)):return [normal(v)for v in x]
 if isinstance(x,dict):return {str(k):normal(v)for k,v in x.items()}
 if dataclasses.is_dataclass(x):return normal(dataclasses.asdict(x))
 raise TypeError(("unexpected command model input",type(x).__name__))
def call_from(m,data,shape,dtype,requires_grad=False):
 calls=[];gate=threading.RLock()
 native=types.SimpleNamespace(request=lambda xs:(calls.append(normal(xs))or[7]))
 fake=types.SimpleNamespace(_gate=gate,native=native,_wrap=lambda row,rankn:(calls.append({"wrap":row,"rankn":rankn})or"MODEL_LITERAL"))
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:value=m.TensorSession.from_bytes(fake,data,shape,dtype=dtype,requires_grad=requires_grad);error=None
  except Exception as e:value=None;error={"type":type(e).__name__,"message":str(e)}
 return {"value":value,"error":error,"warnings":[{"type":type(w.message).__name__,"message":str(w.message)}for w in ws],"commands":calls}
def call_export(m,v,warning_mode="always",native_error=None):
 gate=threading.RLock();calls=[];data=bytes.fromhex(v["raw_hex"]);dtype=m.bool_dtype if v["dtype"]=="torch.bool"else getattr(m,v["dtype"].removeprefix("torch."))
 meta=types.SimpleNamespace(dtype=dtype,shape=tuple(v["shape"]),strides=tuple(v["strides"]),numel=math.prod(v["shape"]))
 def values():
  with gate:
   calls.append("original-values")
   if native_error is not None:raise native_error
   return meta,data
 fake=types.SimpleNamespace(_values=values)
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter(warning_mode)
  try:value=m.Tensor.to_bytes(fake);error=None
  except Exception as e:value=None;error={"type":type(e).__name__,"message":str(e)}
 return {"data":None if value is None else value.hex(),"error":error,"warnings":[{"type":type(w.message).__name__,"message":str(w.message)}for w in ws],"calls":calls,"gate_unlocked_after":not gate._is_owned()}
def captures(x,path=""):
 if isinstance(x,dict):
  if "kind"in x and "warnings"in x:yield path,x
  for k,v in x.items():
   if k!="warnings":yield from captures(v,path+"/"+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from captures(v,path+"/"+str(i))
def snapshots(x):
 if isinstance(x,dict):
  if "kind"in x and "warnings"in x:return
  if {"dtype","shape","strides","raw_hex"}<=set(x):yield x;return
  for v in x.values():yield from snapshots(v)
 elif isinstance(x,list):
  for v in x:yield from snapshots(v)
def main():
 ib=read(CFG["parent_index"]);I=json.loads(ib)
 source={k:read(e)for k,e in I["source82"].items()};assert len(source)==82
 groups={};candidate={};inverse={}
 for role,key in(("client14","client14"),("canonical-client14","canonical_client14")):
  spec=CFG["edits"][role];group={};inv={};oldgroup={};assert len(I[key])==14
  for rel,e in I[key].items():
   old=read(e);after=old
   if rel=="heptatorch/_tensor.py":
    assert pin(old)=={k:spec["before"][k]for k in("bytes","sha256")}
    text=old.decode()
    for edit in spec["edits"]:
     assert text.count(edit["before_utf8"])==1
     text=text.replace(edit["before_utf8"],edit["after_utf8"],1)
    after=text.encode();assert pin(after)=={k:spec["after"][k]for k in("bytes","sha256")}
    back=text
    for edit in reversed(spec["edits"]):
     assert back.count(edit["after_utf8"])==1
     back=back.replace(edit["after_utf8"],edit["before_utf8"],1)
    assert back.encode()==old
    a,b=defs(old.decode()),defs(text);assert set(a)==set(b)
    changed=[name for name in a if a[name]!=b[name]]
    assert sorted(changed)==["Tensor.to_bytes","TensorSession.from_bytes"],changed
    for name in("_warn_storage_allocation","_warn_transpose_once","set_warn_always","is_warn_always_enabled","Tensor._values"):
     assert a[name]==b[name]
    compile(after,e["path"],"exec")
   out=put("candidate/"+role+"/"+rel,after);group[rel]=out;oldgroup[rel]=e
   inv[rel]={"before":e,"after":out,"whole_before_utf8":old.decode(),"whole_after_utf8":after.decode()}
  groups[key]=group;inverse[key]=inv;candidate[role]=D/"candidate"/role
  assert sum(inv[x]["before"]["sha256"]!=inv[x]["after"]["sha256"]for x in inv)==1
 current={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count","limits")}
 current.update(schema="r47.complex32-warning-client-source.v1",status="CLIENT_SOURCE_ONLY",parent_index=CFG["parent_index"],source82=I["source82"],**groups,actual_native=None,actual_cold=None)
 ip=put("STATIC_SOURCE_INDEX.json",current)
 inv={"schema":"r47.complex32-warning-client28-complete-inverse.v1","before_index":I,"after_index":current,"source82_unchanged":True,"groups":inverse,"whole_forward_inverse":True}
 invb=enc(inv);invp=put("COMPLETE_CLIENT28_INVERSE.json.zlib",zlib.compress(invb,9))
 sp=put("PATCH_SPEC.json",{"schema":"r47.complex32-warning-client-two-methods.v1","parent_index":CFG["parent_index"],"reference_controller":CFG["reference_controller"],"edits":CFG["edits"],"source82_unchanged":True,"other26_clients_unchanged":True,"native_request_order_unchanged":True,"warning_sites_unchanged":True,"scope":"Source candidate only; no new native result."})
 cases=json.loads(read(CFG["cases"]));wants=json.loads(read(CFG["expected"]));observed={role:json.loads(read(e))for role,e in CFG["observations"].items()}
 assert len(cases)==len(wants)==318 and observed["canonical"]==observed["matching"]
 ids=[c["id"]for c in cases];assert len(set(ids))==318
 for xs in(wants,*observed.values()):assert [r["case_id"]for r in xs]==ids
 custody=json.loads(read(CFG["custody"]));ns={};exec(compile(custody["whole_original_diff"],"<original strict comparer>","exec"),ns)
 computed=[{"case":c,"fields":ns["diff"](w,g),"expected":w,"actual":g}for c,w,g in zip(cases,wants,observed["canonical"])if ns["diff"](w,g)]
 assert enc(computed)==read(CFG["differences"])
 assert len(computed)==83 and sum(len(x["fields"])for x in computed)==277
 reference=read(CFG["reference_controller"]).decode()
 assert "torch.frombuffer" in reference and "seed_raw_hex" in reference
 assert ".contiguous().reshape(-1).view(torch.uint8).tolist()"in reference
 OUT["original_counts"]={"observed":318,"matched":235,"mismatched":83,"fields":277}
 OUT["source_index"]=ip;OUT["spec"]=sp;OUT["full_client_inverse"]={"file":invp,"codec":"zlib","decoded":pin(invb)}
 OUT["scope"]="Original records replayed in a pure client model; no revised native qualification."
 role_models={}
 for role,obskey in(("client14","matching"),("canonical-client14","canonical")):
  oldroot=P(CFG["edits"][role]["parent_path"]).parents[1]
  old=module_at("_c32_before_"+obskey,oldroot);new=module_at("_c32_after_"+obskey,candidate[role])
  old.set_warn_always(True);new.set_warn_always(True)
  def dtype(m,name):return m.bool_dtype if name.removeprefix("torch.")=="bool"else getattr(m,name.removeprefix("torch."))
  predictions={};facts=[];exports=0;literals=0
  for case,want,got in zip(cases,wants,observed[obskey]):
   cid=case["id"];wc=dict(captures(want));gc=dict(captures(got))
   for path,capture in gc.items():
    if path.endswith("/seed")or capture["kind"]!="value":continue
    ss=list(snapshots(capture.get("value")))
    if not ss:continue
    bw=[];nw=[];models=[]
    for v in ss:
     vb=call_export(old,v);va=call_export(new,v)
     assert vb["error"]is None and va["error"]is None,(cid,path,"export model error",vb,va)
     assert vb["data"]==va["data"]==v["raw_hex"]and vb["calls"]==va["calls"]==["original-values"]
     assert vb["gate_unlocked_after"]and va["gate_unlocked_after"]
     bw+=vb["warnings"];nw+=va["warnings"];exports+=1
     models.append({"metadata":{k:v[k]for k in("dtype","shape","strides")},"before":vb["warnings"],"after":va["warnings"]})
    assert bw==capture["warnings"],(cid,path,"baseline snapshot warning mismatch",bw,capture["warnings"])
    assert path in wc and nw==wc[path]["warnings"],(cid,path,"candidate snapshot warning mismatch",nw,wc.get(path))
    predictions[(cid,path+"/warnings")]={"before":bw,"after":nw}
    if bw!=nw:facts.append({"case_id":cid,"path":path+"/warnings","models":models,"actual":capture["warnings"],"expected":wc[path]["warnings"],"candidate":nw})
   # Source import is a literal contract; view operations remain outside this model.
   args=(bytes.fromhex(case["raw_hex"]),case["base_shape"],case["source"],case["requires_grad"])
   a=call_from(old,args[0],args[1],dtype(old,args[2]),args[3]);b=call_from(new,args[0],args[1],dtype(new,args[2]),args[3])
   assert a["commands"]==b["commands"]and a["error"]==b["error"]and a["value"]==b["value"]
   assert a["warnings"]==b["warnings"],(cid,"half source warning regression")
   literals+=1
   for j,(seed,step)in enumerate(zip(case["backward"],got.get("backward",[]))):
    if "seed"not in step:continue
    data=bytes.fromhex(seed["seed_raw_hex"]);shape=seed["seed_shape"];name=seed["seed_dtype"]
    a=call_from(old,data,shape,dtype(old,name));b=call_from(new,data,shape,dtype(new,name))
    assert a["commands"]==b["commands"]and a["error"]==b["error"]and a["value"]==b["value"],(cid,j,"literal protocol regression")
    assert a["warnings"]==step["seed"]["warnings"],(cid,j,"baseline literal warning mismatch")
    expected=want["backward"][j]["seed"]["warnings"]
    assert b["warnings"]==expected,(cid,j,"new literal warning mismatch",b["warnings"],expected)
    path="/backward/"+str(j)+"/seed/warnings";predictions[(cid,path)]={"before":a["warnings"],"after":b["warnings"]};literals+=1
    if a["warnings"]!=b["warnings"]:facts.append({"case_id":cid,"path":path,"source":"original from_bytes method invoked with original seed bytes/shape/dtype","actual":a["warnings"],"expected":expected,"candidate":b["warnings"]})
  fields=[]
  for record in computed:
   for field in record["fields"]:
    if field["path"].endswith("/warnings"):
     key=(record["case"]["id"],field["path"]);assert key in predictions,key
     pred=predictions[key];assert pred["before"]==field["actual"]and pred["after"]==field["expected"],key
     fields.append({"case_id":key[0],"path":key[1],"actual":field["actual"],"expected":field["expected"],"candidate_model":pred["after"]})
  assert len(fields)==122 and len(facts)==122
  assert sum("/seed/warnings"in x["path"]for x in fields)==74
  assert sum("/output/warnings"in x["path"]for x in fields)==48
  # Semantic boundaries beyond the fixed population are source-model controls only.
  boundaries=[]
  shapes=[([],[],0),([0,3],[7,2],0),([1,6],[99,1],0),([2,1,3],[3,123,1],0),([2,3],[3,1],0),([3,2],[1,3],1),([6],[2],1)]
  for shape,strides,nwarn in shapes:
   v={"dtype":"torch.complex32","shape":shape,"strides":strides,"raw_hex":"00000000"*math.prod(shape)}
   new.set_warn_always(True);new._TRANSPOSE_WARNED.clear()
   row=call_export(new,v);assert row["error"]is None and len(row["warnings"])==nwarn
   boundaries.append({"test":"contiguous-logical-export","shape":shape,"strides":strides,"warning_count":nwarn,"row":row})
  for name in("float16","bfloat16","complex32","complex64","complex128","float32","float64","int64","bool"):
   for empty in(False,True):
    dt=dtype(new,name);raw=b""if empty else bytes(dt.itemsize*2);shape=[0]if empty else[2]
    new.set_warn_always(True);new._TRANSPOSE_WARNED.clear()
    row=call_from(new,raw,shape,dt)
    assert row["error"]is None and len(row["warnings"])==int(empty and name=="complex32"),(name,empty,row)
    boundaries.append({"test":"literal-allocation","dtype":name,"empty":empty,"row":row})
  for name in("uint8","int8","int16","int32","int64","bool"):
   dt0,dt1=dtype(old,name),dtype(new,name);raw=bytes(dt1.itemsize*2)
   a=call_from(old,raw,[2],dt0,True);b=call_from(new,raw,[2],dt1,True)
   assert a==b and b["error"]=={"type":"RuntimeError","message":"only Tensors of floating point dtype can require gradients"},(name,a,b)
   boundaries.append({"test":"original-integer-guard","dtype":name,"row":b})
  strided={"dtype":"torch.complex32","shape":[3,2],"strides":[1,3],"raw_hex":"00000000"*6}
  for always,count in((False,1),(True,3)):
   new.set_warn_always(always);new._TRANSPOSE_WARNED.clear()
   rows=[call_export(new,strided)for _ in range(3)]
   assert sum(len(r["warnings"])for r in rows)==count
   boundaries.append({"test":"warn-always-and-once","warn_always":always,"warning_count":count,"rows":rows})
  new.set_warn_always(False);new._TRANSPOSE_WARNED.clear()
  imported=call_from(new,bytes(24),[6],new.complex32);exported=call_export(new,strided)
  assert imported["warnings"]==[]and len(exported["warnings"])==1
  boundaries.append({"test":"nonempty-literal-does-not-consume-allocation-warning-once","import":imported,"export":exported})
  new.set_warn_always(True);new._TRANSPOSE_WARNED.clear()
  er=call_export(new,strided,"error");assert er["error"]and er["error"]["type"]=="UserWarning"and er["data"]is None
  boundaries.append({"test":"warning-error-propagates-after-read-only-export","row":er})
  er=call_export(new,strided,"error",RuntimeError("ORIGINAL_NATIVE_READ_FAILURE"))
  assert er["error"]=={"type":"RuntimeError","message":"ORIGINAL_NATIVE_READ_FAILURE"}and er["warnings"]==[]and er["calls"]==["original-values"]
  boundaries.append({"test":"original-native-read-error-priority","row":er})
  fp=put("models/"+obskey+"/ORIGINAL_WARNING_FIELD_REPLAY.json",{"all_original_cases":318,"fields":fields,"actual_native_observation_unchanged":True,"native_execution":False})
  bp=put("models/"+obskey+"/BOUNDARY_CONTROLS.json",boundaries)
  role_models[obskey]={"literal_calls":literals,"logical_exports":exports,"full_warning_fields":len(fields),"seed_warning_fields":74,"output_warning_fields":48,"boundary_controls":len(boundaries),"field_replay":fp,"boundary_report":bp,"native_request_serialization_equal":True,"original_values_calls_equal":True}
 assert role_models["canonical"]["literal_calls"]==role_models["matching"]["literal_calls"]
 for path,record in READS.items():
  assert pmeta(P(path).stat())==record["physical"],("input changed",path)
 OUT.update(status="PASS_CLIENT_SOURCE_AND_FROZEN_WARNING_MODEL",roles=role_models,input_files=len(READS),source82_unchanged=True,client28_complete_inverse=True,changed_client_files=2,unchanged_client_files=26,numerical_functions_and_comparer_unchanged=True,current_native_result={"matched":235,"cases":318,"mismatched":83,"fields":277,"new_native_run":None})
 OUT["input_readback"]=put("INPUT_READBACK.json",READS)
 rp=put("REPORT.json",OUT)
 h=put("HANDOFF.json",{"schema":"r47.complex32-warning-source-model-handoff.v1","status":OUT["status"],"source_index":ip,"source82_unchanged":True,"full_client_inverse":OUT["full_client_inverse"],"spec":sp,"report":rp,"candidate":str(D/"candidate"),"current_native_result":OUT["current_native_result"],"source_model_roles":role_models,"native_executed":False,"Torch_executed":False})
 print(json.dumps({"handoff":h,"report":rp,"roles":role_models,"native_executed":False},sort_keys=True))
 return 0
try:raise SystemExit(main())
except BaseException as e:
 if isinstance(e,SystemExit)and e.code==0:raise
 OUT.update(status="FAIL_CLIENT_SOURCE_MODEL",failure={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 put("FAILURE_REPORT.json",OUT)
 raise
