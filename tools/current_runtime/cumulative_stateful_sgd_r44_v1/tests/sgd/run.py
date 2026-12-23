#!/usr/bin/env python3
"""Run the frozen bounded SGD v2 gates against an explicitly supplied 7dce build."""
import argparse,concurrent.futures,copy,hashlib,json,pathlib,stat,subprocess,sys,time,traceback
P=pathlib.Path(__file__).resolve().parent
CONTRACT_SHA256="fc8a54aec1c5bd4c1e488ed0c886e64dae8affcb2c2bb5f54a2721beed1c585e"
ap=argparse.ArgumentParser(allow_abbrev=False)
for name in("native","client14","torch-python","output"):ap.add_argument("--"+name,required=True)
ap.add_argument("--repository");ap.add_argument("--source");ap.add_argument("--inputs-sha256")
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
O=pathlib.Path(a.output).absolute();assert not O.exists()and P not in O.parents and O not in P.parents
O.mkdir(parents=True,mode=0o700);watch={}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p);b=p.read_bytes();v={**pin(b),"physical":{k:str(getattr(s,k))for k in F}}
 assert v["physical"]=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert v["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 if str(p)in watch:assert watch[str(p)]==v,str(p)
 watch[str(p)]=v;return b
def members(p):return sorted(str(x.relative_to(p))for x in pathlib.Path(p).rglob("*")if x.is_file())
def save(p,v):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=enc(v);p.write_bytes(b);assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
def blob(p,b):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
def row(p):return{"path":str(p),**pin(read(p))}
report={"schema":"heptatorch.portable-sgd-v2-4065-qualification.r44.v1","status":"RUNNING","full_pytorch_rewrite_complete":False,"v2_torch_error_effects_parity":False,"historical_native_fallback":False}
save(O/"INVOCATION.json",{"argv":sys.argv,"native_python":sys.executable,"native_compiler_processes_started_by_this_entry":0})
try:
 raw=read(P/"INPUTS.json",a.inputs_sha256);I=json.loads(raw);assert I["schema"]=="heptatorch.sgd-v2-acceptance-package-inputs.r44.v1"
 assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))
 for rel,e in I["files"].items():assert not pathlib.PurePosixPath(rel).is_absolute()and".."not in pathlib.PurePosixPath(rel).parts;read(P/rel,e)
 C=json.loads(read(P/"CONTRACT.json",CONTRACT_SHA256))
 native=pathlib.Path(a.native).absolute();client=pathlib.Path(a.client14).absolute();source=pathlib.Path(a.source).absolute()if a.source else client.with_name("candidate");D=native.parent
 read(native,C["image"]);assert members(client)==sorted(C["client14"])and members(source)==sorted(C["source60"])
 for rel,e in C["client14"].items():read(client/rel,e)
 for rel,e in C["source60"].items():read(source/rel,e)
 dependency=C["parent_public"];rel=dependency["repository_relative"]
 if a.repository:R=pathlib.Path(a.repository).absolute()
 else:
  found=[p for p in(P,*P.parents)if(p/rel/"INPUTS.json").is_file()];assert found,"Use --repository for an entry outside a complete repository checkout";R=found[0]
 H=R/rel;assert members(H)==sorted(dependency["files"])
 for name,e in dependency["files"].items():read(H/name,e)
 assert pin(read(H/"INPUTS.json"))["sha256"]==dependency["inputs_sha256"]
 build=json.loads(read(D/"build.json"));assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["schema"]=="heptatorch.complete-runtime-build.v1"
 for k in("functions","complete_core_bodies_matched","units_planned","blocks","instructions","global_exports"):assert build[k]==C["build_counts"][k],k
 assert build["limits"]==C["limits"]and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]
 assert build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["source60"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["source60"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 for name,e in C["products"].items():read(D/name,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==42 and len(build["units"])==42
 processes=build["processes"];assert len(processes)==43 and{p["name"]for p in processes}==set(units)|{"link"}
 for p in processes:
  name=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]
  input_path=D/("link.request.bin"if name=="link"else name+".hepta");output_path=native if name=="link"else D/(name+".o")
  read(input_path,{"bytes":p["input_bytes"],"sha256":p["input_sha256"]});read(output_path,{"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]});stderr=read(D/(name+".stderr"),{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]});assert not stderr
  if name!="link":
   u=units[name];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]
   assert read(input_path)==read(source/"tools/current_runtime/source/units"/(name+".hepta"))
 actual_build=row(D/"build.json");source_proof=row(P/"origin/SOURCE_PROOF.json")
 one=save(O/"bindings/supplied-cold.json",{"schema":"heptatorch.verified-supplied-build-compatible-cold-binding.r44.v1","status":"PASS_ONE_COLD_BUILD","native_compiler_and_linker_processes":43,"actual_elf_external_calls":20560,"objects_reused":False,"build":actual_build,"image":C["image"],"all42_objects_and43_process_streams_verified":True,"actual_source60_and14_members_verified":True,"compiler":C["compiler"],"linker":C["linker"],"qualification_basis":"Supplied actual build receipts, fixed image and all object/stream bytes. Acceptance did not invoke a compiler.","original_cold_plan_reexecuted_by_this_entry":False})
 cold=save(O/"bindings/cold.json",{"schema":"heptatorch.portable-sgd-supplied-cold-binding.r44.v1","status":"PASS_SGD_FRESH43_NATIVE_BUILD","functions":4065,"units":42,"external_calls":20560,"cold_report":one,"products":{"cold1":{"directory":str(D),"build":pin(read(D/"build.json")),"native_processes":43,"whole_products":C["products"]}}})
 torch_code="import importlib,json,torch; m=importlib.import_module('torch.optim.sgd'); print(json.dumps({'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__}))"
 argv=[a.torch_python,"-I","-B","-c",torch_code];t=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=120)
 blob(O/"torch-identity.stdout",p.stdout);blob(O/"torch-identity.stderr",p.stderr);save(O/"torch-identity.PROCESS.json",{"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-t,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True});assert p.returncode==0
 torch_identity=json.loads(p.stdout);assert torch_identity["version"]==C["torch_version"];read(torch_identity["source"],C["torch_sgd_source"])
 native_python=str(pathlib.Path(sys.executable).resolve());read(native_python)
 def bind(before,after,name):
  changes={k:{"before":before.get(k),"after":v,"original_present":k in before}for k,v in after.items()if k not in before or before[k]!=v}
  rev=copy.deepcopy(after)
  for k,r in changes.items():
   if r["original_present"]:rev[k]=r["before"]
   else:del rev[k]
  assert rev==before
  return save(O/"bindings"/(name+".json"),{"before":before,"after":after,"changes":changes,"whole_request_inverse":True,"numerical_worker_and_comparison_predicates_unchanged":True})
 jobs=[]
 for name in C["seven"]:
  before=json.loads(read(P/"controls"/name/"REQUEST.original.json"));q=copy.deepcopy(before);worker=read(P/"controls"/name/"worker.py").decode();controller=read(P/"controls"/name/"controller.py").decode();plan=json.loads(read(P/"controls"/name/"PLAN.json"))
  assert worker==before["worker"]and controller==before["controller"]and plan==before["plan"]
  if"owner_path"in plan:plan["owner_path"]=str(P/"helpers/owner_observer.py")
  q.update(output=str(O/"new"/name),image=str(native),expected=C["image"]["sha256"],client=str(client),worker=worker,controller=controller,plan=plan)
  if"torch_python"in q:q["torch_python"]=a.torch_python;q["torch_source"]=torch_identity["source"]
  bind(before,q,name);jobs.append((name,q,P/"controls"/name/"controller.py"))
 before=json.loads(read(P/"family/REQUEST.original.json"));q=copy.deepcopy(before);controller=read(P/"family/controller.py").decode();assert q["controller"]==controller
 q.update(output=str(O/"original"),candidate=str(source),client=str(client),client14=C["client14"],source=source_proof,cold=cold,image=C["image"],public=str(H),repository=str(R),python=native_python,controller=controller)
 failure=row(P/"origin/protocol25-original-failure.json");assert{k:q["protocol_extension"]["original_failure"][k]for k in("bytes","sha256")}=={k:failure[k]for k in("bytes","sha256")};q["protocol_extension"]["original_failure"]=failure
 q["portable_runtime_binding"]={"supplied_native":str(native),"source":str(source),"active_client14":str(client),"actual_build":actual_build,"dependency_inputs":row(H/"INPUTS.json"),"no_historical_native_fallback":True}
 bind(before,q,"original-family");jobs.append(("original-family",q,P/"family/controller.py"))
 def execute(item):
  name,q,script=item;request=save(O/"requests"/(name+".json"),q);argv=[native_python,"-I","-S","-B",str(script)];start=time.monotonic()
  paths=O/"processes";paths.mkdir(exist_ok=True)
  with(paths/(name+".stdout")).open("xb")as so, (paths/(name+".stderr")).open("xb")as se:pr=subprocess.run(argv,input=enc(q),stdout=so,stderr=se,timeout=1800)
  so=paths/(name+".stdout");se=paths/(name+".stderr")
  process=save(paths/(name+".json"),{"argv":argv,"exit_code":pr.returncode,"seconds":time.monotonic()-start,"stdin":request,"stdout":{"path":str(so),**pin(so.read_bytes())},"stderr":{"path":str(se),**pin(se.read_bytes())},"stdout_EOF":True,"stderr_EOF":True})
  path=pathlib.Path(q["output"])/"REPORT.json";result=json.loads(path.read_bytes())if path.exists()else{}
  okay=pr.returncode==0 and result.get("status","").startswith("PASS")
  if name=="original-family":
   okay=okay and result.get("original82",{}).get("passed")==82 and result.get("protocol25",{}).get("passed")==25 and result.get("original52",{}).get("passed")==52 and result.get("replayed_frames")==4000 and result.get("full_owner_snapshots")==196 and result.get("full_owner_bytes")==79337024
   okay=okay and result.get("root220",{}).get("matrix156",{}).get("passed")==156 and result.get("root220",{}).get("gradfn64",{}).get("passed")==64
  elif name=="protocol63":okay=okay and result.get("summary",{}).get("passed")==63 and result.get("summary",{}).get("count")==63
  else:okay=okay and result.get("passed")==C["seven"][name]and result.get("total")==C["seven"][name]
  answer={"passed":bool(okay),"process":process,"report":{"path":str(path),**pin(path.read_bytes())}if path.exists()else None,"status":result.get("status")}
  print(json.dumps({"phase":name,**answer}),flush=True);return name,answer
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=dict(ex.map(execute,jobs))
 for path,old in list(watch.items()):read(path);assert watch[path]==old
 assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))and members(client)==sorted(C["client14"])and members(source)==sorted(C["source60"])and members(H)==sorted(dependency["files"])
 report.update(status="PASS_PORTABLE_4065_SGD_SEVEN_AND_ORIGINAL_FAMILY"if all(x["passed"]for x in results.values())else"FAIL_PRESERVED",results=results,image={"path":str(native),**C["image"]},source60=str(source),client14=str(client),actual43_build=actual_build,cold_binding=cold,torch_identity=torch_identity,inputs=watch,all_input_bytes_and_nine_fields_unchanged=True,all_original_numerical_owner_and_wire_predicates_unchanged=True,complete_request_binding_inverse=True,source_qualification_origin=source_proof,source60_all_bytes_match_origin=True,original_witness_source_inverse_not_reexecuted_here=True,native_compiler_processes_started_by_this_entry=0,native_process_receipts_verified=43,original_protocol25_extension="Only unsupported schema2 to schema3; full original program and inverse preserved",bounded_v2_error_contract="Whole native frame rollback; sequential Torch error-side-effects parity remains open",training_coverage="New stateful controls bind explicit gradients; no end-to-end momentum training claim")
except BaseException as e:
 report.update(status="FAIL_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()},inputs=watch);save(O/"REPORT.json",report);raise
rp=save(O/"REPORT.json",report);print(json.dumps({"status":report["status"],"report":rp}),flush=True);sys.exit(0 if report["status"].startswith("PASS")else 1)
