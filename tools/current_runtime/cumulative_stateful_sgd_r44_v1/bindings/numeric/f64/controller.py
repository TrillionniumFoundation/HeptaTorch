import concurrent.futures,copy,hashlib,json,os,stat,subprocess,sys,time,traceback,types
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
def require(value,message):
 if not value:raise ValueError(message)
def membership(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def stable():
 for p,e in list(seen.items()):read(p,e)
c=types.SimpleNamespace(read=read,pin=pin,parse=json.loads,encode=enc,write=put,require=require,membership=membership,stable=stable)
def phase(output,name,argv,stdin=None,accepted=(0,),timeout=1200):
 d=output/"phases"/name;d.mkdir(parents=True,exist_ok=False);c.write(d/"request.json",c.encode({"argv":list(map(str,argv)),"stdin":c.pin(stdin)if stdin else None,"timeout_seconds":timeout,"automatic_retry":False}));started=time.monotonic()
 with(d/"stdout").open("xb")as so,(d/"stderr").open("xb")as se:p=subprocess.run(list(map(str,argv)),input=stdin,stdout=so,stderr=se,timeout=timeout,env={"PATH":""})
 r={"exit_code":p.returncode,"seconds":time.monotonic()-started,"stdout":c.pin(c.read(d/"stdout")),"stderr":c.pin(c.read(d/"stderr"))};c.write(d/"process.json",c.encode(r));c.require(p.returncode in accepted,name+" failed; original logs retained");return r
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
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));put(O/"DERIVATION.json",enc(q["derivation"]));report=dict(status="RUNNING",full_runtime_qualified=False,default_runtime_promoted=False);phases={}
try:
 S,P,proof,source_files=bind_stateful_source(read,q["source"],q["candidate"],q["client"],q["expected_limits"])
 C=json.loads(read(q["cold"]["path"],q["cold"]));assert C["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and C["functions"]==4065 and C["external_calls"]==20560
 full_cold=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert full_cold["status"]=="PASS_ONE_COLD_BUILD"and full_cold["native_compiler_and_linker_processes"]==43 and full_cold["actual_elf_external_calls"]==20560 and full_cold["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]
 candidate=Path(q["candidate"]);client=Path(q["client"]);cp={"modules":proof["modules_after"]};assert q["client14"]==cp["modules"]
 actual_image=q["image"];assert actual_image==dict(path=str(Path(C["products"]["cold1"]["directory"])/"heptatorch"),**C["products"]["cold1"]["whole_products"]["heptatorch"]);read(actual_image["path"],actual_image)
 b=json.loads(read(q["build_path"],C["products"]["cold1"]["build"]));assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4065 and b["objects_reused"]is False and b["native_sha256"]==actual_image["sha256"]and len(b["units"])==42 and len(b["processes"])==43 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in b["processes"])
 frontend=client;image=Path(actual_image["path"]);imagepin={k:actual_image[k]for k in("bytes","sha256")};im=actual_image
 controls=Path(q["controls"]);contract=json.loads(read(q["control_inputs"]["path"],q["control_inputs"]));assert membership(controls)==sorted(contract["controls"]["members"])and len(contract["controls"]["members"])==92
 for rel,e in contract["controls"]["members"].items():read(controls/rel,e)
 protocol_component=json.loads(read(q["protocol_component"]["path"],q["protocol_component"]));assert protocol_component["status"]=="PASS_PORTABLE_PROTOCOL16_EXACT_GROUP_WORD_SOURCE" and len(protocol_component["files"])==17
 for e in protocol_component["files"]:read(e["path"],e)
 regression_component=json.loads(read(q["regression_component"]["path"],q["regression_component"]));assert regression_component["status"]=="PASS_EXACT_CLIENT14_REGRESSION72_SOURCE_BINDING"and len(regression_component["files"])==99
 for e in regression_component["files"]:read(e["path"],e)
 assert regression_component["client"]=={Path(k).name:{z:v[z]for z in("bytes","sha256")}for k,v in cp["modules"].items()}
 out=O;torchpython=Path(q["torch_python"])
 c.read(torchpython.resolve(strict=True));probe=subprocess.run([str(torchpython),"-I","-B","-c","import torch,pathlib,json;print(json.dumps({'path':str(pathlib.Path(torch.__file__).parent.parent),'version':torch.__version__,'git':torch.version.git_version}))"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,env={"PATH":""});c.write(out/"torch-probe.stdout",probe.stdout);c.write(out/"torch-probe.stderr",probe.stderr);c.require(probe.returncode==0,"actual Torch environment");torch=c.parse(probe.stdout);c.require((torch["version"],torch["git"])==("2.15.0+cpu","d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"),"fixed actual Torch")
 jobs=[]
 for name,program in[("selection234","run_selection.py")]:
  argv=[torchpython,"-I","-B",controls/"original"/program,"--binary",image,"--bindings-path",frontend,"--torch-path",torch["path"],"--output",out/name]
  if name=="selection234":argv+=["--selection-opcode","61134"]
  jobs.append((name,argv,None,(0,)if name=="selection234"else(0,1,2)))
 ownerplan=c.parse(c.read(controls/"owner16/PLAN.json"));protocolplan=c.parse(c.read(controls/"protocol16/PLAN.json"))
 for backend in("native","torch"):
  rq={"backend":backend,"output":str(out/("owner16-"+backend)),"cases":ownerplan,"client":str(frontend),"image":str(image),"image_sha256":imagepin["sha256"],"owner_path":str(controls/"helpers/owner_observer.py"),"replay_path":str(controls/"helpers/run.py")}
  jobs.append(("owner16-"+backend,[sys.executable if backend=="native"else torchpython,"-I","-B"]+(["-S"]if backend=="native"else[])+[controls/"owner16/worker.py"],c.encode(rq),(0,)))
 pq={"output":str(out/"protocol16"),"client":str(frontend),"image":im,"cases":protocolplan,"owner":{"path":str(controls/"helpers/owner_observer.py"),**c.pin(c.read(controls/"helpers/owner_observer.py"))},"replay":{"path":str(controls/"helpers/run.py"),**c.pin(c.read(controls/"helpers/run.py"))}}
 jobs.append(("protocol16",[sys.executable,"-I","-S","-B",protocol_component["runner"]["path"],"--client",frontend,"--binary",image,"--expected-image-sha256",imagepin["sha256"],"--output",out/"protocol16","--inputs-sha256",protocol_component["inputs"]["sha256"]],None,(0,)))
 jobs.append(("regression72",[sys.executable,"-I","-S","-B",Path(regression_component["package"])/"run.py","--client",frontend,"--binary",image,"--expected-image-sha256",imagepin["sha256"],"--output",out/"regression72","--inputs-sha256",regression_component["inputs"]["sha256"]],None,(0,)))
 def execute(job):
  name,argv,stdin,accepted=job;return name,phase(out,name,argv,stdin,accepted)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
  for name,result in pool.map(execute,jobs):phases[name]=result;print(json.dumps({"phase":name,"exit_code":result["exit_code"]}),flush=True)
 selection=c.parse(c.read(out/"selection234/result.json"));c.require(selection["passed"]==selection.get("observations",selection.get("cases"))==234 and selection["sessions"]==33 and not selection["failures"]and selection["source_unchanged"],"all original selection234")
 owner_native=c.parse(c.read(out/"owner16-native/REPORT.json"));owner_torch=c.parse(c.read(out/"owner16-torch/REPORT.json"));frozen_torch=c.parse(c.read(controls/"owner16/TORCH_REFERENCE.json"))
 c.require(owner_torch["torch_version"]==frozen_torch["torch_version"]=="2.15.0+cpu"and owner_torch["torch_git"]==frozen_torch["torch_git"]==torch["git"],"same actual independent Torch")
 c.require([r["id"]for r in owner_native["cases"]]==[r["id"]for r in owner_torch["cases"]]==[r["id"]for r in frozen_torch["cases"]]==[r["id"]for r in ownerplan],"complete actual16 population")
 comparisons=[]
 for actual,reference,frozen in zip(owner_native["cases"],owner_torch["cases"],frozen_torch["cases"]):
  errors=[]
  for key in("source","outputs","creation_grad_enabled","backward","gradients"):
   if actual.get(key)!=reference.get(key)or reference.get(key)!=frozen.get(key):errors.append({"field":key,"native":actual.get(key),"torch":reference.get(key),"frozen_torch":frozen.get(key)})
  if actual.get("operation")!={"ok":True}or reference.get("operation")!={"ok":True}:errors.append({"operation_native":actual.get("operation"),"operation_torch":reference.get("operation")})
  life=actual.get("audit_before_release")is True and actual.get("audit_after_release")is True and actual.get("cleanup_errors")==[]and actual.get("ownership",{}).get("only_descriptor_pages_remain")is True
  replay=actual.get("wire_owner_replay",{}).get("equal")is True
  comparisons.append({"id":actual["id"],"numerical":not errors,"full8_tables_and84_words_release":life,"literal_wire_and_full_raw_replay":replay,"errors":errors})
 c.write(out/"OWNER16_COMPARISON.json",c.encode({"cases":16,"comparisons":comparisons,"actual_Torch_reexecuted":True}))
 c.require(len(comparisons)==16 and all(r["numerical"]and r["full8_tables_and84_words_release"]and r["literal_wire_and_full_raw_replay"]for r in comparisons),"all16 numeric, full owner, and replay")
 protocol_outer=c.parse(c.read(out/"protocol16/REPORT.json"));c.require(protocol_outer["status"]=="PASS_PROTOCOL16_EXACT_CUMULATIVE_WORD_FULL_OWNER_AND_REPLAY" and protocol_outer["feature_bits"]==14323 and protocol_outer["original_worker_restored_exactly"] and protocol_outer["all_input_bytes_and_nine_fields_unchanged"],"exact cumulative word binding with complete original worker inverse")
 protocol=c.parse(c.read(out/"protocol16/actual/REPORT.json"));c.require(protocol["status"]=="PASS_PROTOCOL16_FULL_OWNER_AND_REPLAY"and(protocol["cases"],protocol["passed"],protocol["life"],protocol["replay"],protocol["complete_owner_rollback"])==(16,16,16,16,16),"all16 native protocol full rollback and owner replay")
 regression_outer=c.parse(c.read(out/"regression72/REPORT.json"));c.require(regression_outer["status"]=="PASS_ALL72_EXACT_CLIENT14_ADMISSION" and regression_outer["cases"]==regression_outer["passed"]==regression_outer["life"]==regression_outer["wire"]==72 and regression_outer["all78_original_source_files_exactly_restored"] and regression_outer["all_input_bytes_and_nine_fields_unchanged"] and regression_outer["original_population_numerical_owner_wire_predicates_unchanged"],"complete original72 exact14 admission inverse and original assertions")
 regression={}
 for name,count in[("layout16",16),("boundary24",24),("domain-view16",16),("domain-leaf16",16)]:
  rr=c.parse(c.read(out/"regression72/phases"/name/"actual/report.json"));c.require(rr["cases"]==rr["passed"]==count and rr["failed"]==0 and rr["image"]==imagepin,"same-image complete original regression")
  if name=="boundary24":c.require(rr["lifetime_passed"]==rr["full_owner_and_wire_replay_passed"]==24,"boundary24 full owner/replay")
  else:c.require(rr["complete_population"]and all(x["lifetime"]["status"]=="PASS"and x["wire_replay"]is True for x in rr["results"]),"all original lifetime/replay")
  regression[name]={"cases":count,"passed":count,"life":count,"wire":count,"report":c.pin(c.read(out/"regression72/phases"/name/"actual/report.json"))}
 assert membership(candidate)==sorted(source_files)and membership(frontend)==sorted(cp["modules"])and membership(controls)==sorted(contract["controls"]["members"])
 c.stable();reports={}
 for rel in("selection234/result.json","owner16-native/REPORT.json","owner16-torch/REPORT.json","OWNER16_COMPARISON.json","protocol16/REPORT.json","protocol16/actual/REPORT.json","regression72/REPORT.json","regression72/phases/layout16/actual/report.json","regression72/phases/boundary24/actual/report.json","regression72/phases/domain-view16/actual/report.json","regression72/phases/domain-leaf16/actual/report.json"):
  p=out/rel;reports[rel]=dict(path=str(p),**pin(read(p)))
 report.update(status="PASS_SAME_IMAGE_F64_SELECTION234_OWNER16_PROTOCOL16_REGRESSION72",source=q["source"],cold=q["cold"],image=imagepin,client=str(frontend),client14={k:{z:v[z]for z in("bytes","sha256")}for k,v in cp["modules"].items()},functions=S["functions"],external_calls=S["source_external_calls"],original_selection=dict(observations=234,passed=234,sessions=33),owner16=dict(cases=16,numerical=16,full_lifetime=16,full_wire_raw_replay=16),protocol16=dict(cases=16,passed=16,full_rollback=16,full_lifetime=16,full_wire_raw_replay=16),regression72=regression,exact14_guard_component=q["regression_component"],actual_Torch_reexecuted=True,all_original_numeric_and_owner_comparisons_unchanged=True,protocol_feature_word_binding=dict(original=5211864546506969120,cumulative=5211864546506979315,component=q["protocol_component"],old_failure_retained=True,complete_worker_inverse=True),all_input_bytes_and_nine_fields_unchanged=True,all_source_client_controls_memberships_unchanged=True,reports=reports,phases=phases)
except BaseException as e:report.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),phases=phases)
report["inputs"]=seen;rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,error=report.get("error"),reports=report.get("reports")),sort_keys=True),flush=True);sys.exit(report["status"]!="PASS_SAME_IMAGE_F64_SELECTION234_OWNER16_PROTOCOL16_REGRESSION72")
