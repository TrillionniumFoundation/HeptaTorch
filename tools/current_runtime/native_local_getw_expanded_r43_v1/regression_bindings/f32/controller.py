import concurrent.futures,copy,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in seen or seen[str(p)]==v,str(p);seen[str(p)]=v;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING")
try:
 S=json.loads(read(q["source"]["path"],q["source"]));C=json.loads(read(q["cold"]["path"],q["cold"]))
 assert S["status"]=="PASS_SOURCE_ONLY"and S["functions"]==C["functions"]==4041 and S["external_calls_after"]==19986 and S["complete60_inverse"]and S["whole_function_inverse"]and S["all_original_owner_positions_unchanged"]and S["all_original_exports_unchanged"]and S["only_new_helper_exports"]and len(S["new_helpers"])==32
 assert C["status"]=="PASS_PORTABLE_COLD"and C["native_processes"]==43 and C["objects_reused"]is False and C["all42_objects_match_original_qualified_cold"]and C["all14_limits_unchanged"]
 candidate=Path(q["candidate"]);assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(S["after"])
 for rel,e in S["after"].items():read(candidate/rel,e)
 client=Path(q["client"]);cp={"modules":q["client14"]};assert len(cp["modules"])==14 and {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 for rel,e in cp["modules"].items():read(client/rel,e)
 actual_image=q["image"];assert C["native"]=={k:actual_image[k]for k in("bytes","sha256")};read(actual_image["path"],actual_image)
 b=json.loads(read(q["build_path"],C["inputs"][q["build_path"]]));assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4041 and b["objects_reused"]is False and b["native_sha256"]==actual_image["sha256"]and len(b["units"])==42 and len(b["processes"])==43 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in b["processes"])
 image=actual_image
 jobs=[];derivations=[];basis=O/"inputs"
 for spec in q["ordinary"]:
  raw=read(spec["request"]["path"],spec["request"]);old=json.loads(raw);worker=read(spec["worker"]["path"],spec["worker"]);assert old["controller"].encode()==worker and enc(old)==raw
  put(basis/(spec["name"]+"-request.json"),raw);wp=put(basis/(spec["name"]+".py"),worker)
  for k in("observer","oracle_lock"):
   read(old[k],old["pins"][old[k]])
  new=copy.deepcopy(old);new.update(root=str(O/spec["name"]),binary=image["path"],client=str(client))
  del new["pins"][old["binary"]];new["pins"][image["path"]]={k:image[k]for k in("bytes","sha256")}
  inv=copy.deepcopy(new)
  for k in("root","binary","client","pins"):inv[k]=old[k]
  assert enc(inv)==raw
  derivations.append(dict(name=spec["name"],whole_program_unchanged=True,request_before=old,request_after=new,request_inverse_exact=True,only_changed_fields=["root","binary","client","pins.image"]))
  jobs.append((spec["name"],[q["torch_python"],"-I","-B",wp["path"]],new,spec["count"],"ordinary"))
 raw=read(q["original"]["request"]["path"],q["original"]["request"]);old=json.loads(raw);program=read(q["original"]["controller"]["path"],q["original"]["controller"]);assert old["controller"].encode()==program and enc(old)==raw
 put(basis/"original-request.json",raw);entry=put(basis/"original-controller.py",program);idx=json.loads(read(q["original"]["inputs"]["path"],q["original"]["inputs"]));oldtests=Path(old["tests"]);source={str(Path(p).relative_to(oldtests)):e for p,e in idx.items()if str(p).startswith(str(oldtests)+"/")};assert len(source)==7
 assert {p.relative_to(oldtests).as_posix()for p in oldtests.rglob("*")if p.is_file()}==set(source)
 tests=basis/"original-tests"
 for rel,e in source.items():put(tests/rel,read(oldtests/rel,e))
 new=copy.deepcopy(old);new.update(root=str(O/"original221"),binary=image["path"],client=str(client),tests=str(tests),directories=[str(tests),str(client),str(candidate)])
 del new["pins"][old["binary"]];new["pins"][image["path"]]={k:image[k]for k in("bytes","sha256")}
 inv=copy.deepcopy(new)
 for k in("root","binary","client","tests","directories","pins"):inv[k]=old[k]
 assert enc(inv)==raw
 derivations.append(dict(name="original221",whole_program_unchanged=True,all7_tests_files_unchanged=True,request_before=old,request_after=new,request_inverse_exact=True,only_changed_fields=["root","binary","client","tests.path","directories.paths","pins.image"]))
 jobs.append(("original221",[sys.executable,"-I","-S","-B",entry["path"]],new,221,"original"))
 put(O/"BINDING_DERIVATION.json",enc(derivations))
 def execute(job):
  name,argv,d,count,kind=job;pd=O/"phases"/name;pd.mkdir(parents=True,exist_ok=False);put(pd/"request.json",enc(dict(argv=argv,stdin=d)));env=dict(os.environ);env.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1");start=time.monotonic();p=subprocess.run(argv,input=enc(d),capture_output=True,env=env,timeout=1800,check=False)
  proc=dict(exit=p.returncode,seconds=time.monotonic()-start,stdout=put(pd/"stdout",p.stdout),stderr=put(pd/"stderr",p.stderr));put(pd/"process.json",enc(proc));return name,proc,count,kind
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:executed=list(pool.map(execute,jobs))
 results=[]
 for name,proc,count,kind in executed:
  assert proc["exit"]==0,proc
  path=O/name/"REPORT.json";raw=read(path);j=json.loads(raw)
  if kind=="ordinary":
   assert j["status"]=="PASS" and j["case_count"]==j["passed"]==len(j["cases"])==count and j["failed"]==0 and j["all_input_bytes_and_nine_fields_unchanged"] and j["native"]=={k:image[k]for k in("bytes","sha256")}
   assert all(r["status"]=="PASS" and r["transport"]["exit_code"]==0 and r["transport"]["clean_eof"] for r in j["cases"])
   details=dict(cases=count,passed=count,frames=j["frames"],original_observer_predicates_unchanged=True)
  else:
   assert j["status"]=="PASS_ORIGINAL_PARTITION_TESTS" and j["all_inputs_bytes_and_nine_fields_unchanged"]
   expected={"partitions":177,"protocol":30,"stale":14};actual={}
   for row in j["processes"]:
    assert row["name"]in expected and row["exit_code"]==0
    rr=json.loads(read(row["report"]["path"],row["report"]));assert rr["status"]=="PASS" and rr["passed"]==expected[row["name"]] and rr.get("failed",0)==0
    actual[row["name"]]=dict(passed=rr["passed"],frames=rr["frames"],report=row["report"])
   assert set(actual)==set(expected);details=dict(cases=count,passed=count,groups=actual)
  results.append(dict(name=name,report=dict(path=str(path),**pin(raw)),details=details,process=proc))
 for path,e in list(seen.items()):read(path,e)
 assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(S["after"]) and {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 result.update(status="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112",source=q["source"],cold=q["cold"],image=image,client=str(client),results=results,ordinary112=112,original177=177,original30=30,original14=14,all_original_programs_and_predicates_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),results=result.get("results")),sort_keys=True),flush=True);sys.exit(result["status"]!="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112")
