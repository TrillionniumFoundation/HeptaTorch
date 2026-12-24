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

import copy,subprocess,time,traceback
O=Path(q["output"]);need(not O.exists(),"fresh integrated assignment qualification");O.mkdir(parents=True)
def put(name,b):
 p=O/name
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole output readback");return {"path":str(p),**pin(b)}
put("REQUEST.json",enc(q));report={"status":"RUNNING","full_pytorch_rewrite_complete":False}
def run(label,argv,timeout):
 start=time.monotonic()
 with(O/(label+".stdout")).open("xb")as out,(O/(label+".stderr")).open("xb")as err:p=subprocess.run(argv,stdout=out,stderr=err,env=env,timeout=timeout)
 r={"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin(bind(O/(label+".stdout"))),"stderr":pin(bind(O/(label+".stderr"))),"stdout_EOF":True,"stderr_EOF":True}
 put(label+".PROCESS.json",enc(r));return r
try:
 S=json.loads(bind(q["source"]["path"],q["source"]));C=Path(S["client14"]);need(members(C)==sorted(S["after"])and len(S["after"])==14,"complete bound client14")
 for n,p in S["after"].items():bind(C/n,p)
 native=S["native"];bind(native["path"],native);D=Path(q["controls_root"])
 for n,p in q["controls"]["files"].items():bind(D/n,p)
 original=bind(D/"PLAN.json",q["controls"]["files"]["PLAN.json"]);P=json.loads(original)
 need(P["population"]==q["population"]and len(P["cases"])==q["population"],"all frozen cases")
 reference=json.loads(bind(q["reference"]["path"],q["reference"]))
 need([r["id"]for r in reference["cases"]]==[c["id"]for c in P["cases"]],"complete original oracle order")
 bind(Path(P["native_python"]["path"]).resolve(strict=True),P["native_python"])
 Q=copy.deepcopy(P);Q["native"]={k:native[k]for k in("path","bytes","sha256")};Q["owner_path"]=str(D/"full_owner.py")
 inverse=copy.deepcopy(Q);inverse["native"]=P["native"];inverse["owner_path"]=P["owner_path"]
 need(enc(inverse)==original and Q["cases"]==P["cases"],"whole original plan inverse and untouched case population")
 pp=put("PLAN.json",enc(Q));derivation=put("PLAN_DERIVATION.json",enc({"original":q["controls"]["files"]["PLAN.json"],"bound":pp,"only_changed_fields":["native","owner_path"],"original_native":P["native"],"new_native":Q["native"],"original_owner_path":P["owner_path"],"whole_byte_inverse":True,"all_original_cases_values_comparison_unchanged":True,"source":q["source"]}))
 env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);env["OMP_NUM_THREADS"]="1";env["MKL_NUM_THREADS"]="1"
 worker_argv=["/usr/bin/python3","-I","-B","-S",str(D/"worker.py"),"--backend","native","--output",str(O/"actual"),"--client",str(C),"--image",native["path"],"--expected",native["sha256"],"--plan",pp["path"]]
 process=run("worker",worker_argv,840)
 A=json.loads(bind(O/"actual/REPORT.json"));need([r["id"]for r in A["cases"]]==[c["id"]for c in P["cases"]],"same entire original observation order")
 compare_argv=["/usr/bin/python3","-I","-B","-S",str(D/"compare.py"),"--plan",pp["path"],"--oracle",q["reference"]["path"],"--actual",str(O/"actual/REPORT.json"),"--output",str(O/"comparison")]
 comparison_process=run("compare",compare_argv,90);cp=O/"comparison/REPORT.json";R=json.loads(bind(cp))
 for p,v in list(watch.items()):need(read(p)[1]==v,"all source and frozen input files unchanged")
 passed=process["exit_code"]==comparison_process["exit_code"]==0 and A["observed"]==q["population"]and A["complete_native_owner_and_replay"]and not A["native_forbidden_imports"]and R["passed"]==q["population"]and R["assignment_passed"]==P["assignment_population"]and R["ownership_probe_passed"]==P["ownership_probe_population"]
 report.update(status="PASS_FROZEN_ASSIGNMENT_POPULATION"if passed else"FAIL_FROZEN_ASSIGNMENT_POPULATION_PRESERVED",population=q["population"],passed=R["passed"],assignment_passed=R["assignment_passed"],ownership_probe_passed=R["ownership_probe_passed"],source=q["source"],native=native,client14=str(C),process=process,comparison_process=comparison_process,comparison={"path":str(cp),**pin(read(cp)[0])},plan_derivation=derivation,original_worker_and_comparator_unchanged=True,all_original_numerical_bytes_metadata_errors_identities_lifetime_checks_unchanged=True,owner_reads=sum(s["full_owner_reads"]for r in A["cases"]for s in r.get("ownership",[])),replayed_frames=sum(s["frames"]for r in A["cases"]for s in r.get("replays",[])),native_recompiled=False)
except Exception as e:report.update(status="FAIL_FROZEN_ASSIGNMENT_POPULATION_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
put("ALL_INPUTS.json",enc(watch));rp=put("REPORT.json",enc(report))
print(json.dumps({"report":rp,"status":report["status"],"population":report.get("population"),"passed":report.get("passed"),"assignment_passed":report.get("assignment_passed"),"ownership_probe_passed":report.get("ownership_probe_passed"),"comparison":report.get("comparison"),"owner_reads":report.get("owner_reads"),"replayed_frames":report.get("replayed_frames"),"error":report.get("error")},sort_keys=True))
sys.exit(0 if report["status"]=="PASS_FROZEN_ASSIGNMENT_POPULATION"else 1)
