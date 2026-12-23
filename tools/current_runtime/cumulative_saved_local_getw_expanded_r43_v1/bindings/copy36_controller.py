import concurrent.futures,copy,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 seen[str(p)]=dict(**pin(b),physical=ph);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING")
try:
 P=json.loads(read(q["parent_source"]["path"],q["parent_source"]));assert P["status"]=="PASS_COMPLETE_SOURCE_AND_DUAL60_INVERSE"and P["original934_positions_retained"]
 S=json.loads(read(q["source"]["path"],q["source"]));C=json.loads(read(q["cold"]["path"],q["cold"]));assert S["status"]=="PASS_SOURCE_ONLY"and S["complete60_inverse"]and S["whole_function_inverse"]and S["all_original_owner_positions_unchanged"]and S["all_original_exports_unchanged"]and S["external_calls_after"]==20484 and C["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and C["functions"]==S["functions"]==q["functions"]
 assert S["before"]=={name:{k:v[k]for k in("bytes","sha256")}for name,v in P["source60"].items()}
 candidate=Path(q["candidate"]);assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(S["after"])and len(S["after"])==60
 for name,r in S["after"].items():read(candidate/name,r)
 full=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert full["status"]=="PASS_ONE_COLD_BUILD"and full["native_compiler_and_linker_processes"]==43
 prod=C["products"]["cold1"];image=prod["whole_products"]["heptatorch"];binary=Path(prod["directory"])/"heptatorch";read(binary,image)
 proof=json.loads(read(P["client14_proof"]["path"],P["client14_proof"]));assert proof["status"]=="PASS_EXACT14_INVERSE"and proof["whole14_inverse"];client=Path(q["client"]);cp={}
 assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(proof["modules"])and len(proof["modules"])==14
 for rel,e in proof["modules"].items():cp[Path(rel).name]=pin(read(client/rel,e))
 w=Path(q["copy36_worker"]["path"]);raw=read(w,q["copy36_worker"]);observer=Path(q["copy36_observer"]["path"]);lock=Path(q["oracle_lock"]["path"]);read(observer,q["copy36_observer"]);read(lock,q["oracle_lock"])
 d=dict(root=str(O/"copy36"),binary=str(binary),client=str(client),client_pins=cp,observer=str(observer),oracle_lock=str(lock),pins={str(binary):image,str(observer):{k:q["copy36_observer"][k]for k in("bytes","sha256")},str(lock):{k:q["oracle_lock"][k]for k in("bytes","sha256")}},controller=raw.decode())
 put(O/"copy36-request.json",enc(d))
 env=dict(os.environ);env.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
 jobs=[("copy36",[q["torch_python"],"-I","-B",str(w)],d,env)]
 before=copy.deepcopy(seen)
 def execute(item):
  name,argv,request,environment=item
  start=time.monotonic()
  p=subprocess.run(argv,input=enc(request),capture_output=True,timeout=1200,env=environment,check=False)
  receipt=dict(argv=argv,exit=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=put(O/(name+".stdout"),p.stdout),stderr=put(O/(name+".stderr"),p.stderr),request=pin(enc(request)),environment={k:environment.get(k)for k in("ATEN_CPU_CAPABILITY","OMP_NUM_THREADS","MKL_NUM_THREADS","PYTHONDONTWRITEBYTECODE")})
  put(O/(name+"-process.json"),enc(receipt));return name,receipt
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:receipts=dict(pool.map(execute,jobs))
 reports={}
 for name in("copy36",):
  raw=read(O/name/"REPORT.json");reports[name]=dict(path=str(O/name/"REPORT.json"),**pin(raw));r=json.loads(raw)
  if name=="copy22":assert r["status"]=="PASS22"and r["cases"]==r["passed"]==22 and r["failed"]==[]and all(x["pass"]and x["lifetime"]and x["wire_owner_replay"]for x in r["comparisons"]),r.get("failed")
  else:assert r["status"]=="PASS"and r["case_count"]==r["passed"]==36 and r["failed"]==0 and r["all_input_bytes_and_nine_fields_unchanged"]and all(x["status"]=="PASS"and x["first_query_complete_owner_unchanged"]and x["post_backward_query_complete_owner_unchanged"]for x in r["cases"]),r.get("failed")
  assert receipts[name]["exit"]==0 and receipts[name]["stderr"]["bytes"]==0,receipts[name]
 for path,e in before.items():read(path,e);assert seen[path]==e,path
 assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(proof["modules"])
 result.update(status="PASS_SAME_IMAGE_COPY_GRADFN36_ONLY",copy_gradfn36=36,native=image,client14=cp,source=q["source"],cold=q["cold"],processes=receipts,reports=reports,all_input_bytes_and_nine_fields_unchanged=True,original_tests_comparers_and_references_unchanged=True,source_membership_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),reports=result.get("reports")),sort_keys=True),flush=True);sys.exit(result["status"]!="PASS_SAME_IMAGE_COPY_GRADFN36_ONLY")
