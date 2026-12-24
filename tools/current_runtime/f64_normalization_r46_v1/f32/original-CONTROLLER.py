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
def bind_stateful_baseline(reader,source_pin,candidate,client,limits):
 U=json.loads(reader(source_pin["path"],source_pin));assert U["status"]=="PASS_SOURCE_ONLY"and U["schema"]=="heptatorch.cumulative-complex-sum-stateful-sgd.full-source-inverse.r44.v1"and U["summary"]["functions"]==4065 and U["source_external_calls"]==20560 and U["unit_count"]==42
 assert U["complete60_inverse"]and U["whole_function_inverse"]and U["whole_runtime_inverse"]and U["all14_limits_unchanged"]and U["all_other4047_function_bodies_and_owners_unchanged"]and U["all_original_global_exports_retained"]and U["all_original_monolithic_positions_unchanged"]and U["all_unmoved_relative_positions_unchanged"]and U["all13_source_ACK_modules_unchanged"]and U["limits"]==limits
 assert U["changed_functions"]==["sgd_scalar64_command_v1"]and U["owner_moves"]=={"sgd_scalar64_command_v1":{"before":"scan3920v1_28","after":"scan3920v1_24"}}and len(U["new_helpers"])==17 and all(e["owner"]=="scan3920v1_24"for e in U["new_helpers"].values())
 P=json.loads(reader(U["parent_source"]["path"],U["parent_source"]));assert P["status"]=="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE"and P["functions"]==4048 and P["source_external_calls"]==20487 and P["complete60_inverse"]and P["capacity_parent60_inverse"]and P["direct60_inverse"]and P["whole_function_inverse"]and P["all_owner_positions_retained"]and P["original934_positions_retained"]and P["all_exports_and_imports_unchanged"]and P["limits"]==limits
 A=json.loads(reader(P["capacity_parent_source"]["path"],P["capacity_parent_source"]));assert A["status"]=="PASS_SOURCE_ONLY"and A["functions"]==4048 and A["external_calls_after"]==20484 and A["complete60_inverse"]and A["whole_function_inverse"]and A["all_original_owner_positions_unchanged"]and A["all_original_exports_unchanged"]and A["only_new_helper_exports"]and len(A["new_helpers"])==32 and A["all14_limits_unchanged"]and A["after"]["tools/current_runtime/build.py"]["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
 import types
 limit_path=Path(P["source_inverse_directory"])/"tools/current_runtime/build.py";limit_module=types.ModuleType("original_pinned_capacity_limits");limit_module.__file__=str(limit_path);exec(compile(reader(limit_path,A["after"]["tools/current_runtime/build.py"]),str(limit_path),"exec"),limit_module.__dict__);assert limit_module.LIMITS==limits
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

def bind_stateful_source(reader,source_pin,candidate,client,limits):
 import types
 U,parent4,oldcp,oldfiles=bind_stateful_baseline(reader,q["baseline_source"],q["baseline_candidate"],client,limits)
 read=reader
 def tree(root,pins):
  root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins)
  return {n:reader(root/n,e)for n,e in pins.items()}
 S=json.loads(read(source_pin["path"],source_pin));assert S["schema"]=="heptatorch.normalization-complex-highrank.complete-union.r46.v1"and S["status"]=="PASS_SOURCE_ONLY"and S["candidate"]==str(candidate)and S["limits"]==limits
 for key in("complete64_union_inverse","complete62_normalization_inverse","complete62_highrank_inverse","complete14_three_parent_inverse","whole_function_inverse","whole_runtime_inverse","whole_manifest_inverse","all_ABIs_preserved","all14limits_unchanged","all_existing_owners_unchanged","query_and_tensor_changes_commute_exactly","actual_query_call_multiset_unchanged"):assert S[key]is True,key
 source=tree(candidate,S["after"]);assert len(source)==64 and(S["functions"],S["unit_count"],S["external_calls_after"])==(4171,46,21568)
 parents={label:json.loads(reader(e["path"],e))for label,e in S["parents"].items()};NC=json.loads(reader(S["normalization_client_source"]["path"],S["normalization_client_source"]))
 for label,count,key in(("union",64,"before"),("normalization",62,"normalization_before"),("highrank",62,"highrank_before")):
  parent=parents[label];expected=S[key];assert len(expected)==count and tree(parent["candidate"],expected)==tree(S["source_reverse_directories"][label],expected)
  root=NC["client"]if label=="normalization"else parent["client14"];cp=NC["after"]if label=="normalization"else parent["client_after"];assert tree(root,cp)==tree(S["client_reverse_directories"][label],cp)
 assert len(tree(S["client14"],S["client_after"]))==14 and len(S["changed_functions"])==6 and len(S["new_functions"])==23 and not S["added_functions_relative_to_union"]
 comp=types.ModuleType("exact_normalization_union_source");comp.__file__=q["composition"]["path"];exec(compile(reader(comp.__file__,q["composition"]),comp.__file__,"exec"),comp.__dict__)
 def bind(self,p,e=None):
  raw=reader(p,None if isinstance(e,str)else e)
  if isinstance(e,str):assert pin(raw)["sha256"]==e
  return raw
 comp.Composition.bind=bind;c=comp.Composition(candidate);base=comp.Composition(parents["union"]["candidate"])
 assert len(c.old)==len(base.old)==4171 and list(c.old)==list(base.old)and c.ownership==base.ownership and c.builder.LIMITS==base.builder.LIMITS==limits and len(c.rows)==len(base.rows)==46
 assert {n for n in base.old if c.old[n]!=base.old[n]}==set(S["changed_functions"])
 for n,p in S["changed_functions"].items():assert reader(p["before"]["path"],p["before"])==base.old[n]and reader(p["after"]["path"],p["after"])==c.old[n]
 for n in c.old:assert c.builder.HEADER.match(c.old[n]).groups()==base.builder.HEADER.match(base.old[n]).groups()
 assert c.old["r41_selfmul_saved_check"]==base.old["r41_selfmul_saved_check"]and c.old["backward_command"]==base.old["backward_command"]
 ext=sum(sum(t.decode()in parsed["imports"]for t in c.builder.CALL.findall(raw))for entry,raw,parsed in c.rows.values());assert ext==21568
 B=json.loads(reader(q["highrank_cold_report"]["path"],q["highrank_cold_report"]));assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["source"]==source_pin and(B["functions"],B["units"],B["processes"],B["external_calls"])==(4171,46,47,21568)and B["all_three_parent_source_and_client_inverses"]
 ai=json.loads(reader(B["inputs_after"]["path"],B["inputs_after"]))
 for p,e in ai.items():reader(p,e);assert e["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}
 binding=json.loads(reader(q["source_binding"]["path"],q["source_binding"]));assert binding["status"]=="PASS_SOURCE_COLD_BINDING_ONLY"and binding["source"]==source_pin and binding["native"]==q["image"]and binding["external_ELF_RELA_count"]==21568
 authority=q["highrank_cold_authority"];assert authority["exit_code"]==0 and authority["output_complete"]and authority["output_durable"]and authority["terminal_publication_confirmed"]and not authority["cancelled"]and not authority["timed_out"]
 assert q["atomic57_original_client_required"]is True and str(client)==q["baseline_client"]and q["client14"]==oldcp["modules_after"]
 tree(client,oldcp["modules_after"]);assert len(oldcp["modules_after"])==14
 S=dict(S);S["client14_proof"]=U["client14_proof"]
 return S,parent4,oldcp,S["after"]


put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING")
try:
 S,P,proof,source_files=bind_stateful_source(read,q["source"],q["candidate"],q["client"],q["expected_limits"])
 C=json.loads(read(q["cold"]["path"],q["cold"]));assert C["status"]=="PASS_ROOT_COLD47_REBOUND"and C["functions"]==4171 and C["external_calls"]==21568
 full_cold=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert full_cold["status"]=="PASS_NATIVE_BUILD_ONLY"and full_cold["functions"]==4171 and full_cold["units"]==46 and full_cold["processes"]==47 and full_cold["external_calls"]==21568 and full_cold["all_bound_bytes_and_nine_fields_unchanged"]
 candidate=Path(q["candidate"]);client=Path(q["client"]);cp={"modules":proof["modules_after"]};assert q["client14"]==cp["modules"]
 actual_image=q["image"];assert actual_image==dict(path=str(Path(C["products"]["cold1"]["directory"])/"heptatorch"),**C["products"]["cold1"]["whole_products"]["heptatorch"]);read(actual_image["path"],actual_image)
 b=json.loads(read(q["build_path"],C["products"]["cold1"]["build"]));assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4171 and b["objects_reused"]is False and b["native_sha256"]==actual_image["sha256"]and len(b["units"])==46 and len(b["processes"])==47 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in b["processes"])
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
 assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(source_files) and {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 result.update(status="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112",source=q["source"],cold=q["cold"],image=image,client=str(client),results=results,ordinary112=112,original177=177,original30=30,original14=14,all_original_programs_and_predicates_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),results=result.get("results")),sort_keys=True),flush=True);sys.exit(result["status"]!="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112")
