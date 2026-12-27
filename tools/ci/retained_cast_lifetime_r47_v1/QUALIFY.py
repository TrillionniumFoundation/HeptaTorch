"""Run unchanged published default-profile qualifiers against one explicitly bound candidate."""
import hashlib,json,os,pathlib,stat,sys,traceback,types
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b
def record(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;return e
def load(e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def file_pin(p):
 with p.open("rb")as f:b=f.read()
 return dict(path=str(p),**pin(b))
record(O/"CONTROLLER.py",Path(__file__).read_bytes());record(O/"REQUEST.raw.json",raw)
R=dict(schema="heptatorch.original-default1208-int642582.integration.r47.v1",status="BINDING",stages=[],qualifications=[],compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE=None,original3043=None)
D=None;runner=None;fatal=None
try:
 fs=os.statvfs(O);R["start_capacity"]=dict(available_bytes=fs.f_bavail*fs.f_frsize,block_size=fs.f_frsize,path=str(O))
 assert fs.f_bavail*fs.f_frsize>=536870912,"terminal and trace capacity"
 assert q["final_client_binding_confirmed"]is True
 historical=[json.loads(read(e))for e in q["original_qualification_records"]]
 assert historical[0]["positive_cases"]==historical[0]["positive_passed"]==1208 and historical[0]["baseline_cases"]==16 and historical[0]["baseline_passed"]==0
 assert historical[1]["positive_cases"]==historical[1]["positive_passed"]==2582 and historical[1]["baseline_cases"]==2520 and historical[1]["baseline_failed"]==1800
 assert historical[2]["timeout_seconds"]==120 and historical[2]["address_space_limit_bytes"]==4294967296 and historical[2]["exit_code"]==0
 read(q["original_resource_controller"]);R["original_history_retained"]=q["original_qualification_records"];R["execution_resource_scope"]=q["resource_scope"]
 B=load(q["binding"],"exact_new_ci_source_cold_and_complete_clients")
 M,I,fact=B.verify(read,json.loads(read(q["binding_request"])))
 assert fact["status"]==q["expected_binding_status"]and fact["native"]==q["native"]
 assert q["source_index"]==json.loads(read(q["binding_request"]))["source_index"]
 assert len(I["source82"])==82 and len(I["client14"])==len(I["canonical_client14"])==14 and len(I["limits"])==14
 assert I["limits"]==M.LIMITS and q["native"]["bytes"]<=I["limits"]["image_bytes"]
 read(q["native"]);R["complete_source_client_cold_binding"]=record(O/"COMPLETE_BINDING_FACT.json",fact)
 inputs={g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}
 roots={}
 for g in("client14","canonical_client14"):
  p=Path(I[g]["heptatorch/_tensor.py"]["path"]).parent.parent
  assert {x.relative_to(p).as_posix()for x in p.rglob("*.py")}==set(I[g])
  for n,e in I[g].items():assert Path(e["path"])==p/n
  roots[g]=p
 D=load(q["original_development"],"unchanged_original_stage_runner")
 assert D.StageRunner.__module__=="unchanged_original_stage_runner"
 runner=D.StageRunner(O,R);runner.save()
 byname={x["name"]:x for x in q["qualifiers"]}
 expected={"cast":272,"rankn":280,"contract":4,"review":48,"int64":1260,"boundaries":31}
 assert set(byname)==set(expected)and len(byname)==6
 for item in q["qualifiers"]:
  assert item["cases"]==expected[item["name"]];read(item["script"])
  assert item["timeout_seconds"]==(120 if item["name"]=="boundaries"else 300)and item["address_space_bytes"]==4294967296
  assert item["extra_args"]==[]
 for g,role in(("client14","matching"),("canonical_client14","canonical")):
  for name in("cast","rankn","contract","review","int64","boundaries"):
   item=byname[name];out=O/(name+"-"+role)
   argv=[sys.executable,"-I","-S","-B",item["script"]["path"],"--native",q["native"]["path"],"--client",str(roots[g]),"--output",str(out)]
   if name in("int64","boundaries"):argv+=["--native-sha256",q["native"]["sha256"]]
   row=dict(name=name,role=role,expected_cases=item["cases"],original_qualifier=item["script"],argv=argv,output=str(out))
   row.update(complete_population=False,all_passed=False)
   try:
    R["qualification_process_attempted"]=True;runner.save()
    try:runner.run(name+"-"+role,argv,item["timeout_seconds"],item["address_space_bytes"])
    except D.StageError as e:row["stage_error"]=str(e)
    rec=R["stages"][-1];assert rec["name"]==name+"-"+role
    saved=json.loads(read(file_pin(O/("logs/"+rec["name"]+".json"))));assert saved==rec
    for stream in("stdout","stderr"):
     e=dict(path=str(O/rec[stream]),**rec[stream+"_identity"]);read(e)
    rp=out/"RESULT.json"
    if rp.exists():
     rb=read(file_pin(rp));res=json.loads(rb);row["result"]=file_pin(rp)
     rows=res.get("rows",res.get("observations"));assert isinstance(rows,list)and len(rows)==res["cases"]==item["cases"],"complete unchanged qualifier population"
     assert res["passed"]==sum(x["passed"]is True for x in rows)and res["failed"]==sum(x["passed"]is False for x in rows)
     assert res["passed"]+res["failed"]==item["cases"]and res["native_executed"]is True and res["torch_executed"]is False
     R["native_executed"]=True
     if name in("int64","boundaries"):
      assert res["native"]=={k:q["native"][k]for k in("bytes","sha256")}
      assert res["qualifier"]=={k:item["script"][k]for k in("bytes","sha256")}
      assert res["client_files"]=={n:pin(b)for n,b in inputs[g].items()}
     else:assert res["native_sha256"]==q["native"]["sha256"]and Path(res["native"])==Path(q["native"]["path"])and Path(res["client"])==roots[g]
     row.update(cases=res["cases"],passed=res["passed"],failed=res["failed"],complete_population=True)
     row["all_passed"]=rec["exit_code"]==0 and rec["status"]=="PASS"and res["failed"]==0
    else:row.update(complete_population=False,all_passed=False)
    read(q["native"])
    for n,e in I[g].items():assert read(e)==inputs[g][n]
   except BaseException as e:
    row.update(complete_population=False,all_passed=False,control_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
   finally:
    R["qualifications"].append(row);runner.save()
 assert len(R["stages"])==len(R["qualifications"])==12
 R["public_cast1208"]={k:sum(x.get(k,0)for x in R["qualifications"]if x["name"]not in("int64","boundaries"))for k in("cases","passed","failed")}
 R["int642582"]={k:sum(x.get(k,0)for x in R["qualifications"]if x["name"]in("int64","boundaries"))for k in("cases","passed","failed")}
 complete=all(x["complete_population"]for x in R["qualifications"])
 R["complete_original_populations"]=complete
 if complete:assert R["public_cast1208"]["cases"]==1208 and R["int642582"]["cases"]==2582
 passed=complete and all(x["all_passed"]for x in R["qualifications"])
 if passed:D.verify_stage_receipts(O,R["stages"])
 R["status"]="PASS_ORIGINAL_DEFAULT1208_AND_INT642582_ON_ONE_CANDIDATE"if passed else"FAIL_ORIGINAL_DEFAULT1208_OR_INT642582_ON_ONE_CANDIDATE"
except BaseException as e:
 fatal=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc());R["status"]="FAIL_DEFAULT_QUALIFICATION_CONTROL_OR_INCOMPLETE_POPULATION";R["fatal_error"]=fatal
finally:
 if runner is not None:runner.save()
 artifacts={}
 for name in("cast","rankn","contract","review","int64","boundaries"):
  for role in("matching","canonical"):
   p=O/(name+"-"+role)
   if p.exists():
    for f in sorted(p.rglob("*")):
     if f.is_file():e=file_pin(f);read(e);artifacts[f.relative_to(O).as_posix()]=e
 R["all_qualifier_artifacts"]=record(O/"COMPLETE_ARTIFACT_INDEX.json",artifacts)
 R["artifact_count"]=len(artifacts);R["artifact_bytes"]=sum(e["bytes"]for e in artifacts.values())
 for e in list(WATCH.values()):
  if e["path"]!=str(O/"BUILD.json"):read(e)
 R["all_read_inputs"]=record(O/"ALL_INPUTS.json",WATCH)
 rp=record(O/"REPORT.json",R)
 hp=record(O/"HANDOFF.json",dict(status=R["status"],report=rp,native=q["native"],binding=q["binding"],binding_request=q["binding_request"],qualifications=R["qualifications"],all_qualifier_artifacts=R["all_qualifier_artifacts"],all_read_inputs=R["all_read_inputs"],original_default_profile_modified=False,full_SOURCE=None,full_PyTorch=None,original3043=None))
 print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,public_cast1208=R.get("public_cast1208"),int642582=R.get("int642582"),fatal_error=fatal),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_ORIGINAL_DEFAULT1208_AND_INT642582_ON_ONE_CANDIDATE"else 1)
