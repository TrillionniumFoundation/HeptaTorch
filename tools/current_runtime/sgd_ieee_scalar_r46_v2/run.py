#!/usr/bin/env python3
"""Run the original scalar64, real training8 and composition52 on the public frozen SGD IEEE v2 image."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types,zlib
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

import concurrent.futures,time,traceback

def verify_source(C,source,client):
 for root,expected in((source,C["after_source60"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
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
 return build

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","wire3-package","training-package","torch-python","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));G=pathlib.Path(a.wire3_package).absolute();T=pathlib.Path(a.training_package).absolute();native=pathlib.Path(a.native).absolute();source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,G,T,source,client,native.parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.sgd-ieee-v2.public-acceptance.v1",status="RUNNING",full_pytorch_rewrite_complete=False,full_SGD_closed=False,original18_reexecuted_by_this_entry=False,expanded96_reexecuted_by_this_entry=False,native_compiler_processes_started=0)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,native_python=sys.executable)))
def save(n,v):return put(O/n,enc(v))
def launch(name,argv,stdin=None,timeout=600):
 start=time.monotonic();p=subprocess.run(argv,input=stdin,capture_output=True,timeout=timeout)
 proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"processes"/(name+".stdout"),p.stdout),stderr=put(O/"processes"/(name+".stderr"),p.stderr),stdout_EOF=True,stderr_EOF=True)
 save("processes/"+name+".json",proc);return proc
try:
 for root,name in((G,"wire3"),(T,"training")):
  d=C["dependencies"][name];dependency(root,d["index"],d["inputs"])
 GC=json.loads(read(G/"CONTRACT.json"));build=verify_native(C,native,source,client)
 tc="import importlib,json,torch;m=importlib.import_module('torch.optim.sgd');print(json.dumps({'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__}))"
 proc=launch("torch-version",[a.torch_python,"-I","-B","-c",tc],timeout=120);assert proc["exit_code"]==0;torch=json.loads(read(proc["stdout"]["path"],proc["stdout"]));assert torch["version"]==C["torch_version"]and torch["git_version"]==C["torch_git"];read(torch["source"],C["torch_sgd_source"]);read(pathlib.Path(a.torch_python).resolve(strict=True))
 def asset(name):
  e=GC["assets"][name]
  if "file"in e:b=read(G/e["file"],e["raw"])
  else:
   compressed=base64.b64decode(b"".join(read(G/x["path"],x)for x in e["chunks"]),validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();b=z.decompress(compressed,e["raw"]["bytes"]+1);assert len(b)<=e["raw"]["bytes"]and not z.unconsumed_tail;b+=z.flush();assert z.eof and not z.unused_data
  assert pin(b)==e["raw"];return b
 def scalar():
  spec=C["tests"]["scalar64"];raw=asset(spec["request_asset"]);assert pin(raw)==spec["parent_request"];old=json.loads(raw);q=copy.deepcopy(old)
  for name in("owner_observer.py","owner_client.py"):
   b=asset("helpers/"+name);assert pin(b)==spec["helpers"][name];put(O/"bound-tests/scalar64/helpers"/name,b)
  q.update(output=str(O/"scalar64"),image=str(native),expected=C["image"]["sha256"],client=str(client),torch_python=a.torch_python,torch_source=torch["source"]);q["plan"]["owner_path"]=str(O/"bound-tests/scalar64/helpers/owner_observer.py")
  inverse=copy.deepcopy(q)
  for k in("output","image","expected","client","torch_python","torch_source"):inverse[k]=old[k]
  inverse["plan"]["owner_path"]=old["plan"]["owner_path"];assert inverse==old and len(q["plan"]["cases"])==64
  assert pin(q["controller"].encode())==spec["controller"]and pin(q["worker"].encode())==spec["worker"]
  put(O/"bound-tests/scalar64/CONTROLLER.py",q["controller"].encode());put(O/"bound-tests/scalar64/REQUEST.json",enc(q));save("bindings/scalar64.json",dict(parent_request=spec["parent_request"],whole_request_inverse=True,all64_cases_unchanged=True,whole_controller_and_worker_unchanged=True,owner_and_fresh_wire_replay_predicates_unchanged=True,binding_fields=["output","image","expected","client","torch_python","torch_source","plan.owner_path"]))
  proc=launch("scalar64",[sys.executable,"-I","-B","-S",str(O/"bound-tests/scalar64/CONTROLLER.py")],enc(q),600);rp=O/"scalar64/REPORT.json";r=json.loads(read(rp))if rp.exists()else{}
  passed=proc["exit_code"]==0 and r.get("status")==spec["status"]and r.get("passed")==r.get("total")==64 and r.get("full_owner_qualification")is True and {k:r.get("image",{}).get(k)for k in("bytes","sha256")}==C["image"]and r.get("torch_version")==C["torch_version"]
  if passed:
   assert len(r["cases"])==64 and all(x["passed"]for x in r["cases"])and len(r["owner_summaries"])==64 and {x["id"]for x in r["cases"]}=={x["id"]for x in q["plan"]["cases"]}
   for e,p in r["processes"].items():
    assert e in("native","torch")and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];read(O/"scalar64"/(e+".stdout"),p["stdout"]);read(O/"scalar64"/(e+".stderr"),p["stderr"])
   assert set(r["processes"])=={"native","torch"}
   for x in r["owner_summaries"]:assert x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["every_request_response_byte_equal"]
  row=dict(passed=bool(passed),process=proc,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,summary={k:r[k]for k in("status","passed","total","full_owner_qualification","torch_version")if k in r});save("results/scalar64.json",row);print(json.dumps(dict(phase="scalar64",passed=bool(passed)),sort_keys=True),flush=True);return"scalar64",row
 def training(name):
  spec=C["tests"][name];fixed=T/"tests"/name;oldidx=json.loads(read(fixed/"INPUTS.json",spec["parent_inputs"]));newidx=json.loads(read(P/"tests"/name/"INPUTS.json",spec["inputs"]));assert set(newidx["files"])==set(oldidx["files"])=={"run.py","worker.py","EXPECTED.json","PLAN.json"}
  oldplan=json.loads(read(fixed/"PLAN.json",oldidx["files"]["PLAN.json"]));plan=json.loads(read(P/"tests"/name/"PLAN.json",newidx["files"]["PLAN.json"]));inverse=copy.deepcopy(plan);inverse["native"]=oldplan["native"];assert inverse==oldplan and plan["native"]==C["image"]
  oldexpected=json.loads(read(fixed/"EXPECTED.json",oldidx["files"]["EXPECTED.json"]));expected=json.loads(read(P/"tests"/name/"EXPECTED.json",newidx["files"]["EXPECTED.json"]));inverse=copy.deepcopy(expected);inverse.update(native=oldexpected["native"],client14=oldexpected["client14"]);assert inverse==oldexpected and expected["native"]==C["image"]and expected["client14"]==C["after_client14"]
  for n,e in newidx["files"].items():
   origin=fixed/n if n in("run.py","worker.py")else P/"tests"/name/n
   if n in("run.py","worker.py"):assert e==oldidx["files"][n]
   put(O/"bound-tests"/name/n,read(origin,e))
  put(O/"bound-tests"/name/"INPUTS.json",read(P/"tests"/name/"INPUTS.json",spec["inputs"]));save("bindings/"+name+".json",dict(parent_inputs=spec["parent_inputs"],current_inputs=spec["inputs"],whole_plan_inverse=True,whole_expected_inverse=True,whole_run_and_worker_unchanged=True))
  argv=[sys.executable,"-I","-B","-S",str(O/"bound-tests"/name/"run.py"),"--native",str(native),"--client14",str(client),"--torch-python",a.torch_python,"--torch-source",torch["source"],"--output",str(O/name),"--inputs-sha256",spec["inputs"]["sha256"]]
  proc=launch(name,argv);rp=O/name/"REPORT.json";r=json.loads(read(rp))if rp.exists()else{}
  passed=proc["exit_code"]==0 and r.get("status")==spec["status"]and r.get("cases")==r.get("passed")==spec["cases"]and r.get("native")==C["image"]and r.get("all_bound_bytes_and9_unchanged")is True and r.get("fresh_native_wire_replays")==spec["replays"]and r.get("numerical_fields")==spec["numerical_fields"]
  if name=="training":passed=passed and r.get("actual_forward_backward")is True and r.get("gradient_assignment_used")is False and r.get("native_owner_audits")==208
  row=dict(passed=bool(passed),process=proc,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,summary={k:r[k]for k in("status","cases","passed","numerical_fields","fresh_native_wire_replays","native_owner_audits","maximum_absolute_difference","errors")if k in r});save("results/"+name+".json",row);print(json.dumps(dict(phase=name,passed=bool(passed)),sort_keys=True),flush=True);return name,row
 def execute(name):return scalar()if name=="scalar64"else training(name)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=dict(ex.map(execute,("scalar64","training","composition")))
 assert set(results)=={"scalar64","training","composition"};stable();verify_source(C,source,client)
 result.update(status="PASS_PUBLIC_SGD64_TRAINING8_COMPOSITION52"if all(r["passed"]for r in results.values())else"FAIL_PRESERVED",results=results,image=dict(path=str(native),**C["image"]),source=str(source),client14=str(client),actual43_build=dict(path=str(native.parent/"build.json"),**pin(read(native.parent/"build.json"))),all46_native_products_verified=True,all43_full_process_streams_verified=True,all14_limits_unchanged=True,all_bound_input_bytes_and9_unchanged=True,frozen_scope=C["scope"],inputs=watch)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
