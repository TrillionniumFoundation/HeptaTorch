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
def bind_stateful_source(reader,source_pin,candidate,client,limits):
 U=json.loads(reader(source_pin["path"],source_pin));assert U["status"]=="PASS_SOURCE_ONLY"and U["schema"]=="heptatorch.cumulative-complex-sum-stateful-sgd.full-source-inverse.r44.v1"and U["summary"]["functions"]==4065 and U["source_external_calls"]==20560 and U["unit_count"]==42
 assert U["complete60_inverse"]and U["whole_function_inverse"]and U["whole_runtime_inverse"]and U["all14_limits_unchanged"]and U["all_other4047_function_bodies_and_owners_unchanged"]and U["all_original_global_exports_retained"]and U["all_original_monolithic_positions_unchanged"]and U["all_unmoved_relative_positions_unchanged"]and U["all13_source_ACK_modules_unchanged"]and U["limits"]==limits
 assert U["changed_functions"]==["sgd_scalar64_command_v1"]and U["owner_moves"]=={"sgd_scalar64_command_v1":{"before":"scan3920v1_28","after":"scan3920v1_24"}}and len(U["new_helpers"])==17 and all(e["owner"]=="scan3920v1_24"for e in U["new_helpers"].values())
 P=json.loads(reader(U["parent_source"]["path"],U["parent_source"]));assert P["status"]=="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE"and P["functions"]==4048 and P["source_external_calls"]==20487 and P["complete60_inverse"]and P["capacity_parent60_inverse"]and P["direct60_inverse"]and P["whole_function_inverse"]and P["all_owner_positions_retained"]and P["original934_positions_retained"]and P["all_exports_and_imports_unchanged"]and P["limits"]==limits
 A=json.loads(reader(P["capacity_parent_source"]["path"],P["capacity_parent_source"]));assert A["status"]=="PASS_SOURCE_ONLY"and A["functions"]==4048 and A["external_calls_after"]==20484 and A["complete60_inverse"]and A["whole_function_inverse"]and A["all_original_owner_positions_unchanged"]and A["all_original_exports_unchanged"]and A["only_new_helper_exports"]and len(A["new_helpers"])==32 and A["all14_limits_unchanged"]
 parent_files={n:{k:v[k]for k in("bytes","sha256")}for n,v in P["source60"].items()};assert U["before"]==parent_files
 for root,expected in((Path(U["physical_reverse60"]),parent_files),(Path(P["source_inverse_directory"]),A["after"])):
  assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected)and len(expected)==60
  for rel,e in expected.items():reader(root/rel,e)
 files=U["after"];candidate=Path(candidate);assert len(files)==60 and {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(files)
 for rel,e in files.items():reader(candidate/rel,e)
 cp=json.loads(reader(U["client14_proof"]["path"],U["client14_proof"]));assert cp["status"]=="PASS_SINGLE_OPTIM_MODULE_EXACT14_INVERSE"and cp["whole14_inverse"]and cp["other13_modules_unchanged"]and cp["changed_modules"]==["heptatorch/optim.py"]and U["client14_changed_modules"]==["heptatorch/optim.py"]and U["all_other13_client_modules_unchanged"]
 previous_cp=json.loads(reader(cp["parent_client14_proof"]["path"],cp["parent_client14_proof"]));assert cp["parent_client14_proof"]==P["client14_proof"]and previous_cp["status"]=="PASS_EXACT14_INVERSE"and previous_cp["whole14_inverse"]
 assert cp["modules_before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in previous_cp["modules"].items()}
 assert set(cp["modules_after"])==set(cp["modules_before"])and len(cp["modules_after"])==14 and [n for n in cp["modules_before"]if cp["modules_before"][n]!=cp["modules_after"][n]]==["heptatorch/optim.py"]
 client=Path(client);assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules_after"])
 for rel,e in cp["modules_after"].items():reader(client/rel,e)
 reader(cp["optimizer_derivation"]["path"],cp["optimizer_derivation"])
 return U,P,cp,files
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING")
try:
 S,P,proof,source_files=bind_stateful_source(read,q["source"],q["candidate"],q["client"],q["expected_limits"])
 C=json.loads(read(q["cold"]["path"],q["cold"]));assert C["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and C["functions"]==4065 and C["external_calls"]==20560
 full_cold=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert full_cold["status"]=="PASS_ONE_COLD_BUILD"and full_cold["native_compiler_and_linker_processes"]==43 and full_cold["actual_elf_external_calls"]==20560 and full_cold["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]
 candidate=Path(q["candidate"]);client=Path(q["client"]);cp={"modules":proof["modules_after"]};assert q["client14"]==cp["modules"]
 actual_image=q["image"];assert actual_image==dict(path=str(Path(C["products"]["cold1"]["directory"])/"heptatorch"),**C["products"]["cold1"]["whole_products"]["heptatorch"]);read(actual_image["path"],actual_image)
 b=json.loads(read(q["build_path"],C["products"]["cold1"]["build"]));assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4065 and b["objects_reused"]is False and b["native_sha256"]==actual_image["sha256"]and len(b["units"])==42 and len(b["processes"])==43 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in b["processes"])
 prod=C["products"]["cold1"];image=prod["whole_products"]["heptatorch"];binary=Path(prod["directory"])/"heptatorch";cp={Path(rel).name:e for rel,e in proof["modules_after"].items()}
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
 assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(proof["modules_after"])
 result.update(status="PASS_SAME_IMAGE_COPY_GRADFN36_ONLY",copy_gradfn36=36,native=image,client14=cp,source=q["source"],cold=q["cold"],processes=receipts,reports=reports,all_input_bytes_and_nine_fields_unchanged=True,original_tests_comparers_and_references_unchanged=True,source_membership_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),reports=result.get("reports")),sort_keys=True),flush=True);sys.exit(result["status"]!="PASS_SAME_IMAGE_COPY_GRADFN36_ONLY")
