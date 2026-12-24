import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

import re,traceback
O=Path(q["output"]);need(not O.exists(),"fresh R3 descriptor proof");O.mkdir(parents=True)
def write(path,raw):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chmod(path,0o644);need(bind(path)==raw,"whole newly written proof readback")
 return {"path":str(path),**pin(raw)}
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
write(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("module","controller")}))
write(O/"CONTROLLER.py",q["controller"].encode())
info=write(O/"package"/"domain.py",q["module"].encode());M=module(info["path"],bind(info["path"],info),"r46_r3_descriptor")
data={name:bind(x["path"],x)for name,x in q["files"].items()}
r3=Path(q["files"]["domain"]["path"]).parent;lock=json.loads(data["lock"])
for group,sub in(("actual_functions","actual"),("historical_functions","historical")):
 for name,p in lock[group].items():bind(r3/sub/(name+".hepta"),p)
for name,key in(("bounded_guard.py","guard"),("guard.py","guard_extension")):bind(r3/name,lock[key])
budget_raw=bind(r3/"original-budget.json",lock["original_budget"]);budget=json.loads(budget_raw)
source=bind(q["source"]["path"],q["source"])
N=module(q["files"]["normalizer"]["path"],data["normalizer"],"r46_r3_getw")
P=module(q["files"]["partition"]["path"],data["partition"],"r46_r3_partition")
G=P.load_guard(q["files"]["guard"]["path"])
report={"schema":"heptatorch.r46.r3-complete-actual18c-budget-source-proof.v1","status":"RUNNING","actual_source":q["source"],
 "module":info,"original_domain_file":q["files"]["domain"],"original_lock":q["files"]["lock"],"original_run_file":q["files"]["run"],
 "native_execution_performed":False,"native_source_modified":False,"native_resource7_qualified":False,"full_pytorch_rewrite_complete":False}
try:
 actual,normalization=N.project(source)
 projected,proof=M.project(actual,G,data["old"])
 report["descriptor_proof"]=write(O/"DESCRIPTOR_PROOF.json",enc(proof))
 D,derivation,derived=M.derive_original(data["domain"],q["files"]["domain"]["path"])
 report["census_derived_module"]=write(O/"ORIGINAL_DOMAIN_CENSUS4171.py",derived)
 report["census_derivation"]=write(O/"CENSUS_DERIVATION.json",enc(derivation))
 original_proof=D.source_proof(projected,budget)
 need(original_proof["original_function_count"]==10 and original_proof["original_budget_values_unchanged"],"original ten budgets actually executed")
 report["original_budget_proof"]=write(O/"ORIGINAL_BUDGET_PROOF.json",enc(original_proof))
 controls=[]
 # The original six whole-function controls, copied exactly from the pinned run.py.
 for name in("typed_descriptor","storage_capacity","incoming_mark_preserve_targets","native_incoming_mark_merge_preserve_targets","gradient_parent_at","tensor_dtype"):
  mutated=dict(projected);old=mutated[name];changed=re.sub(rb'\{"value":([0-9]+)\}',lambda m:b'{"value":'+str((int(m[1])+1)&((1<<64)-1)).encode()+b'}',old,count=1)
  need(changed!=old,"actual whole-function negative control changes source");mutated[name]=changed
  try:D.source_proof(mutated,budget)
  except ValueError as e:controls.append(dict(function=name,rejected=True,error=str(e),before_sha256=pin(old)["sha256"],after_sha256=pin(changed)["sha256"]))
  else:raise ValueError("changed complete source accepted "+name)
 need(len(controls)==6 and all(x["rejected"]for x in controls),"all original six mutations rejected")
 report["original_negative_controls"]=write(O/"ORIGINAL_NEGATIVE_CONTROLS.json",enc(controls))
 report["non_f32_counterexamples"]=write(O/"NON_F32_COUNTEREXAMPLES.json",enc(M.outside_domain_counterexamples(actual["typed_descriptor"],data["old"],G)))
 mutated=dict(actual);old=mutated["typed_descriptor"];mutated["typed_descriptor"]=old.replace(b'{"value":7}',b'{"value":0}',1)
 need(mutated["typed_descriptor"]!=old,"real full current source mutation")
 try:M.project(mutated,G,data["old"])
 except ValueError as e:report["actual_source_mutation"]={"rejected":True,"error":str(e),"before":pin(old),"after":pin(mutated["typed_descriptor"])}
 else:raise ValueError("changed complete actual source accepted")
 report["getw_normalization"]=write(O/"GETW_NORMALIZATION.json",enc(normalization))
 report.update(status="PASS_SOURCE_DOMAIN_ONLY",actual_functions=4171,original_budget_roots=10,original_negative_controls_rejected=6,
               historical_source_lock_and_all_original_files_preserved=True)
except Exception as e:report.update(status="FAIL_CLOSED",error=str(e),traceback=traceback.format_exc())
finally:
 for p,v in list(watch.items()):need(read(p)[1]==v,"every full input and nine fields unchanged "+p)
 report["bound_physical_files"]=dict(watch);ri=write(O/"REPORT.json",enc(report))
 print(json.dumps({"status":report["status"],"report":ri,"module":info,"error":report.get("error"),
  "descriptor_proof":report.get("descriptor_proof"),"original_budget_proof":report.get("original_budget_proof"),
  "original_negative_controls":report.get("original_negative_controls")},sort_keys=True))
if report["status"]!="PASS_SOURCE_DOMAIN_ONLY":raise SystemExit(1)
