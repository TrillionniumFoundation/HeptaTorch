#!/usr/bin/env python3
"""Whole newrel8v2exact240d4341 machine64 readback from actual local65; no compiler/linker/application invocation."""
import ast,hashlib,json,os,resource,signal,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/runtime-binding-v2/package")
BUILD_ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/runtime65-v1")
OUT=HERE/"result"
ORIGINAL=HERE/"ORIGINAL_MACHINE64_CONTROLLER.py"
SUPERVISOR=HERE/"ORIGINAL_SUPERVISED65.py"
ARTIFACT=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829")
EXPECTED_COUNTS={"functions":4671,"blocks":45335,"instructions":215204,"external_calls":27476,"unit_count":64}
EXPECTED_LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
EXPECTED_ENTRY={"bytes":11421,"sha256":"c73842e258bea2745aad03a95bf6c93beb7f7c5b7e3390854f215a5db3708cea"}
EXPECTED_PROFILE={"bytes":86249,"sha256":"eb327ca30ddd0aa0b1949566884c7b95de7c2ba9588ace9cc7249893f6ea6468"}
EXPECTED_REPORT={"bytes":217011,"sha256":"fbb5307bd1df14b3c246fb936b4a4bb93c8f68b5733c12fb3666a1ec7e2a1a66"}
EXPECTED_BUILD={"bytes":108992,"sha256":"13199bdb6112260a179afe94e20b229b961454db86fbe3ded52e8acae8a5da20"}
EXPECTED_IMAGE={"bytes":16252928,"sha256":"a5c2d4018ceb57d1e6060016ac988d9660d273db755042afb3d48cea95890418"}
BLOCK_SPEC=[{"name":"source_population_and_original_modules","offset":21291,"bytes":2331,"sha256":"a434d0e3f83c30501437118abddcc51b9b76eb2cad58563b8d4f04e05b4c7c21"},{"name":"entire_builder_linker_identity_relation","offset":23622,"bytes":2508,"sha256":"0a99cc4c7e48d933a73e29ca4f85085bd12f9797d9849b718f3548ee60b82637"},{"name":"all70_original_build_input_roles","offset":28125,"bytes":1287,"sha256":"5ab6315e28379aca407af993365836e378043afff9d175ca402b4144a335fe18"},{"name":"all64_full_source_object_call_stack_and_image_readback","offset":29412,"bytes":7167,"sha256":"40404e064bbcd50b97f14509e2538d55ff8d6634fd62109ca4ab03f9afe4ec6e"},{"name":"complete_original_startup_invocation","offset":36579,"bytes":498,"sha256":"4f568c868247a72814dcbd461dbcfc74a75d16462b3304911cdaf0e3ebb4505f"}]
WATCH={};VERSIONS={}
def preload(path,expected):
 b=path.read_bytes()
 if {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}!=expected:raise ValueError("fixed original control "+str(path))
 return b
raw=preload(ORIGINAL,{"bytes":43046,"sha256":"f5f07ff1ad2fe276c2e7b5f389307da29ebed8f7f2582a1df4624109d12830fd"})
tree=ast.parse(raw,filename=str(ORIGINAL))
HELPERS=("need","pin","ident","unique","parse","encode","read","put","module","audit","clean","version","observed","document","exact_row","metadata","original_header_helper")
selected=[]
for name in HELPERS:
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name]
 if len(nodes)!=1:raise ValueError("one unchanged original helper "+name)
 selected.append(nodes[0])
exec(compile(ast.Module(body=selected,type_ignores=[]),str(ORIGINAL),"exec",dont_inherit=True,optimize=0),globals())
ORIGINAL_TEXT=raw.decode()
def block(name):
 spec=next(x for x in BLOCK_SPEC if x["name"]==name);text=ORIGINAL_TEXT[spec["offset"]:spec["offset"]+spec["bytes"]]
 need(pin(text.encode())==ident(spec),"whole original computational block "+name)
 if name=="entire_builder_linker_identity_relation":
  for edit in [{'before': '4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337', 'after': '77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de'}]:
   need(text.count(edit["before"])==1,"one complete builder block edit");text=text.replace(edit["before"],edit["after"],1)
  need(pin(text.encode())=={'bytes': 2508, 'sha256': '2e6cda0d0492dc3306de4960b7b65746eae9ddfde7bdead8cc3abcaff18c3693'},"complete independently derived builder role block")
  need(read({"path":str(HERE/"DERIVED_BUILDER_BLOCK.py"),**{'bytes': 2508, 'sha256': '2e6cda0d0492dc3306de4960b7b65746eae9ddfde7bdead8cc3abcaff18c3693'}})==text.encode(),"whole fixed derived block bytes")
 exec(compile("if True:\n"+text,str(ORIGINAL)+":"+name,"exec",dont_inherit=True,optimize=0),globals())
def timed_out(signum,frame):raise TimeoutError("original600-second machine stage")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated assertion-enabled machine reader")
need(not OUT.exists(),"new independent machine output")
OUT.mkdir(parents=True)
started=time.monotonic();cpu=time.process_time();deadline=started+600
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original unlimited CPU limit")
os.nice(19-os.getpriority(os.PRIO_PROCESS,0));need(os.getpriority(os.PRIO_PROCESS,0)==19,"original machine stage nice19")
signal.signal(signal.SIGALRM,timed_out);signal.alarm(600)
sys.addaudithook(audit)
R={"schema":"heptatorch.newrel8v2exact240d4341.local-machine64.actual-original-blocks.v1","status":"STARTED","error":None,"units_decoded":0,"compiler_execution":False,"linker_execution":False,"native_application_execution":False,"whole_Owner_qualification":False,"hard_resource_qualification":False,"cgroup_qualification":None,"full_SOURCE_admission":None,"Core":False,"full_PyTorch":False,"historical_H_completion_claimed":False,"local_policy":{"wall_seconds":600,"RLIMIT_AS":4294967296,"nice":19,"aggregate_cgroup_unavailable":True},"original14_limits":EXPECTED_LIMITS}
Q={};context=None
try:
 self_row,self_raw=observed(Path(__file__).resolve(),1048576);read({"path":str(ORIGINAL),**pin(raw)})
 put("CONTROLLER.py",self_raw);put("ORIGINAL_COMPUTATION_BLOCKS.json",encode(BLOCK_SPEC))
 supervisor_raw=read({"path":str(SUPERVISOR),"bytes":21943,"sha256":"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"})
 E=module("explicit_newrel8v2exact240d4341_complete113_entry",{"path":str(HERE/"ENTRY.py"),**EXPECTED_ENTRY},EXPECTED_ENTRY);need(E.EXPECTED_PROFILE==EXPECTED_PROFILE,"only fixed candidate profile")
 context=E.load(PACKAGE);profile=context["profile"]
 need(profile["original14_limits"]==EXPECTED_LIMITS and profile["source_counts"]=={"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64},"complete new source profile and14 caps")
 need(profile["original_supervised_gate"]=={"timeout_seconds":600,"memory_max_bytes":4294967296}and profile["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120},"unchanged original gate declarations")
 need(profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"no inherited qualification")
 source_rows={}
 for group,prefix,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  rows={}
  for name,identity in profile["files"].items():
   if name.startswith(prefix+"/"):rows[name[len(prefix)+1:]]={"path":str(E.relative(PACKAGE,name)),**identity}
  need(len(rows)==count,"full original indexed population");source_rows[group]=rows
 Q.update(source_index=put("CANONICAL_SOURCE_INDEX.json",encode({"schema":"heptatorch.newrel8v2exact240d4341.local-machine64.source-index.v1",**source_rows,"counts":EXPECTED_COUNTS,"original_limits":EXPECTED_LIMITS})),expected_source_counts=EXPECTED_COUNTS,limits=EXPECTED_LIMITS)
 report_row,report_raw=observed(BUILD_ROOT/"REPORT.json")
 need(ident(report_row)==EXPECTED_REPORT,"whole actual local65 report")
 S=document(report_raw)
 need(S["schema"]=="heptatorch.rel8v2-exact240d4341.new-local-original65-diagnostic.v1"and S["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and S["exit_code"]==0 and S["stdout_EOF"]and S["stderr_EOF"]and S["whole_inputs_after_equal"]and not S["cleanup_actions"],"actual new local65 terminal and complete inputs")
 need(S["aggregate_cgroup_enforced"]is False and S["hard_resource_qualification"]is False and S["native_application_executed"]is False and S["whole_machine_readback"]is False and S["original14_limits"]==EXPECTED_LIMITS,"explicit non-CI resource and qualification boundary")
 need(S["original_wall_seconds"]==600 and S["elapsed_seconds"]<=600 and S["original_per_tool_wall_seconds"]==120 and S["requested_memory_bytes"]==4294967296,"same actual requested600/120/4GiB")
 need(len(S["whole_inputs_before"])==116,"all113 package plus2tool pluscontroller actual inputs")
 for path,row in S["whole_inputs_before"].items():
  b,v=E.read(Path(path),row);s=Path(path).stat()
  need(list(v)==[row["physical_fields"][i]for i in(0,1,2,5,6,7,8)]and s.st_uid==row["physical_fields"][3]and s.st_gid==row["physical_fields"][4],"same newly observed build input physical identity")
  read({"path":path,**ident(row)})
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  Q[role]={"path":str(Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/runtime-binding-v2/toolchain")/name),**profile["toolchain"][role]};read(Q[role])
 COLD=BUILD_ROOT/"cold";Q["build"]={"path":str(COLD/"build.json"),**EXPECTED_BUILD};Q["native"]={"path":str(COLD/"heptatorch"),**EXPECTED_IMAGE}
 J,build_raw=metadata(Q["build"],COLD/"build.json")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and J["limits"]==EXPECTED_LIMITS and J["complete_core_bodies_matched"]==4671,"actual full original build")
 need(len(J["units"])==64 and len(J["processes"])==65 and J["link_exit"]==0,"exact actual complete65 population")
 need(all(J[k]==EXPECTED_COUNTS[k]for k in("functions","blocks","instructions")),"new full source counts")
 need(all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["elapsed_seconds"]<=120 and p["stderr_bytes"]==0 for p in J["processes"]),"all original65 actual process terminal records")
 need(J["processes"]==S["products"]["actual_tool_processes"]and ident(S["build"])==EXPECTED_BUILD and ident(S["products"]["image"])==EXPECTED_IMAGE,"complete actual product roles")
 product={"units":[{"name":x["name"],"source":x["source"],"object":ident(x["object"]),"stderr":ident(x["stderr"])}for x in S["products"]["objects"]],"link_payload":ident(S["products"]["link_request"])}
 binding={"source_summary":{k:J[k]for k in("source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies")}}
 put("ACTUAL_LOCAL65_ROLE_ADAPTER.json",encode({"original_report":report_row,"original_build":Q["build"],"product_view":product,"source_summary_from_actual_build":binding["source_summary"],"CI_report_fabricated":False,"runtime_observed_child_argv_claimed":False}))
 block("source_population_and_original_modules")
 Q["new_local_executed_builder_relation"]={"path":str(HERE/"NEW_LOCAL_EXECUTED_BUILDER_RELATION.json"),**{'bytes': 40718, 'sha256': '15402fea9a2262a46050c2f59373f0df7dc369aaea500679845393ac640d39f4'}}
 read(Q["new_local_executed_builder_relation"])
 block("entire_builder_linker_identity_relation")
 need(read(Q["new_local_executed_builder_relation"])==encode(expected_relation) and ident(J["inputs"][builder_row["path"]])==ident(builder_row),"whole independently prepared builder relation equals full original calculation and actual build input")
 put("COMPLETE_EXECUTED_BUILDER_RELATION.json",encode(expected_relation))
 need(J["compiler_sha256"]==Q["compiler"]["sha256"]and J["linker_sha256"]==Q["linker"]["sha256"]and J["stack_inspector_sha256"]==profile["stack_inspector"]["sha256"],"all actual tools match exact original identities")
 fixed_header={
  "header_parent_source":{"path":str(ARTIFACT/"toolchain/build/sources/parent-linker.hepta"),"bytes":307129,"sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},
  "header_candidate_source":{"path":str(ARTIFACT/"toolchain/build/sources/candidate-linker.hepta"),"bytes":309879,"sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},
  "header_source_derivation":{"path":str(ARTIFACT/"toolchain/build/sources/page_stack_source.py"),"bytes":7824,"sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"},
  "header_model":{"path":str(HERE/"CHECK_COMPLETE_ORIGINAL_HEADER.py"),"bytes":24974,"sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"}}
 for row in fixed_header.values():read(row)
 Q.update(fixed_header)
 block("all70_original_build_input_roles")
 block("all64_full_source_object_call_stack_and_image_readback")
 block("complete_original_startup_invocation")
 startup_row=put("COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",encode(startup))
 proof={"new_builder_relation_role":"independently prepared full source82-to-executed relation joined to actual J.inputs; original native REPORT untouched","builder_block_exact_edits":[{'before': '4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337', 'after': '77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de'}],"other_four_original_computation_blocks_unchanged":True,"schema":"heptatorch.newrel8v2exact240d4341.local-machine64.complete-proof.v1","source_index":Q["source_index"],"native":Q["native"],"actual_local65_report":report_row,"original_build":Q["build"],"original_inspector":inspector_row,"executed_builder":builder_row,"original_limits":M.LIMITS,"units":units,"complete_stack":budget,"original_processes":J["processes"],"complete_link_payload":pin(link),"pinned_builder_linker_launch_contract":linker_launch_contract,"original65_child_argv_cwd_env_runtime_observed":False,"complete_current_startup":startup,"all64_call_matrices_recomputed":True,"all64_machine_frames_decoded":True,"hard_resource_qualification":False,"historical_H_job_completion_claimed":False,"full_SOURCE_admission":None,"native_executed":False,"numerical_qualification":None,"original_computation_blocks":BLOCK_SPEC}
 proof_raw=encode(proof);packed=zlib.compress(proof_raw,9);d=zlib.decompressobj();decoded=d.decompress(packed,len(proof_raw)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==proof_raw,"complete proof CRC EOF and lossless bytes")
 proof_pin={"compressed":put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib",packed),"decoded":pin(proof_raw)}
 E.recheck(context)
 for path,(row,before)in VERSIONS.items():
  _,after=E.read(Path(path),row);need(tuple(after)==before,"same new metadata physical identities")
 need(time.monotonic()<=deadline,"original600-second complete machine readback deadline")
 R.update(builder_relation_source="whole actual source82 and executed builder independently rejoined to actual build inputs",builder_block_exact_edits=[{'before': '4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337', 'after': '77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de'}],other_four_original_computation_blocks_unchanged=True,status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY",source_index=Q["source_index"],native=Q["native"],original65=Q["build"],actual_local65_report=report_row,complete_current_image_startup_stack=startup_row,source_summary=source_summary,expected_source_counts=EXPECTED_COUNTS,whole_machine_counts=whole_counts,imported_call_occurrences=imported_calls,stack=stack,original_limits=M.LIMITS,complete_machine_proof=proof_pin,all110_files_fully_read=True,all113_package_versions_rechecked=True,all65_products_fully_read=True,all64_call_matrices_recomputed=True,all64_machine_frames_decoded=True,whole_stack_longest_path_recomputed=True,complete_actual_header_HIA_model_replayed=True,image_headroom_bytes=M.LIMITS["image_bytes"]-len(image),all14_limits_unchanged=True,original65_process_records_fully_verified=True,original65_child_argv_cwd_env_basis="pinned unchanged original builder plus actual complete local65 records",original65_child_argv_cwd_env_runtime_observed=False,all_new_metadata_versions_unchanged=True,observed_nice=os.getpriority(os.PRIO_PROCESS,0),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
except BaseException as error:
 R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK",error={"type":type(error).__name__,"text":str(error)},traceback=traceback.format_exc())
try:
 for row in list(WATCH.values()):read(row)
 if context is not None:E.recheck(context)
 need(time.monotonic()<=deadline,"original600-second final whole-input readback deadline")
 R["all_inputs_unchanged"]=True
except BaseException as error:
 R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK",error={"type":type(error).__name__,"text":str(error)},traceback=traceback.format_exc(),all_inputs_unchanged=False)
finally:signal.alarm(0)
R.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,watched_inputs=WATCH,proc_cgroup=Path("/proc/self/cgroup").read_text(),cgroup_directory_present=Path("/sys/fs/cgroup").exists(),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)))
rp=put("REPORT.json",encode(R));handoff=put("HANDOFF.json",encode({"status":R["status"],"report":rp,"native":Q.get("native"),"source_index":Q.get("source_index"),"complete_machine_proof":R.get("complete_machine_proof"),"hard_resource_qualification":False,"full_SOURCE_admission":None,"numerical_qualification":None}))
print(json.dumps({"status":R["status"],"report":rp,"handoff":handoff,"units_decoded":R["units_decoded"],"stack":R.get("stack"),"error":R.get("error"),"elapsed_seconds":R["elapsed_seconds"]},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"else 1)
