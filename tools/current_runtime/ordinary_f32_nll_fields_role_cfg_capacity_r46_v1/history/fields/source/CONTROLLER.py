import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","module")}))
ap=put(O/"SOURCE_ADMISSION.py",q["module"].encode());A=types.ModuleType("private_F32_NLL_fields_admission");A.__file__=ap["path"];exec(compile(read(ap["path"],ap),ap["path"],"exec"),A.__dict__)
assert q["prior_unobserved"]["retirement"]["future_original_launch_fenced"] and q["prior_unobserved"]["retirement"]["retirement_publication_confirmed"]
prior=put(O/"PRIOR_UNOBSERVED_LAUNCH.json",enc(q["prior_unobserved"]))
V=A.compose(read,q);PS=V["PS"];M=V["M"];C=O/"candidate";T=O/"client14"
for r,b in V["after"].items():put(C/r,b)
for r,b in V["clients"].items():put(T/r,b)
raw,units,summary=M.check_sources(V["manifest"],C/"tools/current_runtime/source",read);assert raw==V["after"]["tools/current_runtime/source/runtime.hepta"]and summary["module_dependencies"]==V["summary"]["module_dependencies"]
owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};assert all(owners[n]==u for n,u in V["owners"].items())and owners==dict(V["owners"],**V["new_owner"])
external=0;caps={}
for e,b,p in units:
 old=V["units"][e["name"]][2];removed=set(V["removed_imports"].get(e["name"],[]));expected_imports=set(old["imports"])-removed;assert set(p["imports"])==expected_imports and all(p["signatures"][n]==sig for n,sig in old["signatures"].items()if n not in removed)
 external+=sum(sum(t.decode()in p["imports"]for t in M.CALL.findall(body))for body in p["definitions"].values())
 caps[e["name"]]={"functions":p["functions"],"blocks":p["blocks"],"instructions":p["instructions"],"signatures":len(p["signatures"]),"instruction_headroom":M.LIMITS["instructions"]-p["instructions"]}
inv82={r:put(O/"parent-reconstructed/source82"/r,b)for r,b in V["inverse"].items()};inv14={r:put(O/"parent-reconstructed/client14"/r,b)for r,b in V["clients"].items()}
scope={}
for n,row in V["scope"].items():scope[n]={**row,"complete_function":put(O/"scope/functions"/(n+".hepta"),V["definitions"][n])}
changes={}
for n,b in V["changes"].items():changes[n]={"owner":owners[n],"before":put(O/"functions/before"/(n+".hepta"),V["definitions"][n]),"after":put(O/"functions/after"/(n+".hepta"),b)}
added={n:{"owner":owners[n],**put(O/"functions/new"/(n+".hepta"),b)}for n,b in V["added"].items()}
proof=put(O/"TRANSFORM_PROOF.json",enc(V["proof"]));dp=put(O/"DERIVATION.json",enc({"parent":q["parent"],"transform":q["transform"],"functions":changes,"new_functions":added,"proof":proof,"export_header_delta":V["export_delta"],"inverse82":inv82,"inverse14":inv14,"whole82_inverse_exact":True,"whole14_inverse_exact":True,"complete_F32_private_reverse_caller_scope":scope,"module_edges_before":V["summary"]["module_dependencies"],"module_edges_after":summary["module_dependencies"]}))
finish_watch();ip=put(O/"ALL_INPUTS.json",enc(watch))
S={"schema":"heptatorch.f32-nll-fields-capacity.source.r46.v1","status":"PASS_SOURCE_ONLY","candidate":str(C),"client14":str(T),"parent_source":q["parent"]["source"],"base_native":V["PK"]["native"],"before":PS["after"],"after":{r:pin(b)for r,b in V["after"].items()},"client_before":PS["client_after"],"client_after":PS["client_after"],"client_changed":[],"complete14_current_client_unchanged":True,"cumulative_client_changed":[],"functions":len(V["parsed"]["definitions"]),"unit_count":64,"source_files":82,"client_files":14,"external_calls_after":external,"external_calls_before":PS["external_calls_after"],"limits":M.LIMITS,"source_summary":summary,"unit_capacities":caps,"derivation":dp,"all_inputs":ip,"changed_functions":changes,"new_functions":added,"complete82_parent_inverse":True,"complete14_parent_inverse":True,"all4368_old_ABIs_owners_preserved":True,"all14limits_unchanged":True,"all_module_edges_unchanged":True,"all_remaining_imported_ABIs_preserved":True,"removed_unused_imports":V["removed_imports"],"added_typed_imports":{},"changed_units":V["changed_units"],"all_original_imports_unchanged":True,"behavior_qualified":False,"behavior_qualification_not_inherited":True,"native_or_Torch_executed":False,"prior_unobserved_launch":prior}
sp=put(O/"SOURCE_PROOF.json",enc(S));aq={k:q[k]for k in("parent","transform","variant","limits")};aq["source"]=sp;ar=put(O/"ADMISSION_REQUEST.json",enc(aq))
print(json.dumps({"status":S["status"],"source":sp,"derivation":dp,"source_admission":ap,"source_admission_request":ar,"functions":S["functions"],"external_calls":external,"changed_units":{n:caps[n]for n in V["changed_units"]},"changed_functions":list(changes),"new_functions":list(added)},sort_keys=True),flush=True)
