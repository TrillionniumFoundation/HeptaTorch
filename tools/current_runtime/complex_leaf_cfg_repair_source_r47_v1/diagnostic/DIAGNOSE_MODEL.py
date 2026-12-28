import copy,hashlib,json,pathlib,resource,signal,sys,time,traceback,types,zlib
P=pathlib.Path;root=P("/home/qq/HeptaTorch-work/r47-complex-leaf-cfg-repair-precision-v1");here=root/"controls-v1";out=root/"model-comparison-diagnostic-v1"
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("60 second readonly model diagnostic")));signal.alarm(60)
raw=(here/"COMMON_SOURCE.original.py").read_bytes()
assert len(raw)==24886 and hashlib.sha256(raw).hexdigest()=="e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"
U=types.ModuleType("_cfg_diag_common");exec(compile(raw,"COMMON_SOURCE.original.py","exec"),U.__dict__);need,pin,read,enc,write=U.need,U.pin,U.read,U.enc,U.write
need(not out.exists(),"fresh diagnostic");out.mkdir();inputs={}
def take(path):
 b=read(path);inputs[str(path)]=pin(b);return b
R=dict(schema="r47.cfg-model-comparison-diagnostic.v1",status="STARTING",compiler_executed=False,native_executed=False,source_gate_executed=False,started_time_ns=time.time_ns())
try:
 cfg=json.loads(take(here/"FIXED_INPUTS.json"));files={}
 for n,e in cfg["files"].items():
  b=take(here/n);need(pin(b)==e,"whole control "+n);files[n]=b
 S=json.loads(files["SPEC.json"]);O=json.loads(files["MODEL_OWNER_EFFECTIVE_SPEC.original.json"])
 packed=files["PARENT_COMPLETE_MODELS.json.zlib"];old_models=json.loads(zlib.decompress(packed));old=old_models["owner"]
 runtime=take(root/"proposal-v1/candidate/source82/tools/current_runtime/source/runtime.hepta")
 newleaf=S["after"]["whole_utf8"].encode();need(runtime.count(newleaf)==1,"new actual leaf")
 adjusted=copy.deepcopy(O);adjusted["new_helpers"][S["function"]].update(text=newleaf.decode(),**pin(newleaf))
 baseline=runtime
 for row in adjusted["functions"].values():
  a=row["after"]["text"].encode();b=row["before"]["text"].encode();need(baseline.count(a)==1,"whole function inverse");baseline=baseline.replace(a,b,1)
 for row in adjusted["new_helpers"].values():
  a=row["text"].encode();need(baseline.count(a)==1,"whole helper inverse");baseline=baseline.replace(a,b"",1)
 need(pin(baseline)==O["parent_runtime"]==old["runtime"],"exact complete baseline")
 M=types.ModuleType("_cfg_diag_model");exec(compile(files["OWNER_MODEL.py"],"OWNER_MODEL.py","exec"),M.__dict__)
 new=M.verify(baseline,enc(adjusted),files["SOURCE_MODEL.original.py"],files["ACTUAL_CASE991_SNAPSHOT.json"],files["ACTUAL_CASE991_WIRE.json"],files["ACTUAL_NAMED_CASES.json"])
 need(new["status"]==old["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","original model complete PASS")
 comparable=copy.deepcopy(new);comparable["spec"]=old["spec"];comparable["new_helpers"][S["function"]]=old["new_helpers"][S["function"]];comparable["complete_real_helpers"][S["function"]]=old["complete_real_helpers"][S["function"]]
 def diff(a,b,path,rows):
  if type(a)is not type(b):rows.append(dict(path=path,kind="type",before_type=type(a).__name__,after_type=type(b).__name__,before_json=pin(enc(a)),after_json=pin(enc(b))));return
  if isinstance(a,dict):
   if set(a)!=set(b):rows.append(dict(path=path,kind="keys",before=sorted(a),after=sorted(b)))
   for k in a.keys()&b.keys():diff(a[k],b[k],path+[k],rows)
  elif isinstance(a,(list,tuple)):
   if len(a)!=len(b):rows.append(dict(path=path,kind="length",before=len(a),after=len(b)))
   for i,(x,y)in enumerate(zip(a,b)):diff(x,y,path+[i],rows)
  elif a!=b:rows.append(dict(path=path,kind="value",before=a,after=b))
 differences=[];diff(old,comparable,[],differences)
 normalized=json.loads(enc(comparable));nd=[];diff(old,normalized,[],nd)
 complete=enc(dict(original=old,candidate=new,projected=comparable));cp=write(out/"COMPLETE_MODEL_COMPARISON.json.zlib",zlib.compress(complete,9))
 R.update(status="COMPLETE_MODEL_COMPARISON_DIAGNOSTIC",model_status=new["status"],direct_equal=old==comparable,normalized_equal=old==normalized,all_raw_differences=differences,all_normalized_differences=nd,complete=dict(file=cp,decoded=pin(complete)),all_inputs=inputs)
except BaseException as e:R.update(status="FAIL_MODEL_COMPARISON_DIAGNOSTIC",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 signal.alarm(0);R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
 print(json.dumps(dict(status=R["status"],report=rp,direct_equal=R.get("direct_equal"),normalized_equal=R.get("normalized_equal"),differences=R.get("all_raw_differences"),normalized_differences=R.get("all_normalized_differences"),error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="COMPLETE_MODEL_COMPARISON_DIAGNOSTIC"else 1)
