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

import subprocess,time,traceback
O=Path(q["output"]);need(not O.exists(),"fresh fixed population run");O.mkdir(parents=True)
def put(name,b):
 p=O/name
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole output readback");return {"path":str(p),**pin(b)}
put("REQUEST.json",enc(q))
report={"status":"RUNNING","full_pytorch_rewrite_complete":False};rows=[]
try:
 S=json.loads(bind(q["source"]["path"],q["source"]));client=Path(S["client14"]);need(members(client)==sorted(S["after"])and len(S["after"])==14,"complete source-bound client14")
 for n,p in S["after"].items():bind(client/n,p)
 native=S["native"];bind(native["path"],native)
 C=q["controls"];P=json.loads(bind(C["plan"]["path"],C["plan"]));worker=bind(C["worker"]["path"],C["worker"]);reference=json.loads(bind(C["reference"]["path"],C["reference"]))
 need(len(P["cases"])==q["cases"]==len(reference["cases"]),"complete fixed population")
 need([r["id"]for r in reference["cases"]]==[c["id"]for c in P["cases"]]and reference["observed"]==q["cases"],"complete successful frozen reference order")
 for d in q["owner_dependencies"]:bind(d["path"],d)
 cp=q["comparator"];raw=bind(cp["path"],cp);cmp=types.ModuleType("frozen_comparison");cmp.__file__=cp["path"];exec(compile(raw,cp["path"],"exec",dont_inherit=True,optimize=0),cmp.__dict__);cmp.P=P
 env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);env["OMP_NUM_THREADS"]="1";env["MKL_NUM_THREADS"]="1"
 argv=["/usr/bin/python3","-I","-B","-S",C["worker"]["path"],"--backend","native","--plan",C["plan"]["path"],"--output",str(O/"actual"),"--client",str(client),"--native",native["path"],"--expected",native["sha256"]];start=time.monotonic()
 with(O/"worker.stdout").open("xb")as out,(O/"worker.stderr").open("xb")as err:proc=subprocess.run(argv,stdout=out,stderr=err,env=env,timeout=840)
 process={"argv":argv,"exit_code":proc.returncode,"seconds":time.monotonic()-start,"stdout":pin(bind(O/"worker.stdout")),"stderr":pin(bind(O/"worker.stderr")),"stdout_EOF":True,"stderr_EOF":True};put("PROCESS.json",enc(process))
 A=json.loads(bind(O/"actual/REPORT.json"));need([r["id"]for r in A["cases"]]==[c["id"]for c in P["cases"]],"same complete original case order")
 for expected,actual in zip(reference["cases"],A["cases"]):
  ds,maximum,count=cmp.compare(expected.get("observation"),actual.get("observation"))
  complete=actual["status"]=="PASS_OBSERVATION"and actual.get("audit")is True and actual.get("owner",{}).get("only_descriptor_pages_remain")is True and actual.get("replay",{}).get("all_wire_bytes_equal")is True
  rows.append({"id":actual["id"],"passed":not ds and complete,"differences":ds,"owner_and_fresh_replay":complete,"numerical_fields":count,"maximum_absolute_difference":maximum,"runtime_errors":{k:actual[k]for k in("stage","error","cleanup_error","replay_error","close_error")if k in actual}})
 comparison={"cases":q["cases"],"passed":sum(r["passed"]for r in rows),"owner_and_fresh_replay":sum(r["owner_and_fresh_replay"]for r in rows),"numerical_fields":sum(r["numerical_fields"]for r in rows),"maximum_absolute_difference":max((r["maximum_absolute_difference"]for r in rows),default=0),"rows":rows,"plan":C["plan"],"reference":C["reference"],"actual":{"path":str(O/"actual/REPORT.json"),**pin(read(O/"actual/REPORT.json")[0])},"comparator":cp}
 result=put("COMPARISON.json",enc(comparison))
 for p,v in list(watch.items()):need(read(p)[1]==v,"all frozen inputs unchanged")
 need(not A["native_imported_oracle_modules"],"native worker imported no oracle modules")
 passed=comparison["passed"]==q["cases"]and proc.returncode==0
 report.update(status="PASS_FROZEN_POPULATION"if passed else"FAIL_FROZEN_POPULATION_PRESERVED",source=q["source"],native=native,client14=str(client),process=process,cases=q["cases"],passed=comparison["passed"],owner_and_fresh_replay=comparison["owner_and_fresh_replay"],numerical_fields=comparison["numerical_fields"],maximum_absolute_difference=comparison["maximum_absolute_difference"],comparison=result,worker_unchanged=True,all_original_cases_tolerances_predicates_unchanged=True,source_bound_before_after=True,native_recompiled=False)
except Exception as e:
 report.update(status="FAIL_FROZEN_POPULATION_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
put("ALL_INPUTS.json",enc(watch));rp=put("REPORT.json",enc(report))
print(json.dumps({"report":rp,"status":report["status"],"cases":report.get("cases"),"passed":report.get("passed"),"owner_and_fresh_replay":report.get("owner_and_fresh_replay"),"numerical_fields":report.get("numerical_fields"),"maximum_absolute_difference":report.get("maximum_absolute_difference"),"comparison":report.get("comparison"),"failed_count":sum(not r["passed"]for r in rows),"failed_ids":[r["id"]for r in rows if not r["passed"]],"error":report.get("error")},sort_keys=True))
sys.exit(0 if report["status"]=="PASS_FROZEN_POPULATION"else 1)
