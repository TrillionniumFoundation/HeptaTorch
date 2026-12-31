"""One controlled query-model child within the original total SOURCE cgroup."""
import hashlib,json,os,resource,signal,sys,time
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
MATCHING_SOURCE_LINEAGE=json.loads('{"all110_current_original_bytes_reread":true,"all18_current_physical_changes_and4452_unchanged_checked":true,"all28_clients_unchanged_scope":"current_target_only_model_inverse","all395_names_ABI_retained":true,"all_original_model_populations_retained":true,"canonical_profile":{"bytes":21724,"path":"/heptatorch/current110-source147-inputs-v1/PROFILE.json","sha256":"f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431"},"changed_current_query_closure_names":["owned_rankn_adam_geometry","r45_leaf_view_route","rankn_views_geometry_valid","ranknf64suffix_geometry","retainedlayout_leaf_valid","scanad3845_basic","tb220_grad_layout","tosgd_momentum_layout","typed_autograd217_gradient_structure"],"complete_call_additions":{"retainedlayout_leaf_valid":["strided60015_binding_valid"],"scanad3845_basic":["so_slot_lookup","so_storage_live"]},"complete_physical_source_relation":{"bytes":5854320,"path":"/heptatorch/current110-source147-inputs-v1/COMPLETE_SOURCE_RELATION.json","sha256":"9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"},"current_endpoint":{"member_path_map":{"bytes":90851,"path":"/heptatorch/current110-source147-inputs-v1/MEMBER_PATH_MAP.json","sha256":"8f3892961edd158a090fa4d099afca30c4b142c990148cf3a65e28f89f4cb812"},"original_index":{"bytes":42712,"path":"/heptatorch/current110-source147-inputs-v1/ORIGIN_SOURCE_INDEX.json","sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"},"source_index":{"bytes":42712,"path":"/heptatorch/current110-source147-inputs-v1/SOURCE_INDEX.json","sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}},"current_physical_gate":{"bytes":169874,"path":"/heptatorch/current110-source147-inputs-v1/CURRENT110_PHYSICAL_GATE.py","sha256":"e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a"},"current_physical_runtime":{"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"},"current_query_closure":395,"full_SOURCE_admission":null,"previous_unified_endpoint_all_original_predicates_reexecuted":true,"previous_unified_integration":{"bytes":173970,"sha256":"661fddda2e3c6781e9f216666a807fe5098dea8959b0ecc60c563ed9c5c0ae9e"},"previous_unified_lineage":{"all115_original_producer_inputs_rederived":true,"all120_actual_payloads_reread":true,"all28_clients_unchanged_scope":"current_target_only_model_inverse","all345_actual_materialization_reads_checked":true,"all_original_model_populations_retained":true,"complete_client_inverse":{"bytes":418734,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/CLIENT_PATCH_WHOLE_INVERSE.json","sha256":"b04d45b299cec16f1ab25856403308d07cf3cd19c8daeacf36caa17c86a849d3"},"complete_client_manifest":{"bytes":6030,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/MATCHING_CLIENT_CANDIDATE.json","sha256":"aed504360d70124854c0017a3fe00211a4ee90d6691584dde815b58c88e7917b"},"current_complete_derivation":{"bytes":92982,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/COMPLETE110_DERIVATION.json","sha256":"0a1c2bdf3d62ab1346113d94472cddde2a15e26bda9a9ad5ad523e921fe32617"},"current_endpoint":{"member_path_map":{"bytes":91835,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/MEMBER_PATH_MAP.prepared.json","sha256":"c8de6abbb68cded277e9526ac3892ccdb3aa1c29dea83d7c2800b2ec113a3a85"},"original_index":{"bytes":43257,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"32a26a8d0dc993dc3d795349daaf4dd5cfe1c4cdefb0c212cbb388d37ceacd0f"},"source_index":{"bytes":43277,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/SOURCE_INDEX.prepared.json","sha256":"378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761"}},"current_physical_runtime":{"bytes":15711275,"sha256":"1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"},"current_source_handoff":{"bytes":1118,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/HANDOFF.json","sha256":"787dcb2d4d1828e5ba14bd135a88b2e5131ba479add7014fbba8ce292059d457"},"current_source_materialization":{"bytes":447994,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/REPORT.json","sha256":"33aeeea3ac03857b66c253c7552cf0115148ec160fb11efc9970dc48d263db17"},"numeric_parent_endpoint":{"member_map":{"bytes":90104,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/MEMBER_PATH_MAP.json","sha256":"ccefe1e528999b886d77512c363c3794b9c27d57ff11ab3fed40b4d2248ab5a0"},"origin_index":{"bytes":42011,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/ORIGIN_SOURCE_INDEX.json","sha256":"d0250c4c5a875dfb2d1a589fa8fac6127f8e8448d1cc64a30f3397cca20b23de"},"source_index":{"bytes":42021,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json","sha256":"7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"}},"numeric_to_unified_changed_members":["client14/heptatorch/_tensor.py"],"numeric_to_unified_unchanged_members":109,"original395_whole_body_graph_unchanged":true,"previous_matching_endpoint":{"member_path_map":{"bytes":90130,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MEMBER_PATH_MAP.prepared.json","sha256":"26361323c57c4b6111d17174ddae686e19b542d5e9f0a034436e72faa9ab8e4d"},"original_index":{"bytes":42147,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"source_index":{"bytes":42152,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/SOURCE_INDEX.prepared.json","sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"}},"previous_matching_endpoint_all_original_predicates_reexecuted":true,"qualification_transferred":false,"schema":"r54.unified-matching-copy-phase64.query-complete110-lineage.v1"},"qualification_transferred":false,"removed_calls":[],"schema":"heptatorch.current110.current147-query-complete-endpoint-lineage.v1","unchanged_current_query_closure_rows":386}')
QUERY_FUNCTION={"bytes":3935,"sha256":"766531c0e87582fc74ce6567681050365891b5cf544f83a86c7615820e3252f8"}
QUERY_INTEGRATION={"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"}
QUERY_CONTROL={"bytes":19195,"sha256":"96bfa428b4183e7f721eb8115dfe1b3aafbf543c2a01ccd62c32ab2853d0ecad"}
QUERY_RESULT_KEYS=["schema","status","physical_runtime","physical_owner","reference_runtime","all_actual_model_bodies_and_ABI_exact","reference_all110_equal_independent_corner","seven_controls","seven_mutations","unroll_controls","unroll_mutations","loop_concrete_controls","loop_mutations","directory_controls","directory_successful","directory_trapping","directory_mutations","original_complete_callables_and_VM_unchanged","whole_proofs_equal_original","all163_inputs_unchanged","outputs","outer_SOURCE_budget","physical_source_not_projected","qualification_transferred","native_qualification"]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def source_cgroup():
 text=Path("/proc/self/cgroup").read_text();paths=[r[3:]for r in text.splitlines()if r.startswith("0::")]
 need(len(paths)==1,"one original unified SOURCE cgroup");cg=Path("/sys/fs/cgroup")/paths[0].lstrip("/")
 return dict(text=text,path=paths[0],memory_max=(cg/"memory.max").read_text(),cpu_max=(cg/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
def source_memory(cg):
 p=Path("/sys/fs/cgroup")/cg["path"].lstrip("/")
 values={n:(p/n).read_text()for n in("memory.current","memory.peak","memory.events")}
 current=int(values["memory.current"].strip());peak=int(values["memory.peak"].strip());events={}
 for line in values["memory.events"].splitlines():
  name,value=line.split();need(name not in events and value.isdecimal(),"actual unique memory event");events[name]=int(value)
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"same original2GiB actual cgroup peak and no OOM kill")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=values)
def checked_page_cursor_layers(value,current_runtime,page,expected_pid,expected_cgroup):
 need(type(value)is dict and set(value)=={"schema","status","original_query","current_page_cursor"},"complete two-layer query result")
 need(value["schema"]=="r54.c8fd.complete-query-layers.v1"and value["status"]=="PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA","actual two-layer query terminal")
 original,current=value["original_query"],value["current_page_cursor"]
 need(current["source_lineage"]==MATCHING_SOURCE_LINEAGE,"complete matching current110 lineage and scope")
 need(type(original)is dict and set(original)==set(QUERY_RESULT_KEYS),"complete original four-group result fields retained")
 need(current["schema"]=="r54.c8fd.current-query-whole-ssa-binding.v1"and current["status"]=="PASS_CURRENT_QUERY_BINDING_AND_WHOLE_SSA","complete actual current layer")
 need(current["current_endpoint"]==page["current_endpoint"]and current["page_inputs"]==page["page_inputs"]
  and current["actual_physical_runtime"]==current_runtime,"new source/index/control fully bound")
 need(current["all110_current_files_bound"]is True and current["full12_function_inverse"]is True
  and current["full3_member_and107_unchanged_inverse"]is True and current["all28_clients_unchanged"]is True,
  "complete exact current source inverse")
 need(current["all_original_model_dependencies_bound"]is True and current["other_model_bodies_and_ABI_byte_identical"]is True
  and current["query_full_current_body_modeled"]is True and current["full_original_four_groups_reexecuted"]is True,
  "both complete original and current model scopes bound")
 need(current["other_model_bodies_scope"]=="thirteen_original_closed_reader_functions"
  and current["original13_reader_namespace_closed"]is True
  and current["complete_current_target_closure_count"]==395 and current["current_full_namespace_count"]==4470
  and current["current_target_only_model_baseline"]is True and current["historical2a_reference_not_model_baseline"]is True,
  "exact original13/current395 model scope")
 factory_controls=current["factory_binding_negative_controls"]
 need([r["name"]for r in factory_controls]==["changed_original_model","changed_current_full_runtime",
  "changed_complete_before","changed_complete_after","changed_complete_derivation","missing_current_closure_member",
  "changed_current_closure_body","changed_current_closure_ABI","wrong_current_full_shape","wrong_actual_current_target",
  "changed_complete_call_graph","extra_current_closure_member"]and all(r["rejected"]is True for r in factory_controls),
  "all12 complete current factory binding negatives")
 need(current["full_function_cases"]==67 and current["all_descriptors"]==65535 and current["page_tails"]==256
  and current["semantic_negative_controls"]==6 and len(current["current_binding_negative_controls"])==6
  and all(r["rejected"]for r in current["current_binding_negative_controls"]),"all current full-model and binding controls")
 model=current["model"]
 need(model["schema"]=="r54.c8fd.whole-ssa-same-source-execution.v1"
  and model["status"]=="PASS_CURRENT_WHOLE_SSA_IN_SAME_SOURCE_PROCESS"and model["actual_exit_code"]==0
  and model["controller"]==page["page_inputs"]["model_controller"]
  and model["original_model_controller"]==page["page_inputs"]["original_model"],
  "actual complete current SSA model and original controller bound")
 need(model["original_51758_byte_model_and_every_case_unchanged"]is False
  and model["all_verifier_callables_original"]is False and current["all_verifier_callables_original"]is False
  and model["original_model_identity_edits"]==current["original_model_identity_edits"]==3
  and model["original_38652_byte_VM_case_frontier_mutant_prefix_unchanged"]is True
  and model["only_three_source_identity_assertions_changed"]is True
  and model["original_callable_prefix"]==dict(bytes=38652,sha256="f496be158c18d81a2a1260c31d2746f4988153828f4c601b082d651c98e2ef60"),
  "all original model callables and explicit three main identity substitutions")
 need(model["complete_controller_derivation"]==current["current_controller_derivation"]
  and current["current_controller_derivation"]["decoded"]==dict(bytes=485254,sha256="93b17a66185c6f043cca20a9af9005879026bd3886d86dae7f05ec6f80ced447"),
  "whole newly recomputed complete current controller/static relation")
 need(model["full_function_cases"]==67 and model["all_descriptors"]==65535 and model["page_tails"]==256
  and model["semantic_negative_controls"]==6 and model["byte_reader_comparisons"]==822 and model["inline_dptr_comparisons"]==117,
  "complete SSA population and helper controls")
 need(model["before_profile"]==model["after_profile"]==current["initial_profile"]==current["final_profile"]
  and model["before_profile"]["pid"]==expected_pid,"both layers execute in this actual Query process")
 for name in("path","memory_max","cpu_max","cpu_limits","address_space_limits"):
  need(model["before_profile"][name]==expected_cgroup[name],"actual whole-model cgroup/profile equals original Query parent")
 need(model["before_profile"]["raw"]==expected_cgroup["text"],"entire actual unified cgroup record")
 need(model["outer_source_budget"]==current["outer_source_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
  and current["new_resource_allowance"]is False and model["new_resource_allowance"]is False
  and model["own_subprocess_started"]is False,"original total SOURCE resource envelope only")
 need(current["external_result_reused"]is False and current["legacy_cut_or_component_scope_promoted"]is False
  and model["external_model_result_reused"]is False and current["full_SOURCE_admission"]is None
  and current["native_qualification"]is None and current["full3043_qualification"]is None,"exact two-layer scope without inherited qualification")
 return original,current
class QueryGroupTask:
 def __init__(self,work,context,semantic,after_rows,fixed,root,out,read,put,mark,page_cursor):
  self.root=Path(out)/"query-group-child";self.root.mkdir(parents=True,exist_ok=False);self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.collected=False;self.receipt=None
  self.controller_path=Path(__file__);self.controller_raw=read(self.controller_path);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and "heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service"in self.cg["path"],"original total180s/2GiB source unit")
  self.memory_at_launch=source_memory(self.cg);self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.q=dict(schema="r47.getw32-fp8.query-original-groups-fork-inputs.v1",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),callable=dict(name="replay_query_groups",source=QUERY_FUNCTION,integration=QUERY_INTEGRATION,original_query_control=QUERY_CONTROL),execution="fork_frozen_complete_callable",current_physical_runtime=pin(semantic),parent_runtime=pin(context["parent"]["source82"][RP]),physical_all110=after_rows,counts=context["counts"],all163_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_argv=self.original_argv,env=self.environment,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),populations=dict(seven_controls=1302,seven_mutations=8,unroll_controls=202,unroll_mutations=5,loop_concrete_controls=2304,loop_mutations=6,directory_controls=338,directory_successful=192,directory_trapping=146,directory_mutations=6),original_callables_and_all_predicates_unchanged=True,no_model_result_reused=True)
  self.q["page_cursor"]=page_cursor
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.getw32-fp8.query-original-groups-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,stdin="inherited_original_source_stdin",stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),controller=self.q["controller"],callable=self.q["callable"],input=self.input_pin,same_parent_cgroup=self.cg,outer_resource=self.q["outer_resource"],no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns();self.parent_pid=os.getpid()
  try:self.pid=os.fork()
  except BaseException:self.so.close();self.se.close();raise
  if self.pid==0:
   os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
   started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;R=dict(schema="r47.getw32-fp8.query-original-groups-child.v1",status="FAIL_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",started_ns=started,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),input=self.input_pin,launch=self.launch_pin,controller=self.q["controller"],callable=self.q["callable"],original_callables_and_all_predicates_unchanged=True,outer_resource=self.q["outer_resource"],compiler_executed=False,native_executed=False)
   def child_mark(name):
    row=dict(name=name,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(query_group_phase=row),sort_keys=True),flush=True)
   try:
    R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(R["initial_cgroup"])
    need(os.getppid()==self.parent_pid and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"fork child unchanged parent identity and resource envelope")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"complete frozen child controller and invocation")
    result=work(child_mark)
    checked_page_cursor_layers(result,self.q["current_physical_runtime"],self.q["page_cursor"],os.getpid(),self.cg)
    result_pin=put(self.root/"RESULT.json",result)
    for n,b in fixed.items():need(read(self.fixed_root/n,pin(b))==b,"all163 original query inputs unchanged in child")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"final unchanged complete child control")
    R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(R["final_cgroup"])
    need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original cgroup and environment throughout")
    R.update(status="PASS_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",result=result_pin,all_original_populations_retained=True,full_original_results_written=True,current_page_cursor_layer_executed=True);exit_code=0
   except BaseException as e:
    import traceback
    R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code,phases=phases)
   try:
    actual_pin=put(self.root/"ACTUAL.json",R);print(json.dumps(dict(status=R["status"],actual=actual_pin),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
   except BaseException:
    import traceback
    traceback.print_exc();sys.stderr.flush();exit_code=1
   os._exit(exit_code)
  need(self.pid>0,"one real fork child")
  mark("query_original_groups_child_started_same180s2GiB_cgroup")
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.pid,os.WNOHANG)
   if pid==0:os.kill(self.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.pid,0)
  need(pid==self.pid,"exact three-group child wait4")
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status),elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"stdout.log"),**pin(self.read(self.root/"stdout.log"))),stderr=dict(path=str(self.root/"stderr.log"),**pin(self.read(self.root/"stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg,memory_at_launch=self.memory_at_launch,memory_at_collection=source_memory(self.cg))
  self.wait_pin=self.put(self.root/"WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self):
  waited=self.wait();need(waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"original three-group child complete exit0")
  actual_raw=self.read(self.root/"ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==self.pid and actual["ppid"]==self.parent_pid and actual["current_page_cursor_layer_executed"]is True,"exact original child terminal identity")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==self.q["outer_resource"]and actual["input"]==self.input_pin and actual["launch"]==self.launch_pin,"complete original same-cgroup invocation")
  need(actual["controller"]==self.q["controller"]and actual["callable"]==self.q["callable"]and actual["all_original_populations_retained"]is True and actual["full_original_results_written"]is True,"complete original three-group execution")
  names=[r["name"]for r in actual["phases"]]
  need(names==["query_child_original1302_and8_passed","query_child_original202_and5_passed","query_child_original2304_and6_passed","query_child_original338_and6_passed","query_child_current_page_cursor_full67_and6_passed"],"all four original groups and current whole SSA phase markers")
  stdout=self.read(self.root/"stdout.log");printed=[json.loads(line)for line in stdout.splitlines()]
  need(len(printed)==6 and [r["query_group_phase"]for r in printed[:-1]]==actual["phases"],"complete child phase stream")
  last=printed[-1];need(last["status"]==actual["status"]and self.read(last["actual"]["path"],last["actual"])==actual_raw,"complete child terminal stdout")
  need(self.read(self.root/"stderr.log")==b"","complete original successful three-group stderr")
  result_raw=self.read(actual["result"]["path"],actual["result"]);result=json.loads(result_raw)
  original,current=checked_page_cursor_layers(result,self.q["current_physical_runtime"],self.q["page_cursor"],self.pid,self.cg)
  artifacts=[]
  endpoint=self.q["page_cursor"]["current_endpoint"]
  map_pin=endpoint["member_path_map"];path_map=json.loads(self.read(map_pin["path"],map_pin))
  need(endpoint==MATCHING_SOURCE_LINEAGE["current_endpoint"]
   and set(path_map)=={"schema","original_source_index","canonical_profile","members","full_SOURCE_admission"}
   and path_map["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1"
   and path_map["original_source_index"]=={k:endpoint["original_index"][k]for k in("bytes","sha256")}
   and path_map["canonical_profile"]=={k:MATCHING_SOURCE_LINEAGE["canonical_profile"][k]for k in("bytes","sha256")}
   and len(path_map["members"])==110 and path_map["full_SOURCE_admission"]is None,
   "all exact current canonical endpoint references")
  aliases={endpoint[name]["path"]:(endpoint[name],endpoint[name])for name in("source_index","original_index")}
  def check(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     row=v
     if v["path"]in aliases:
      original_reference,row=aliases[v["path"]]
      need(v==original_reference and {k:v[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"only exact canonical index copies may resolve locally")
     b=self.read(row["path"],row);artifacts.append(dict(path=row["path"],**pin(b)))
    for x in v.values():check(x)
   elif type(v)is list:
    for x in v:check(x)
  check(result)
  need(original["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS"and all(original[k]==v for k,v in self.q["populations"].items())and original["original_complete_callables_and_VM_unchanged"]is True and original["whole_proofs_equal_original"]is True and original["all163_inputs_unchanged"]is True,"complete original query populations and predicates")
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all163 original query input bytes unchanged after child")
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire child controller and input unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=actual["result"],wait4=self.wait_pin,launch=self.launch_pin,input=self.input_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,memory_peak_within_original_limit=True)
  return result
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)
