import copy,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents))
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ph);assert str(p)not in seen or seen[str(p)]==row,str(p);seen[str(p)]=row
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"BINDER.py",q["binder"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING",original35_qualified=False)
try:
 S=json.loads(read(q["source"]["path"],q["source"]));C=json.loads(read(q["cold"]["path"],q["cold"]))
 assert S["status"]=="PASS_COMPLEX_QUERY_THREE_WAY_SOURCE"and S["complete60_inverse"]and S["whole_function_inverse"]and S["all_owner_positions_retained"]and S["all_exports_and_imports_unchanged"]
 assert S["functions"]==C["functions"]==4048 and S["source_external_calls"]==C["external_calls"]==20487 and C["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"
 source=Path(S["candidate"]);assert {p.relative_to(source).as_posix()for p in source.rglob("*")if p.is_file()}==set(S["source60"])and len(S["source60"])==60
 for rel,e in S["source60"].items():read(source/rel,e)
 cr=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert cr["status"]=="PASS_ONE_COLD_BUILD"and cr["native_compiler_and_linker_processes"]==43 and cr["actual_elf_external_calls"]==20487
 cp=json.loads(read(S["client14_proof"]["path"],S["client14_proof"]));client=Path(S["client14"]);assert cp["status"]=="PASS_EXACT14_INVERSE"and cp["whole14_inverse"]and cp["all14_modules_unchanged"]
 assert len(cp["modules"])==14 and {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 ci={}
 for rel,e in cp["modules"].items():
  p=client/rel;b=read(p,e);ci[p.name]=dict(path=str(p),**pin(b),mode=seen[str(p)]["mode"])
 ip=put(O/"CLIENT_INPUTS.json",enc(dict(status="EXACT14_UNCHANGED_CLIENT_SOURCE_BINDING",client_inputs=ci,source=q["source"],client_proof=S["client14_proof"])))
 raw=read(q["parent_request"]["path"],q["parent_request"]);old=json.loads(raw);d=copy.deepcopy(old)
 text=old["controller"]
 for e in q["edits"]:assert text.count(e["before"])==e["count"]==1;text=text.replace(e["before"],e["after"])
 assert text==q["controller"]
 inverse=text
 for e in reversed(q["edits"]):assert inverse.count(e["after"])==1;inverse=inverse.replace(e["after"],e["before"])
 assert inverse==old["controller"]
 read(q["parent_source"]["path"],q["parent_source"]);B=Path(q["parent"]);bp=B/"cold-v1";br=B/"candidate/tools/current_runtime/source/runtime.hepta"
 bb=read(bp/"heptatorch",q["parent_image"]);build=read(bp/"build.json");brraw=read(br)
 prod=C["products"]["cold1"];P=Path(prod["directory"]);wp=prod["whole_products"]
 nb=read(P/"heptatorch",wp["heptatorch"]);nrb=read(P/"runtime.hepta",wp["runtime.hepta"]);nbl=read(P/"build.json",wp["build.json"])
 assert pin(nrb)=={k:S["runtime"][k]for k in("bytes","sha256")}
 d.update(output=q["actual_output"],controller=text,client=str(client),client_intake=ip,images={
 "baseline":dict(binary=str(bp/"heptatorch"),sha256=pin(bb)["sha256"],build=str(bp/"build.json"),build_pin=pin(build),source=str(br),source_sha256=pin(brraw)["sha256"]),
 "candidate":dict(binary=str(P/"heptatorch"),sha256=pin(nb)["sha256"],build=str(P/"build.json"),build_pin=pin(nbl),source=str(P/"runtime.hepta"),source_sha256=pin(nrb)["sha256"])})
 inv=copy.deepcopy(d)
 for key in("output","controller","client","client_intake","images"):inv[key]=old[key]
 assert inv==old and d["cases"]==old["cases"]and len(d["cases"])==35 and d["worker"]==old["worker"]
 put(O/"controller.before.py",old["controller"].encode());runner=O/"controller.after.py";put(runner,text.encode());put(O/"matrix-request.json",enc(d))
 derivation=put(O/"DERIVATION.json",enc(dict(status="PASS_SOURCE_BINDING_ONLY",source=q["source"],cold=q["cold"],parent_request=q["parent_request"],parent_matrix_report=q["parent_matrix_report"],controller_before=pin(old["controller"].encode()),controller_after=pin(text.encode()),edits=q["edits"],whole_controller_inverse=True,whole_request_inverse=True,all35_cases_and_worker_comparer_owner_wire_unchanged=True,original_matrix_28_of35_and7_failures_retained=True,request_before=old,request_after=d)))
 before=copy.deepcopy(seen);start=time.monotonic()
 proc=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(runner)],input=enc(d),capture_output=True,timeout=3600,check=False)
 process=put(O/"PROCESS.json",enc(dict(exit_code=proc.returncode,seconds=time.monotonic()-start,stdout=put(O/"stdout",proc.stdout),stderr=put(O/"stderr",proc.stderr))))
 ar=Path(q["actual_output"])/"REPORT.json";report=json.loads(read(ar))
 assert proc.returncode in(0,1)and report["status"]in("PASS_ALL_DECLARED_QUERY_MATRIX","FAILURES_PRESERVED_ACTUAL_QUERY_MATRIX")and report["cases"]==35 and report["torch_executed"]and report["native_executed"]and report["all_input_bytes_and9fields_unchanged"],report
 for path,e in before.items():read(path,e);assert seen[path]==e,path
 result.update(status="ACTUAL_UNMODIFIED35_MATRIX_COMPLETED",report=dict(path=str(ar),**pin(ar.read_bytes())),derivation=derivation,process=process,cases=35,passed=report["passed"],failed=report["failed"],all21_complex_plain_queries_qualified=report["all21_complex_plain_queries_qualified"],both_actual_view_backward_qualified=report["both_actual_view_backward_qualified"],candidate=pin(nb),baseline=pin(bb),remaining_failures=[r for r in report["comparison"]if not r["candidate_matches_Torch"]],all_input_bytes_and_nine_fields_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),cases=result.get("cases"),passed=result.get("passed"),failed=result.get("failed"),remaining_failures=result.get("remaining_failures")),sort_keys=True),flush=True)
sys.exit(0 if result["status"]=="ACTUAL_UNMODIFIED35_MATRIX_COMPLETED"else 2)
