#!/usr/bin/env python3
"""Run the exact original normalization494 worker and comparator against the rebuilt native image."""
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

import lzma,time,traceback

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
for n in("source-directory","native","torch-python","torch-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--execution-inputs-sha256");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if a.inputs_sha256:dependency(P,"INPUTS.json",a.inputs_sha256)
else:dependency(P,"NORMALIZATION_INPUTS.json",a.execution_inputs_sha256,False)
C=json.loads(read(P/"CONTRACT.json"));C.update(json.loads(read(P/"NORMALIZATION_CONTRACT.json")));RC=json.loads(read(P/"NORMALIZATION_RUN_CONTRACT.json"));S=pathlib.Path(a.source_directory).absolute();source=S/"candidate";client=S/"client14";native=pathlib.Path(a.native).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,S,native.parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.normalization-complex-union.public494.r46.v1",status="RUNNING",full_pytorch_rewrite_complete=False)
def ref(p):return dict(path=str(p),**pin(read(p)))
def child(label,argv,stdin=None,timeout=1200):
 start=time.monotonic()
 try:
  pr=subprocess.run(argv,input=stdin,capture_output=True,timeout=timeout,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
  v=dict(argv=argv,exit_code=pr.returncode,seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout=put(O/(label+".stdout"),pr.stdout),stderr=put(O/(label+".stderr"),pr.stderr))
 except subprocess.TimeoutExpired as e:
  v=dict(argv=argv,exit_code=None,timed_out=True,stdout_EOF=False,stderr_EOF=False,stdout=put(O/(label+".stdout"),e.stdout or b""),stderr=put(O/(label+".stderr"),e.stderr or b""))
 put(O/(label+".PROCESS.json"),enc(v));return v
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
try:
 build=verify_native(C,native,source,client);sr=verify_public_source(C,S);source_report=sr
 read(pathlib.Path(sys.executable).resolve(),RC["native_python"]);read(pathlib.Path(a.torch_python).resolve(),RC["torch_python"]);torchroot=pathlib.Path(a.torch_package).absolute()
 for rel,e in RC["torch_package"].items():read(torchroot/rel,e)
 for rel,e in RC["torch_normalization_sources"].items():read(torchroot/rel,e)
 metadata_code="import torch,json;torch.set_num_threads(1);print(json.dumps(dict(git=torch.version.git_version,version=torch.__version__,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),build=torch.__config__.show()),sort_keys=True))"
 metadata=child("torch-metadata",[a.torch_python,"-I","-B","-c",metadata_code],timeout=120);assert metadata["exit_code"]==0
 md=json.loads(read(metadata["stdout"]["path"],metadata["stdout"]));assert md["git"]==RC["torch_git"]and md["version"]==RC["torch_version"]and md["capability"]==RC["cpu_capability"]and md["threads"]==1
 original_raw=read(P/"controls/original/PLAN.json",C["controls"]["PLAN.json"]);original=json.loads(original_raw);plan=copy.deepcopy(original);plan["owner_path"]=str(P/"controls/helpers/owner_observer.py")
 assert set(plan)==set(original)and plan["cases"]==original["cases"]and plan["comparison_policy"]==original["comparison_policy"]and plan["reference"]==original["reference"]
 inv=copy.deepcopy(plan);inv["owner_path"]=original["owner_path"];assert enc(inv)==original_raw
 assert len(plan["cases"])==494 and sum(c["kind"]=="forward"for c in plan["cases"])==466 and sum(c["kind"]=="config"for c in plan["cases"])==28
 for name,e in C["helpers"].items():read(P/"controls/helpers"/name,e)
 planref=put(O/"PLAN.json",enc(plan));put(O/"PLAN.original.json",original_raw);put(O/"PLAN_RELOCATION.json",enc(dict(original_plan=C["controls"]["PLAN.json"],actual_plan=planref,changed_field="owner_path",before=original["owner_path"],after=plan["owner_path"],whole_byte_inverse=True,cases_comparison_policy_reference_and_all_other_fields_unchanged=True)))
 worker=read(P/"controls/original/worker.py",C["controls"]["worker.py"]);compare=read(P/"controls/original/compare.py",C["controls"]["compare.py"]);wp=put(O/"controls/worker.py",worker);cp=put(O/"controls/compare.py",compare)
 packed=base64.b64decode(read(P/"controls/oracle.REPORT.json.xz.b64",C["oracle_encoded"]));assert pin(packed)==C["oracle_archive"];oracle=lzma.decompress(packed);assert pin(oracle)==C["oracle_report"]
 oracle_ref=put(O/"oracle/REPORT.json",oracle);orr=json.loads(oracle);assert orr["observed"]==494 and orr["backend"]=="torch"and orr["torch_git"]==RC["torch_git"]and[r["id"]for r in orr["cases"]]==[c["id"]for c in plan["cases"]]
 binding=put(O/"SOURCE_COLD_BINDING.json",enc(dict(source=sr["source"],build=ref(native.parent/"build.json"),native=dict(path=str(native),**C["image"]),complete_source67_client14=True,complete_source67_parent64_client14_inverses=True,all50_actual_cold_processes_and53_whole_products_rechecked=True,all_input_bytes_and9_bound=True,inputs=put(O/"BOUND_INPUTS.json",enc(watch)))))
 process=child("native",[sys.executable,"-I","-B","-S",wp["path"],"--backend","native","--output",str(O/"native"),"--image",str(native),"--client",str(client),"--expected",C["image"]["sha256"]],enc(plan),1200)
 nrpath=O/"native/REPORT.json";nr=json.loads(read(nrpath))if nrpath.is_file()else None
 comparison=child("comparison",[sys.executable,"-I","-B","-S",cp["path"],"--reference",oracle_ref["path"],"--native",str(nrpath),"--plan",planref["path"],"--output",str(O/"COMPARISON.json")],timeout=120)if nr else None
 crpath=O/"COMPARISON.json";cr=json.loads(read(crpath))if crpath.is_file()else None

 checks={}
 if nr:
  checks.update(native_process_complete=process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and not process.get("timed_out"),observed_population=nr["observed"]==len(nr["cases"])==494 and nr["native_sessions"]==466,native_backend=nr["backend"]=="native",no_torch_or_numpy=nr["native_imported_oracle_modules"]==[],case_order=[x["id"]for x in nr["cases"]]==[x["id"]for x in plan["cases"]],all_observations=all(x["status"]=="PASS_OBSERVATION"for x in nr["cases"]))
 if cr:
  checks.update(comparison_process_complete=comparison["exit_code"]==0 and comparison["stdout_EOF"]and comparison["stderr_EOF"]and not comparison.get("timed_out"),all494_match=cr["cases"]==cr["passed"]==len(cr["rows"])==494 and all(x["passed"]and x["first_difference"]is None for x in cr["rows"]),original_policy=cr["policy"]==original["comparison_policy"],complete_original_comparison_bytes=pin(read(crpath))==RC["final_comparison"])
 stable();ok=bool(nr and cr and all(checks.values()))
 result.update(status="PASS_PUBLIC_ORIGINAL_NORMALIZATION494"if ok else"FAIL_PUBLIC_ORIGINAL_NORMALIZATION494_PRESERVED",source_cold_binding=binding,native=dict(path=str(native),**C["image"]),source=sr["source"],build=ref(native.parent/"build.json"),cases=494,passed=cr["passed"]if cr else 0,forward=466,config=28,checks=checks,native_process=process,comparison_process=comparison,native_report=ref(nrpath)if nr else None,comparison_report=ref(crpath)if cr else None,oracle=oracle_ref,oracle_freshly_executed=False,complete_frozen_actual_torch_reference_used=True,torch_metadata_process=metadata,torch_metadata=md,only_plan_owner_path_relocated=True,whole_plan_inverse=True,original_worker_comparator_cases_policy_seed_data_unchanged=True,all_bound_bytes_and_nine_fields_unchanged=True,full_source67_parent64_and_client14_inverses=True,fresh_wire_frames=sum(x.get("replay",{}).get("frames",0)for x in nr["cases"])if nr else 0,full_owner_replay_reads=sum(x.get("replay",{}).get("owner_reads",0)for x in nr["cases"])if nr else 0,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_NORMALIZATION_QUALIFICATION_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,passed=result.get("passed"),checks=result.get("checks"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
