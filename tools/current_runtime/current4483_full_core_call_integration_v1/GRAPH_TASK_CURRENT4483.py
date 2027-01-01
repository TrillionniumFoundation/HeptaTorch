class GraphTaskCurrent4483:
 def __init__(self,context,after_rows,fixed,root,out,read,put,packed,mark):
  self.read=read;self.put=put;self.packed=packed;self.root=Path(out)/"graph-model";self.after_rows=after_rows;self.collected=False;self.launch_clock=None;self.receipt=None
  self.child_source_path=Path(root).parent/"GRAPH_GROUP_CHILD.py";self.child_original_raw=read(self.child_source_path,GRAPH_CHILD)
  prior_unit=b"heptatorch-r47-c188-complex-real-export-copy-format-source-precision-v5a-followupv2.service"
  need(self.child_original_raw.count(prior_unit)==1,"one original graph child service binding")
  self.child_raw=self.child_original_raw.replace(prior_unit,CURRENT4483_UNIT.encode(),1)
  need(self.child_raw.count(CURRENT4483_UNIT.encode())==1 and self.child_raw.replace(CURRENT4483_UNIT.encode(),prior_unit,1)==self.child_original_raw,"entire graph child service-only inverse")
  self.child_identity=pin(self.child_raw)
  self.child_service_relation=dict(original=dict(GRAPH_CHILD,whole_utf8=self.child_original_raw.decode()),current=dict(self.child_identity,whole_utf8=self.child_raw.decode()),exact_before=prior_unit.decode(),exact_after=CURRENT4483_UNIT,whole_forward_inverse=True,original_model_and_all40and4_predicates_unchanged=True)
  self.observation_path=Path(root).parent/"GRAPH_ISOLATED_ORIGINAL_PROOF.json";self.observation_raw=read(self.observation_path,GRAPH_OBSERVATION_PROOF)
  M=context["M"];GS=json.loads(fixed["GRAPH_SPEC.json"]);ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
  need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
  self.baseline_rows={g:{}for g,_,_ in GROUPS};self.baseline_rows["source82"]=copy.deepcopy(after_rows["source82"]);jobs=[];self.graph_relations=[]
  for g,directory,_ in GROUPS:
   if g=="source82":continue
   for n,b in context["after"][g].items():
    a,relation=graph_current_request_baseline(g,b,GS)if n=="heptatorch/_tensor.py"else(b,None)
    if n=="heptatorch/_tensor.py":
     need(relation["before"]["whole_utf8"].encode()==a and relation["after"]["whole_utf8"].encode()==b,"whole exact current graph request relation")
     self.graph_relations.append(relation)
    jobs.append((g,n,self.root/"baseline"/directory/n,a))
  import concurrent.futures
  def graph_write(job):
   g,n,p,b=job;return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   for g,n,row in pool.map(graph_write,jobs):self.baseline_rows[g][n]=row
  need(len(jobs)==28 and all(len(self.baseline_rows[g])==c for g,_,c in GROUPS),"all graph support110 identities")
  graph_index=dict(schema="r47.getw32-fp8.graph-lifecycle-baseline-support.v1",**self.baseline_rows,**context["counts"],limits=dict(M.LIMITS),actual_source=None,actual_model=None,actual_native=None)
  graph_index_entry=put(self.root/"BASELINE_CURRENT_SUPPORT_INDEX.json",graph_index)
  support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
  self.support_raw=enc(support);self.support_entry=put(self.root/"CURRENT_PHYSICAL_SUPPORT_INDEX.json",self.support_raw)
  graph_input=dict(schema="r47.getw32-fp8.current-graph-model-input.v1",source_parent_index=graph_index_entry,client_files={g:after_rows[g]for g in("client14","canonical_client14")},current_physical_support=self.support_entry,original_graph_spec=pin(fixed["GRAPH_SPEC.json"]),input_binding_only=True,native_executed=False)
  graph_input_entry=put(self.root/"client-proposal-v1/REPORT.json",graph_input);put(self.root/"client-proposal-v1/HANDOFF.json",dict(report=graph_input_entry,input_binding_only=True))
  self.graph_program=put(self.root/"model-controls-v1/MODEL.py",fixed["GRAPH_MODEL.original.py"]);self.original_model=fixed["GRAPH_MODEL.original.py"];self.graph_spec=fixed["GRAPH_SPEC.json"]
  child_program=put(self.root/"GRAPH_GROUP_CHILD.py",self.child_raw);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT4483_UNIT),"actual current total180s/2GiB stage context")
  q=dict(schema="r47.getw32-fp8.graph-same-source-cgroup-inputs.v1",output=str(self.root/"child-actual"),controller=self.child_identity,model=self.graph_program,model_output=str(self.root/"result"),model_argv=[self.graph_program["path"],"--output",str(self.root/"result")],parent_cgroup=self.cg,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),expected_proof=GRAPH_OBSERVATION_PROOF)
  self.qraw=enc(q);put(self.root/"CHILD_INPUTS.json",self.qraw)
  command=[sys.executable,"-I","-S","-B",child_program["path"],self.qraw.decode()];environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
  self.launch=dict(command=command,cwd=str(self.root),env=environment,stdin=None,stdout=str(self.root/"child.stdout.log"),stderr=str(self.root/"child.stderr.log"),same_parent_cgroup=self.cg,outer_resource=q["outer_resource"],original_model=self.graph_program,child_controller=child_program,original_model_argv=q["model_argv"],original_program_and_population_unmodified=True)
  put(self.root/"CHILD_LAUNCH.json",enc(self.launch));self.so=(self.root/"child.stdout.log").open("xb");self.se=(self.root/"child.stderr.log").open("xb");self.launch_clock=time.monotonic_ns()
  try:self.process=subprocess.Popen(command,cwd=self.root,env=environment,stdin=subprocess.DEVNULL,stdout=self.so,stderr=self.se)
  except BaseException:
   self.so.close();self.se.close();raise
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.process.pid,os.WNOHANG)
   if pid==0:os.kill(self.process.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.process.pid,0)
  need(pid==self.process.pid,"exact original group child wait4");self.process.returncode=os.waitstatus_to_exitcode(status)
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=self.process.returncode,elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"child.stdout.log"),**pin(self.read(self.root/"child.stdout.log"))),stderr=dict(path=str(self.root/"child.stderr.log"),**pin(self.read(self.root/"child.stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg)
  self.wait_pin=self.put(self.root/"CHILD_WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self,support_entry):
  wait=self.wait();need(wait["exit_code"]==0 and not wait["cancelled_due_to_parent_failure"],"complete original graph child exit0")
  actual_raw=self.read(self.root/"child-actual/ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_ORIGINAL_GRAPH40_AND4_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==wait["pid"]and actual["ppid"]==os.getpid(),"complete original child actual")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"one unchanged original total resource envelope")
  need(actual["original_model"]==self.graph_program and actual["original_argv"]==self.launch["original_model_argv"],"complete original model and CLI")
  need(self.read(support_entry["path"],support_entry)==self.support_raw,"graph and diagnostic complete physical support identical")
  rr=self.read(self.root/"result/REPORT.json");r=json.loads(rr)
  need(r["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and r["comparison_count"]==40 and len(r["negative_controls"])==4,"all original40 lifecycle comparisons and four actual mutants")
  for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(r[k]is True,"complete original graph predicate "+k)
  gp=r["proof"];proof=self.read(Path(gp["path"]),gp);need(pin(proof)==GRAPH_OBSERVATION_PROOF and proof==self.observation_raw,"complete current original result equals fixed same-input observation")
  stdout=self.read(self.root/"child.stdout.log");printed=json.loads(stdout);hraw=self.read(printed["handoff"]["path"],printed["handoff"]);h=json.loads(hraw)
  need(printed["status"]==r["status"]and self.read(h["report"]["path"],h["report"])==rr,"whole original stdout/handoff/report")
  self.put(self.root/"OUTPUT.txt",stdout)
  need(self.read(self.child_source_path,GRAPH_CHILD)==self.child_original_raw and self.read(self.observation_path,GRAPH_OBSERVATION_PROOF)==self.observation_raw and self.read(self.graph_program["path"],self.graph_program)==self.original_model,"all original executable/proof inputs unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"child-actual/ACTUAL.json"),**pin(actual_raw)),wait4=self.wait_pin,launch=dict(path=str(self.root/"CHILD_LAUNCH.json"),**pin(enc(self.launch))),same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648)
  relation=self.packed(self.root.parent/"GRAPH_COMPLETE_SOURCE_RELATION.json.zlib",dict(original_model=pin(self.original_model),original_graph_spec=pin(self.graph_spec),graph_child_service_only_whole_inverse=self.child_service_relation,all28_baseline_support=self.baseline_rows,current_physical_support=self.after_rows,whole_two_method_inverses=self.graph_relations,original40_and4_executed=True,same_cgroup_child=self.receipt,complete_original_result_equal_fixed_observation=GRAPH_OBSERVATION_PROOF))
  return rr,r,gp,relation
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)
