#!/usr/bin/env python3
"""Accept the exact cumulative4068 F64 training successor and execute fixed training8/composition52."""
import argparse,base64,concurrent.futures,copy,hashlib,json,os,pathlib,stat,subprocess,sys,time,traceback,zlib
P=pathlib.Path(__file__).absolute().parent
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","patch-package","torch-python","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
O=pathlib.Path(a.output).absolute();assert not O.exists()and O not in P.parents and P not in O.parents;O.mkdir(parents=True,mode=0o700)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def save(n,v):return put(n,enc(v))
result=dict(schema="heptatorch.cumulative4068.f64-training.portable-acceptance.v1",status="RUNNING",full_pytorch_rewrite_complete=False,native_compiler_processes_started=0,numeric_six_reexecuted_in_this_entry=False)
save("INVOCATION.json",dict(argv=sys.argv,native_python=sys.executable))
try:
 I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))
 for n,e in I["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
 C=json.loads(read(P/"CONTRACT.json"));Q=pathlib.Path(a.patch_package).absolute();parent=json.loads(read(Q/"PACKAGE_INPUTS.json",C["patch_parent_inputs"]));assert members(Q)==sorted(["PACKAGE_INPUTS.json"]+list(parent["files"]))
 for n,e in parent["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(Q/n,e)
 for name,e in C["evidence_assets"].items():
  if "file"in e:b=read(P/e["file"],e["raw"])
  else:
   encoded=b"".join(read(P/x["file"],x)for x in e["chunks"]);compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();b=z.decompress(compressed,e["raw"]["bytes"]+1);assert len(b)<=e["raw"]["bytes"]and not z.unconsumed_tail;b+=z.flush();assert z.eof and not z.unused_data and pin(b)==e["raw"]
 native=pathlib.Path(a.native).absolute();D=native.parent;source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();read(native,C["image"])
 for root,expected in((source,C["after_source60"]),(client,C["client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 build=json.loads(read(D/"build.json"));assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["schema"]=="heptatorch.complete-runtime-build.v1"and build["functions"]==4068
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source60"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source60"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==46 and len([n for n in C["products"]if n.endswith(".o")])==42
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==42 and len(build["processes"])==43 and {p["name"]for p in build["processes"]}==set(units)|{"link"}
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and read(ip)==read(source/"tools/current_runtime/source/units"/(n+".hepta"))
 tc="import importlib,json,torch;m=importlib.import_module('torch.optim.sgd');print(json.dumps({'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__}))"
 argv=[a.torch_python,"-I","-B","-c",tc];p=subprocess.run(argv,capture_output=True,timeout=120);put("torch.stdout",p.stdout);put("torch.stderr",p.stderr);save("torch.PROCESS.json",dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True));assert p.returncode==0
 torch=json.loads(p.stdout);assert torch["version"]==C["torch_version"]and torch["git_version"]==C["torch_git"];read(torch["source"],C["torch_sgd_source"]);read(pathlib.Path(a.torch_python).resolve(strict=True))
 def execute(name):
  spec=C["tests"][name];fixed=Q/"tests"/name;oldidx=json.loads(read(fixed/"INPUTS.json",spec["parent_inputs"]));newidx=json.loads(read(P/"tests"/name/"INPUTS.json",spec["inputs"]));assert set(newidx["files"])==set(oldidx["files"])=={"run.py","worker.py","EXPECTED.json","PLAN.json"}
  oldplan=json.loads(read(fixed/"PLAN.json",oldidx["files"]["PLAN.json"]));plan=json.loads(read(P/"tests"/name/"PLAN.json",newidx["files"]["PLAN.json"]));inverse=copy.deepcopy(plan);inverse["native"]=oldplan["native"];assert inverse==oldplan and plan["native"]==C["image"]
  oldexpected=json.loads(read(fixed/"EXPECTED.json",oldidx["files"]["EXPECTED.json"]));expected=json.loads(read(P/"tests"/name/"EXPECTED.json",newidx["files"]["EXPECTED.json"]));inverse=copy.deepcopy(expected);inverse.update(native=oldexpected["native"],client14=oldexpected["client14"]);assert inverse==oldexpected and expected["native"]==C["image"]and expected["client14"]==C["client14"]
  for n,e in newidx["files"].items():
   origin=fixed/n if n in("run.py","worker.py")else P/"tests"/name/n
   if n in("run.py","worker.py"):assert e==oldidx["files"][n]
   put("bound-tests/"+name+"/"+n,read(origin,e))
  put("bound-tests/"+name+"/INPUTS.json",read(P/"tests"/name/"INPUTS.json",spec["inputs"]))
  save("bindings/"+name+".json",dict(parent_inputs=spec["parent_inputs"],current_inputs=spec["inputs"],whole_plan_inverse=True,whole_expected_inverse=True,whole_run_and_worker_unchanged=True))
  argv=[sys.executable,"-I","-B","-S",str(O/"bound-tests"/name/"run.py"),"--native",str(native),"--client14",str(client),"--torch-python",a.torch_python,"--torch-source",torch["source"],"--output",str(O/name),"--inputs-sha256",spec["inputs"]["sha256"]];start=time.monotonic()
  p=subprocess.run(argv,capture_output=True,timeout=600);proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put("processes/"+name+".stdout",p.stdout),stderr=put("processes/"+name+".stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);save("processes/"+name+".json",proc)
  path=O/name/"REPORT.json";r=json.loads(read(path))if path.exists()else{}
  passed=p.returncode==0 and r.get("status")==spec["status"]and r.get("cases")==r.get("passed")==spec["cases"]and r.get("native")==C["image"]and r.get("all_bound_bytes_and9_unchanged")is True and r.get("fresh_native_wire_replays")==spec["replays"]and r.get("numerical_fields")==spec["numerical_fields"]
  if name=="training":passed=passed and r.get("actual_forward_backward")is True and r.get("gradient_assignment_used")is False and r.get("native_owner_audits")==208
  row=dict(passed=bool(passed),process=proc,report=dict(path=str(path),**pin(path.read_bytes()))if path.exists()else None,summary={k:r[k]for k in("status","cases","passed","numerical_fields","fresh_native_wire_replays","native_owner_audits","maximum_absolute_difference","errors")if k in r});save("results/"+name+".json",row);print(json.dumps(dict(phase=name,passed=bool(passed)),sort_keys=True),flush=True);return name,row
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:results=dict(ex.map(execute,("training","composition")))
 assert set(results)=={"training","composition"}
 for path,row in list(watch.items()):read(path);assert watch[path]==row
 assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))and members(source)==sorted(C["after_source60"])and members(client)==sorted(C["client14"])
 result.update(status="PASS_PORTABLE_CUMULATIVE4068_ACTUAL_TRAINING8_COMPOSITION52"if all(r["passed"]for r in results.values())else"FAIL_PRESERVED",results=results,image=dict(path=str(native),**C["image"]),source=str(source),client14=str(client),actual43_build=dict(path=str(D/"build.json"),**pin(read(D/"build.json"))),all46_native_products_verified=True,all43_full_process_streams_verified=True,all14_limits_unchanged=True,original_six_numeric_same_image_qualification=C["numeric_six_snapshot"],numeric_six_reexecuted_in_this_entry=False,all_bound_bytes_and9_unchanged=True,inputs=watch)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=save("REPORT.json",result);print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
