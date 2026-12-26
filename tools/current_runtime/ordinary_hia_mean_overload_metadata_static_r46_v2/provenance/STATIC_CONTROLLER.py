import ast,hashlib,json,os,stat,sys,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);reads={}
def read(e):
 p=Path(e["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode) and s.st_nlink==1;b=f.read();t=os.fstat(f.fileno())
  assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p);reads[str(p)]=pin(b);return b
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def module(n,e):
 m=types.ModuleType(n);m.__file__=e["path"];exec(compile(read(e),m.__file__,"exec"),m.__dict__);return m
M=module("build",q["code"]["build.py"]);C=module("CFG",q["code"]["HIA_CFG.py"]);T=module("transform",q["code"]["TRANSFORM.py"]);V=module("verifier",q["code"]["INDEPENDENT_VERIFIER.py"])
assert M.LIMITS==q["limits"]
H=json.loads(read(q["unprojected_handoff"]));R=json.loads(read(H["report"]))
assert H["status"]=="STATIC_CANDIDATE_ONLY" and R["status"]=="PASS_NATIVE_MEAN_OVERLOAD_CANDIDATE_STATIC_PREPARATION"
candidate=read(H["files"]["owner"]["after"]);after,projection=T.transform(C,candidate);effects=V.verify(C,candidate,after)
assert T.inverse(after,projection)==candidate and effects["status"]=="PASS_ALL_BLOCK_PARAMETER_PROJECTIONS"
before=read(q["published_projection_source"]);A=M.parse_source(before,unit=True);B=M.parse_source(after,unit=True)
for k in("signatures","imports","exports","functions"):assert A[k]==B[k]
assert list(A["definitions"])==list(B["definitions"])
changed=[n for n in A["definitions"]if A["definitions"][n]!=B["definitions"][n]]
assert set(changed)=={"f32_multiaxis_reduce_nograd_r46_v1","native_f32_owned_graph_query_r46_v1"}
for name in A["definitions"]:
 if name not in changed:assert A["definitions"][name]==B["definitions"][name]
assert len(B["signatures"])==244 and B["functions"]==116 and len(after)<=M.LIMITS["source_bytes"] and B["blocks"]<=M.LIMITS["blocks"] and B["instructions"]<=M.LIMITS["instructions"]
owner=C.owner(after)
for f in owner["definitions"]:
 assert len(f["blocks"])<=M.LIMITS["blocks_per_function"] and all(len(b["params"])<=M.LIMITS["parameters"]for b in f["blocks"])
cb=read(H["files"]["client"]["before"]);ca=read(H["files"]["client"]["after"]);compile(ca,"candidate/_tensor.py","exec")
edits=[dict(label="whole function "+n,before=A["definitions"][n].decode(),after=B["definitions"][n].decode())for n in changed]
plan={"schema":"heptatorch.r46.mean-overload-after-published-dead-parameters.v2","owner":{"before":pin(before),"after":pin(after),"edits":edits},"client":q["client_plan"]}
for name,old,new in(("owner",before,after),("client",cb,ca)):
 v=old.decode()
 for e in plan[name]["edits"]:
  assert v.count(e["before"])==1;v=v.replace(e["before"],e["after"],1)
 assert v.encode()==new
 for e in reversed(plan[name]["edits"]):
  assert v.count(e["after"])==1;v=v.replace(e["after"],e["before"],1)
 assert v.encode()==old
files={}
for name,old,new in(("owner",before,after),("client",cb,ca)):
 ext="hepta" if name=="owner"else"py";files[name]={"before":put(name+".before."+ext,old),"after":put(name+".after."+ext,new)}
inverse=put("WHOLE_SOURCE_AND_CLIENT_FORWARD_INVERSE.json",{"plan":plan,"whole_before":{"owner":before.decode(),"client":cb.decode()},"whole_after":{"owner":after.decode(),"client":ca.decode()},"complete_forward_and_reverse":True})
pr=put("CANDIDATE_DEAD_PARAMETER_PROJECTION.json",projection);ef=put("ALL_OPERATION_BYTES_AND_CONTROL_EQUIVALENCE.json",effects)
rp=put("REPORT.json",{"status":"PASS_NATIVE_MEAN_OVERLOAD_CANDIDATE_STATIC_PREPARATION","changed_HIA_functions":changed,"unchanged_HIA_functions":114,"function_ABI_and_import_export_declarations_unchanged":True,"owner_before":pin(before),"owner_after":pin(after),"owner_counts_before":{k:A[k]for k in("functions","blocks","instructions")},"owner_counts_after":{k:B[k]for k in("functions","blocks","instructions")},"signatures":244,"changed_python_functions":R["changed_python_functions"],"added_python_properties":R["added_python_properties"],"other_python_functions_whole_unchanged":R["other_python_functions_whole_unchanged"],"limits":M.LIMITS,"external_calls_before":sum(t.decode()in A["imports"]for d in A["definitions"].values()for t in M.CALL.findall(d)),"external_calls_after":sum(t.decode()in B["imports"]for d in B["definitions"].values()for t in M.CALL.findall(d)),"files":files,"whole_inverse":inverse,"projection":pr,"independent_projection_effects":ef,"projection_removed_parameters":projection["removed_parameters"],"unprojected_candidate_handoff":q["unprojected_handoff"],"published_baseline_source":q["published_projection_source"],"native_omitted_tag_requires_keepdim_zero":True,"actual_compile":None,"actual_source":None,"actual_cold":None,"actual_native":None,"reference_probe":None})
controller=put("CONTROLLER.py",q["program"].encode());request=put("REQUEST.json",q);inputs=put("INPUTS.json",reads)
for p,e in reads.items():assert pin(Path(p).read_bytes())==e
hp=put("HANDOFF.json",{"status":"STATIC_CANDIDATE_ONLY","report":rp,"controller":controller,"request":request,"inputs":inputs,"files":files,"whole_inverse":inverse,"projection":pr,"independent_projection_effects":ef,"unprojected_candidate_handoff":q["unprojected_handoff"],"actual_compile":None,"actual_source":None,"actual_cold":None,"actual_native":None})
print(json.dumps({"status":"PASS_MEAN_OVERLOAD_AFTER_DEAD_PARAMETER_PROJECTION_STATIC","handoff":hp,"report":rp,"source_after":files["owner"]["after"],"removed_parameters":projection["removed_parameters"]},sort_keys=True))
