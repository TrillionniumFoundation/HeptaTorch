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
root=Path(q["output"]);need(not root.exists(),"fresh independent proof directory");root.mkdir(parents=True)
def write(path,raw):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chmod(path,0o644);need(bind(path)==raw,"complete newly written source readback")
 return {"path":str(path),**pin(raw)}
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
write(root/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("module","command_module","view_module","controller")}))
write(root/"CONTROLLER.py",q["controller"].encode())
inputs={n:bind(x["path"],x)for n,x in q["files"].items()}
source=bind(q["source"]["path"],q["source"]);historical_raw=bind(q["historical"]["path"],q["historical"])
old_files={n:write(root/"package"/"original"/(n+".hepta"),bind(x["path"],x))for n,x in q["old"].items()}
module_info=write(root/"package"/"domain.py",q["module"].encode())
proofmod=module(module_info["path"],bind(module_info["path"],module_info),"r46_constructor_helpers")
norm=module(q["files"]["normalizer"]["path"],inputs["normalizer"],"r46_constructor_getw")
partition=module(q["files"]["partition"]["path"],inputs["partition"],"r46_constructor_partition")
guard=partition.load_guard(q["files"]["guard"]["path"])
actual,getwproof=norm.project(source)
ctor=module(q["files"]["constructor"]["path"],inputs["constructor"],"r46_constructor_original")
joint_root=Path(q["files"]["constructor"]["path"]).parent/"constructor_joint_v1"
joint_lock=json.loads(bind(joint_root/"source-lock.json"))
for name,p in joint_lock["files"].items():bind(joint_root/name,p)
bind(Path(q["files"]["constructor"]["path"]).with_name("probability_domain.py"))
report={"schema":"heptatorch.original35.actual18c.three-helper-root-proof.v1","status":"RUNNING",
 "actual_source":q["source"],"historical_source_only":q["historical"],"module":module_info,
 "original_helper_files":old_files,"native_source_modified":False,"native_execution_performed":False,
 "numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
try:
 projected,helper_proof=proofmod.project(actual,guard,partition)
 report["helper_proof"]=write(root/"HELPER_PROOF.json",enc(helper_proof))
 command_info=write(root/"package"/"command_commutation.py",q["command_module"].encode())
 command_mod=module(command_info["path"],bind(command_info["path"],command_info),"r46_command_commutation")
 command_body,command_proof=command_mod.project(actual,guard,partition)
 projected["command"]=command_body
 report["command_proof"]=write(root/"COMMAND_PROOF.json",enc(command_proof))
 report["command_module"]=command_info
 view_info=write(root/"package"/"view_callers.py",q["view_module"].encode())
 view_mod=module(view_info["path"],bind(view_info["path"],view_info),"r46_view_callers")
 view_bodies,view_proof=view_mod.project(actual,guard,partition)
 previous3950=bind(q["previous3950"]["path"],q["previous3950"])
 previous_rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",previous3950,re.M|re.S))
 previous_bodies={m[1].decode():m[0]for m in previous_rows}
 need(len(previous_rows)==len(previous_bodies)==3950 and all(b==previous_bodies[n]for n,b in view_bodies.items()),
      "every projected release caller is the entire independently pinned f846 body")
 projected.update(view_bodies)
 report["view_module"]=view_info
 report["view_proof"]=write(root/"VIEW_PROOF.json",enc(view_proof))


 pattern=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",re.M|re.S)
 matches=list(pattern.finditer(historical_raw));historical={m[1].decode():m[0]for m in matches}
 need(len(matches)==len(historical)==800,"all historical800 complete functions")
 profile=json.loads(inputs["profile"]);contract=json.loads(inputs["contract"])
 selected,original_proof=ctor.semantic_domain(projected,historical,profile["function_pins"],
     tuple(contract["constructor_names"]),profile,contract,guard_path=q["files"]["guard"]["path"],
     partition_path=q["files"]["partition"]["path"],pins_path=q["files"]["pins"]["path"])
 need(len(selected)==27 and all(projected[n]==actual[n]for n in selected),
      "all original27 selected actual bodies unchanged by helper proof projection")
 report["original_constructor_proof"]=write(root/"ORIGINAL_CONSTRUCTOR_PROOF.json",enc(original_proof))
 report["getw_normalization"]=write(root/"GETW_NORMALIZATION.json",enc(getwproof))
 report["status"]="PASS_SOURCE_DOMAIN_ONLY";report["original_selected_whole_bodies"]=len(selected)
except Exception as e:
 report["status"]="FAIL_CLOSED";report["error"]=str(e);report["traceback"]=traceback.format_exc()
finally:
 for p,v in list(watch.items()):need(read(p)[1]==v,"complete proof source physical identity unchanged "+p)
 report["bound_physical_files"]=dict(watch)
 report_info=write(root/"REPORT.json",enc(report))
 print(json.dumps({"status":report["status"],"report":report_info,"error":report.get("error"),
                   "helper_proof":report.get("helper_proof"),"original_constructor_proof":report.get("original_constructor_proof"),
                   "module":module_info,"original_selected_whole_bodies":report.get("original_selected_whole_bodies")},sort_keys=True))
if report["status"]!="PASS_SOURCE_DOMAIN_ONLY":raise SystemExit(1)
