#!/usr/bin/env python3
"""Run unchanged Complex 2/35/56 and training 8/composition 52 controls on the rebuilt native image."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,struct,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row

import concurrent.futures,lzma,time,traceback

def norm(e):return{k:e[k]for k in("bytes","sha256")}
def verify_source(C,source,client):
 for root,expected in((source,C["after_source67"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 assert len(C["after_source67"])==67 and len(C["after_client14"])==14
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and len(C["limits"])==14 and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source67"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source67"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==53 and len([n for n in C["products"]if n.endswith(".o")])==49
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==49 and len(build["processes"])==50 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
 objs={};relas=0
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  raw=read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));out=read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and raw==read(source/"tools/current_runtime/source/units"/(n+".hepta"));objs[n]=out
   off=struct.unpack_from("<Q",out,40)[0];esize,count=struct.unpack_from("<HH",out,58)
   for i in range(count):
    h=struct.unpack_from("<IIQQQQIIQQ",out,off+i*esize)
    if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==C["counts"]["external_calls"]==21866
 request=b"HIACGS01"+struct.pack("<3Q",49,4,0)+b"step"+b"".join(struct.pack("<Q",len(objs[u["name"]]))+objs[u["name"]]for u in build["units"])
 assert read(D/"link.request.bin")==request
 assert read(D/"runtime.hepta")==read(source/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(source/"tools/current_runtime/source/manifest.json")
 for k,n in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"toolchain"/n,C[k])
 return build
def verify_public_source(C,S):
 sr=json.loads(read(S/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_SOURCE67_PARENT64_INVERSE"
 sp=json.loads(read(sr["source"]["path"],sr["source"]));assert sp["functions"]==4195 and sp["unit_count"]==49 and sp["external_calls_after"]==21866 and sp["complete64_parent_inverse"]and sp["complete14_client_inverse"]and sp["all_existing_ABIs_preserved"]and sp["all14limits_unchanged"]
 assert{n:norm(e)for n,e in sp["after"].items()}==C["after_source67"]and{n:norm(e)for n,e in sp["client_after"].items()}==C["after_client14"]
 for rel,e in C["before_source64"].items():assert read(S/"parent18c/candidate"/rel,e)==read(S/"reverse-parent64"/rel,e)
 for rel,e in C["before_client14"].items():assert read(S/"parent18c/client14"/rel,e)==read(S/"reverse-client-parent14"/rel,e)
 parent=json.loads(read(sr["parent_report"]["path"],sr["parent_report"]));assert parent["status"]=="PASS_PUBLIC_SOURCE64_THREE_PARENT_INVERSES"
 psp=json.loads(read(parent["source"]["path"],parent["source"]));assert psp["complete_source64_and_client14_inverses"]and psp["complete_normalization62_and_highrank62_inverses"]and psp["parent4148_complete_inverse_checked_by_published_parent_entry"]and psp["all_owners_ABIs_and14limits_unchanged"]
 for evidence in(sr["inputs"],parent["inputs"]):
  for path,e in json.loads(read(evidence["path"],evidence)).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 return sr

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source-directory","native","python","torch-python","torch-package","torch-source","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--execution-inputs-sha256");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if a.inputs_sha256:dependency(P,"INPUTS.json",a.inputs_sha256)
else:dependency(P,"CORE_INPUTS.json",a.execution_inputs_sha256,False)
C=json.loads(read(P/"CONTRACT.json"));C.update(json.loads(read(P/"CORE_CONTRACT.json")));RC=json.loads(read(P/"CORE_RUN_CONTRACT.json"));S=pathlib.Path(a.source_directory).absolute();source=S/"candidate";client=S/"client14";native=pathlib.Path(a.native).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,S,native.parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.normalization-complex-union.public-core.r46.v1",status="RUNNING",full_complex_ad_complete=False,full_pytorch_rewrite_complete=False,parent_f64338_failure_preserved=True)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
def ref(p):return dict(path=str(p),**pin(read(p)))
def norm(e):return{k:e[k]for k in("bytes","sha256")}
def child(label,argv,stdin=None,timeout=1200):
 start=time.monotonic()
 try:
  pr=subprocess.run(argv,input=stdin,capture_output=True,timeout=timeout,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
  record=dict(argv=argv,exit_code=pr.returncode,seconds=time.monotonic()-start,stdout=put(O/"processes"/(label+".stdout"),pr.stdout),stderr=put(O/"processes"/(label+".stderr"),pr.stderr),stdout_EOF=True,stderr_EOF=True)
 except subprocess.TimeoutExpired as e:
  record=dict(argv=argv,exit_code=None,timed_out=True,stdout=put(O/"processes"/(label+".stdout"),e.stdout or b""),stderr=put(O/"processes"/(label+".stderr"),e.stderr or b""),stdout_EOF=False,stderr_EOF=False)
 put(O/"processes"/(label+".PROCESS.json"),enc(record));return record
try:
 build=verify_native(C,native,source,client);sr=verify_public_source(C,S);source_report=sr
 torchroot=pathlib.Path(a.torch_package).absolute()
 for n,e in RC["torch_package"].items():read(torchroot/n,e)
 read(pathlib.Path(a.python).resolve(),RC["native_python"]);read(pathlib.Path(a.torch_python).resolve(),RC["torch_python"]);read(pathlib.Path(a.torch_source).absolute(),RC["torch_source"])
 allbound=put(O/"binding/ALL_INPUTS.json",enc(watch));B=dict(schema="heptatorch.complex-ad.public-source-cold-binding.r46.v1",status="PASS_SOURCE_COLD_BINDING_ONLY",source=source_report["source"],build=ref(native.parent/"build.json"),native=dict(path=str(native),**C["image"]),client14_directory=str(client),client14_pins={n:dict(path=str(client/n),**e)for n,e in C["after_client14"].items()},all_bound_inputs=allbound,expected=dict(functions=4195,units=49,external_calls=21866,source_files=67),cold_products={n:dict(path=str(native.parent/n),**e)for n,e in C["products"].items()},whole62_inverse_rechecked=True,whole14_inverse_rechecked=True,complete4148_parent_functions_rechecked=True,all_old_owners_and_ABIs_preserved=True,all14limits_unchanged=True,all_actual_cold_processes_rechecked=True,numerical_qualification=False,cold_authority_kind="50 actual builder subprocess receipts, each exit0/EOF and exact full input/output; outer H authority supplied separately")
 binding=put(O/"binding/BINDING.json",enc(B))

 original_raw=read(P/"tests/complex35/original/REQUEST.json");original=json.loads(original_raw)
 control0=read(P/"tests/complex35/original/controller.py");control=read(P/"tests/complex35/controller.py");der=json.loads(read(P/"tests/complex35/DERIVATION.json"))
 assert control0.count(der["before"].encode())==1 and control0.replace(der["before"].encode(),der["after"].encode(),1)==control and control.replace(der["after"].encode(),der["before"].encode(),1)==control0
 r=copy.deepcopy(original);r.update(source=B["source"],cold=B["build"],client=str(client),output=str(O/"complex35"),python=a.python,torch_python=a.torch_python,controller=control.decode(),binding=binding)
 r["helpers"]={n:dict(path=str(P/"tests/helpers"/n),**norm(e))for n,e in original["helpers"].items()};r["supervisor"]=dict(path=str(P/"tests/helpers/current_runtime_process.py"),**norm(original["supervisor"]))
 r["frozen_reports"]={n:dict(path=str(P/"tests/complex35/references"/(n+".REPORT.json")),**norm(e))for n,e in original["frozen_reports"].items()}
 allowed={"source","cold","client","output","python","torch_python","controller","binding","helpers","supervisor","frozen_reports"}
 assert all(r.get(k)==original.get(k)for k in(set(r)|set(original))-allowed)
 inv=copy.deepcopy(r)
 for k in allowed:
  if k not in original:inv.pop(k,None)
  else:inv[k]=original[k]
 assert inv==original and enc(inv)==original_raw and r["cases"]==original["cases"]and r["worker"]==original["worker"]and len(r["cases"])==35
 for n,e in original["helpers"].items():put(O/"controls/complex35/inputs"/n,read(P/"tests/helpers"/n,e))
 prepared=put(O/"controls/complex35/REQUEST.json",enc(r));put(O/"controls/complex35/REQUEST_INVERSE.json",enc(dict(original=ref(P/"tests/complex35/original/REQUEST.json"),whole_inverse=True,environment_fields_changed=sorted(k for k in r if r.get(k)!=original.get(k)),population_worker_predicates_deadlines_unchanged=True)))
 two0=read(P/"tests/two/original.py");two=read(P/"tests/two/controller.py");td=json.loads(read(P/"tests/two/DERIVATION.json"))
 assert two0.count(td["before"].encode())==1 and two0.replace(td["before"].encode(),td["after"].encode(),1)==two and two.replace(td["after"].encode(),td["before"].encode(),1)==two0
 t=dict(binding=binding,original_report=ref(P/"tests/complex35/original/REPORT.json"),original_request=prepared,output=str(O/"complex2"),program=two.decode(),worker=ref(P/"tests/complex35/worker.py"),torch_package=str(torchroot));put(O/"controls/two.REQUEST.json",enc(t))
 requests={"complex2":(["/usr/bin/python3","-I","-B","-S",str(P/"tests/two/controller.py")],enc(t),300),"complex35":(["/usr/bin/python3","-I","-B","-S",str(P/"tests/complex35/controller.py")],enc(r),1300)}
 for label in("training","composition"):
  D=P/"tests"/label;index=json.loads(read(D/"INPUTS.json"));oldfiles={n:read(D/n,e)for n,e in index["files"].items()}
  oldE=json.loads(oldfiles["EXPECTED.json"]);oldP=json.loads(oldfiles["PLAN.json"]);assert oldP["native"]==oldE["native"]and len(oldP["cases"])=={"training":8,"composition":52}[label]
  E=copy.deepcopy(oldE);E["native"]=C["image"];E["client14"]=C["after_client14"];plan=copy.deepcopy(oldP);plan["native"]=C["image"]
  inv=copy.deepcopy(plan);inv["native"]=oldP["native"];assert enc(inv)==oldfiles["PLAN.json"]
  inv=copy.deepcopy(E);inv["native"]=oldE["native"];inv["client14"]=oldE["client14"];assert enc(inv)==oldfiles["EXPECTED.json"]
  assert E["torch_source"]==RC["torch_source"];newfiles={**oldfiles,"EXPECTED.json":enc(E),"PLAN.json":enc(plan)};D2=O/"controls"/label
  for n,b in newfiles.items():put(D2/n,b)
  I=copy.deepcopy(index);I["files"]={n:pin(b)for n,b in newfiles.items()};ip=put(D2/"INPUTS.json",enc(I))
  put(O/"controls"/(label+".INVERSE.json"),enc(dict(only_native_and_client14_identity_rebound=True,whole_plan_expected_inverse=True,original_inputs=ref(D/"INPUTS.json"),worker_controller_case_values_tolerances_unchanged=True)))
  requests[label]=([sys.executable,"-I","-B","-S",str(D2/"run.py"),"--native",str(native),"--client14",str(client),"--torch-python",a.torch_python,"--torch-source",a.torch_source,"--output",str(O/label),"--inputs-sha256",ip["sha256"]],None,1200)
 cbraw=read(P/"tests/complex56/ORIGINAL_REQUEST.json");cb0=json.loads(cbraw);cb=copy.deepcopy(cb0)
 packed=base64.b64decode(read(P/"tests/complex56/baseline.xz.b64",C["complex56_baseline_base64"]));assert pin(packed)==C["complex56_baseline_archive"]
 baseline=lzma.decompress(packed);assert pin(baseline)==C["complex56_baseline"];base=put(O/"legacy-baseline/heptatorch",baseline,0o500)
 cb.update(source=B["source"],client=str(client),output=str(O/"complex56"),torch_python=a.torch_python);cb["images"]={"baseline":base,"candidate":B["native"]};cb["plan"]["owner_path"]=str(P/"tests/helpers/owner_observer.py")
 inv=copy.deepcopy(cb)
 for k in("source","client","output","torch_python","images"):inv[k]=cb0[k]
 inv["plan"]["owner_path"]=cb0["plan"]["owner_path"];assert enc(inv)==cbraw and len(cb["plan"]["cases"])==56 and cb["worker"]==read(P/"tests/complex56/worker.py").decode()and cb["controller"]==read(P/"tests/complex56/controller.py").decode()
 put(O/"controls/complex56.REQUEST.json",enc(cb));put(O/"controls/complex56.INVERSE.json",enc(dict(whole_request_inverse=True,original_request=ref(P/"tests/complex56/ORIGINAL_REQUEST.json"),cases_comparison_tolerances_worker_controller_unchanged=True,baseline_image_exact=True)))
 requests["complex56"]=([sys.executable,"-I","-B","-S",str(P/"tests/complex56/controller.py")],enc(cb),300)

 with concurrent.futures.ThreadPoolExecutor(max_workers=5)as pool:
  futures={k:pool.submit(child,k,*v)for k,v in requests.items()};processes={k:f.result()for k,f in futures.items()}
 rows={};actual={}
 for label in requests:
  path=O/label/"REPORT.json";record=processes[label];report=None
  if path.is_file():report=json.loads(read(path));actual[label]=report
  rows[label]=dict(process=record,report=ref(path)if report else None,passed=report.get("passed",0)if report else 0,status=report.get("status")if report else None,qualified=False)
  full=record.get("exit_code")==0 and record.get("stdout_EOF")and record.get("stderr_EOF")and not record.get("timed_out")
  if not report:continue
  if label=="complex2":good=report["status"]=="PASS_ORIGINAL_COMPLEX_AD_TWO"and report["cases"]==report["passed"]==2 and report["fresh_actual_torch_matches_original_reference"]and report["all_input_bytes_and_nine_fields_unchanged"]and all(x["qualified"]and x["lifetime"]["status"]=="PASS"and x["replay"]["all_owner_raw_equal"]for x in report["comparison"])
  elif label=="complex35":good=report["status"]=="PASS_ALL_DECLARED_QUERY_MATRIX"and report["cases"]==report["passed"]==35 and report["failed"]==0 and report["all_input_bytes_and9fields_unchanged"]and report["actual_Torch35_frozen_reference_used"]and all(x["candidate_matches_Torch"]and x["whole_owner_replay"]for x in report["comparison"])
  elif label in("training","composition"):
   count,status,replays={"training":(8,"PASS_ACTUAL_TRAINING8_AND_CHECKPOINT_RESTART",16),"composition":(52,"PASS_ACTUAL_NATIVE_TORCH_POPULATION",52)}[label]
   good=report["status"]==status and report["cases"]==report["passed"]==count and report["fresh_native_wire_replays"]==replays and report["native"]==C["image"]and report["all_bound_bytes_and9_unchanged"]and not report["errors"]
  else:
   ex=json.loads(read(P/"tests/complex56/BASELINE_EXPECTED.json"))
   good=report["status"]=="PASS_COMPLEX_SUM56"and report["passed"]==report["total"]==56 and len(report["cases"]["candidate"])==56 and all(x["complete_owner_replay"]and x["passed"]for x in report["cases"]["candidate"])and{n:v["exit_code"]for n,v in report["authorities"].items()}==ex["codes"]and all(v["stdout_EOF"]and v["stderr_EOF"]for v in report["authorities"].values())and{x["id"]:[x["observed"],x["passed"],x["complete_owner_replay"]]for x in report["cases"]["baseline"]}==ex["observations"]
  rows[label]["qualified"]=bool(full and good)
 stable();ok=len(rows)==5 and all(v["qualified"]for v in rows.values())
 result.update(status="PASS_PUBLIC_ORIGINAL_2_35_56_8_52"if ok else"FAIL_PUBLIC_ORIGINAL_POPULATIONS_PRESERVED",source_cold_binding=binding,native=B["native"],source=B["source"],build=B["build"],tests=rows,original_population_predicates_tolerances_deadlines_unchanged=True,full_owner_and_fresh_replay_required=True,source67_client14_fully_bound=True,all50_actual_cold_processes_rechecked=True,all_bound_input_bytes_and9_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_QUALIFICATION_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),tests={k:dict(status=v["status"],passed=v["passed"],qualified=v["qualified"],report=v["report"])for k,v in result.get("tests",{}).items()}),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
