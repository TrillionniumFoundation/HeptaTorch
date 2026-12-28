"""Execute the five unchanged original semantic populations against the complete38 functional image and current45 clients.
The exact seven equivalent HIA transformations are separately bound to the physical45 image.
The original196 actual gate is separately bound and is never rerun or added to this SOURCE budget.
"""
import ast,base64,contextlib,copy,hashlib,io,json,os,re,resource,signal,subprocess,sys,time,types,zlib
from pathlib import Path
TARGET="gradient_get_public"
RELEASE="ua2019_tensor_row_release"
PRIVATE_RELEASE="unifiedhalf2876_previous_tensor_row_release"
LOCAL_GETW="r43_local_getw_scan3920v1_04"
RP="tools/current_runtime/source/runtime.hepta"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
THREE_ORIGINAL_SPAN={"bytes":11526,"sha256":"17133b15192cd2730c8bd58b518e1bf6f14c0f05818df513ae64e2a5367a3664"}
THREE_FUNCTION={"bytes":12391,"sha256":"5168eb49113b63f5708567dddeb1301711e72b4ec699016fef9ae1d320b9ae3b"}
THREE_RESULT_KEYS=["adjoint_spec_entry","adjoint_relation","adjoint_result","extraction","getter_result","client_result","client_relation","client_spec_entry","client_counts","support_entry"]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(b,a,z):
 need(b.count(a)==1,"one complete source preimage")
 q=b.replace(a,z,1);need(q.count(z)==1 and q.replace(z,a,1)==b,"one complete source inverse");return q
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def unpack(raw,compressed,decoded):
 need(raw.endswith(b"\n")and b"\n"not in raw[:-1]and b"\r"not in raw,"complete canonical base64")
 packed=base64.b64decode(raw[:-1],validate=True)
 if compressed is not None:need(pin(packed)==ident(compressed),"whole compressed input")
 z=zlib.decompressobj();data=z.decompress(packed,decoded["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(data)==ident(decoded),"whole bounded decoded input");return data
def inverse_functions(body,spec,remove_helpers=False):
 base=body
 for row in spec["functions"].values():base=once(base,row["after"]["text"].encode(),row["before"]["text"].encode())
 order=[]
 if remove_helpers:
  order=sorted(spec["new_helpers"],key=lambda n:body.index(spec["new_helpers"][n]["text"].encode()))
  for n in order:
   raw=spec["new_helpers"][n]["text"].encode();need(base.count(raw)==1,"one whole helper removal");base=base.replace(raw,b"",1)
 replay=base
 for row in spec["functions"].values():replay=once(replay,row["before"]["text"].encode(),row["after"]["text"].encode())
 for n in order:replay+=spec["new_helpers"][n]["text"].encode()
 need(replay==body,"complete source inverse and reconstruction")
 return base
def apply_dictionary(base,spec):
 value=dict(base)
 for n,row in spec["functions"].items():
  a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(value[n]==a and pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"all whole function endpoints")
  q=a
  for e in row["exact_edits"]:q=once(q,e["before"].encode(),e["after"].encode())
  need(q==b,"all exact function edits")
  for e in reversed(row["exact_edits"]):q=once(q,e["after"].encode(),e["before"].encode())
  need(q==a,"all exact function inverses");value[n]=b
 for n,row in spec.get("new_helpers",{}).items():
  b=row["text"].encode();need(n not in value and pin(b)==ident(row),"complete fresh helper");value[n]=b
 return value

GRAPH_CHILD={"bytes":4711,"sha256":"6d14a97df3fc76190c3a67bd51b2af980b9a4108580bcb77e2f0ce0bd81e0309"}
GRAPH_OBSERVATION_PROOF={"bytes":98445,"sha256":"5de1b6926cbc7edef769839d35127d812c0b3c9db60969dd05fddda5cbe96be0"}
def source_cgroup():
 text=Path("/proc/self/cgroup").read_text();paths=[r[3:]for r in text.splitlines()if r.startswith("0::")]
 need(len(paths)==1,"one original unified SOURCE cgroup");cg=Path("/sys/fs/cgroup")/paths[0].lstrip("/")
 return dict(text=text,path=paths[0],memory_max=(cg/"memory.max").read_text(),cpu_max=(cg/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
class GraphTask:
 def __init__(self,context,after_rows,fixed,root,out,read,put,packed,mark):
  self.read=read;self.put=put;self.packed=packed;self.root=Path(out)/"graph-model";self.after_rows=after_rows;self.collected=False;self.launch_clock=None;self.receipt=None
  self.child_source_path=Path(root).parent/"GRAPH_GROUP_CHILD.py";self.child_raw=read(self.child_source_path,GRAPH_CHILD)
  self.observation_path=Path(root).parent/"GRAPH_ISOLATED_ORIGINAL_PROOF.json";self.observation_raw=read(self.observation_path,GRAPH_OBSERVATION_PROOF)
  M=context["M"];GS=json.loads(fixed["GRAPH_SPEC.json"]);ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
  need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
  self.baseline_rows={g:{}for g,_,_ in GROUPS};self.baseline_rows["source82"]=copy.deepcopy(after_rows["source82"]);jobs=[];self.graph_relations=[]
  for g,directory,_ in GROUPS:
   if g=="source82":continue
   for n,b in context["after"][g].items():
    a=once(b,ga,gb)if n=="heptatorch/_tensor.py"else b
    if n=="heptatorch/_tensor.py":
     need(once(a,gb,ga)==b,"complete graph method only inverse")
     self.graph_relations.append(dict(role=g,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),only_graph_request_243_to638_changed=True,all_current_FP8_and_diagnostic_methods_retained=True))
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
  need(self.cg["memory_max"].strip()=="2147483648"and "heptatorch-r47-c188-highcomplex196-owner45-source-v2-followupv2.service"in self.cg["path"],"actual original180s/2GiB stage context")
  q=dict(schema="r47.getw32-fp8.graph-same-source-cgroup-inputs.v1",output=str(self.root/"child-actual"),controller=GRAPH_CHILD,model=self.graph_program,model_output=str(self.root/"result"),model_argv=[self.graph_program["path"],"--output",str(self.root/"result")],parent_cgroup=self.cg,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),expected_proof=GRAPH_OBSERVATION_PROOF)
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
  need(self.read(self.child_source_path,GRAPH_CHILD)==self.child_raw and self.read(self.observation_path,GRAPH_OBSERVATION_PROOF)==self.observation_raw and self.read(self.graph_program["path"],self.graph_program)==self.original_model,"all original executable/proof inputs unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"child-actual/ACTUAL.json"),**pin(actual_raw)),wait4=self.wait_pin,launch=dict(path=str(self.root/"CHILD_LAUNCH.json"),**pin(enc(self.launch))),same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648)
  relation=self.packed(self.root.parent/"GRAPH_COMPLETE_SOURCE_RELATION.json.zlib",dict(original_model=pin(self.original_model),original_graph_spec=pin(self.graph_spec),all28_baseline_support=self.baseline_rows,current_physical_support=self.after_rows,whole_two_method_inverses=self.graph_relations,original40_and4_executed=True,same_cgroup_child=self.receipt,complete_original_result_equal_fixed_observation=GRAPH_OBSERVATION_PROOF))
  return rr,r,gp,relation
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)

def source_memory(cg):
 p=Path("/sys/fs/cgroup")/cg["path"].lstrip("/")
 values={n:(p/n).read_text()for n in("memory.current","memory.peak","memory.events")}
 current=int(values["memory.current"].strip());peak=int(values["memory.peak"].strip());events={}
 for line in values["memory.events"].splitlines():
  name,value=line.split();need(name not in events and value.isdecimal(),"actual unique memory event");events[name]=int(value)
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"same original2GiB actual cgroup peak and no OOM kill")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=values)

class ThreeGroupTask:
 def __init__(self,work,context,semantic,after_rows,fixed,root,out,read,put,mark):
  self.root=Path(out)/"three-group-child";self.root.mkdir(parents=True,exist_ok=False);self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.collected=False;self.receipt=None
  self.controller_path=Path(__file__);self.controller_raw=read(self.controller_path);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and "heptatorch-r47-c188-highcomplex196-owner45-source-v2-followupv2.service"in self.cg["path"],"original total180s/2GiB source unit")
  self.memory_at_launch=source_memory(self.cg);self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.q=dict(schema="r47.getw32-fp8.three-original-groups-fork-inputs.v1",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),callable=dict(name="three_original_groups",source=THREE_FUNCTION,historical_donor_span=THREE_ORIGINAL_SPAN),execution="fork_frozen_complete_callable",current_semantic_runtime=pin(semantic),parent_runtime=pin(context["parent"]["source82"][RP]),physical_all110=after_rows,counts=context["counts"],all35_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_argv=self.original_argv,env=self.environment,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),populations=dict(adjoint_controls=1115,legacy_traces=745,getter_states=4640,getter_mutations=3,client_cases_each=160,client_backward_each=480,client_all_original_negatives=True),original_callables_and_all_predicates_unchanged=True,no_model_result_reused=True)
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.getw32-fp8.three-original-groups-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,stdin="inherited_original_source_stdin",stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),controller=self.q["controller"],callable=self.q["callable"],input=self.input_pin,same_parent_cgroup=self.cg,outer_resource=self.q["outer_resource"],no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns();self.parent_pid=os.getpid()
  try:self.pid=os.fork()
  except BaseException:self.so.close();self.se.close();raise
  if self.pid==0:
   os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
   started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;R=dict(schema="r47.getw32-fp8.three-original-groups-child.v1",status="FAIL_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",started_ns=started,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),input=self.input_pin,launch=self.launch_pin,controller=self.q["controller"],callable=self.q["callable"],original_callables_and_all_predicates_unchanged=True,outer_resource=self.q["outer_resource"],compiler_executed=False,native_executed=False)
   def child_mark(name):
    row=dict(name=name,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(three_group_phase=row),sort_keys=True),flush=True)
   try:
    R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(R["initial_cgroup"])
    need(os.getppid()==self.parent_pid and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"fork child unchanged parent identity and resource envelope")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"complete frozen child controller and invocation")
    result=work(child_mark)
    need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group result fields")
    result_pin=put(self.root/"RESULT.json",result)
    for n,b in fixed.items():need(read(self.fixed_root/n,pin(b))==b,"all35 original semantic inputs unchanged in child")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"final unchanged complete child control")
    R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(R["final_cgroup"])
    need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original cgroup and environment throughout")
    R.update(status="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",result=result_pin,all_original_populations_retained=True,full_original_results_written=True);exit_code=0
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
  mark("three_original_groups_child_started_same180s2GiB_cgroup")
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
  need(actual["status"]=="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==self.pid and actual["ppid"]==self.parent_pid,"exact original child terminal identity")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==self.q["outer_resource"]and actual["input"]==self.input_pin and actual["launch"]==self.launch_pin,"complete original same-cgroup invocation")
  need(actual["controller"]==self.q["controller"]and actual["callable"]==self.q["callable"]and actual["all_original_populations_retained"]is True and actual["full_original_results_written"]is True,"complete original three-group execution")
  names=[r["name"]for r in actual["phases"]]
  need(names==["full_original_adjoint1115_legacy745_executed","full_original_integer_getter4640_and3_executed","full_original_client160_480_each_and_all_negatives_executed"],"all three original population phase markers")
  stdout=self.read(self.root/"stdout.log");printed=[json.loads(line)for line in stdout.splitlines()]
  need(len(printed)==4 and [r["three_group_phase"]for r in printed[:-1]]==actual["phases"],"complete child phase stream")
  last=printed[-1];need(last["status"]==actual["status"]and self.read(last["actual"]["path"],last["actual"])==actual_raw,"complete child terminal stdout")
  need(self.read(self.root/"stderr.log")==b"","complete original successful three-group stderr")
  result_raw=self.read(actual["result"]["path"],actual["result"]);result=json.loads(result_raw)
  need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group returned result")
  artifacts=[]
  def check(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     b=self.read(v["path"],v);artifacts.append(dict(path=v["path"],**pin(b)))
    for x in v.values():check(x)
   elif type(v)is list:
    for x in v:check(x)
  check(result)
  need(result["client_counts"]["client14"]["original_cases"]==result["client_counts"]["canonical_client14"]["original_cases"]==160 and result["client_counts"]["client14"]["original_backward_calls"]==result["client_counts"]["canonical_client14"]["original_backward_calls"]==480,"complete original two-client case counts")
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 original semantic input bytes unchanged after child")
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire child controller and input unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=actual["result"],wait4=self.wait_pin,launch=self.launch_pin,input=self.input_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,memory_peak_within_original_limit=True)
  return result
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)

def three_original_groups(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,M,current,A,parent,getter_after,getter_before,old_adjoint,previous):
 adjoint_base=inverse_functions(semantic,A);old_adj_base=once(inverse_functions(parent,A),getter_after,getter_before)
 need(pin(old_adj_base)==old_adjoint["runtime"],"complete historical adjoint baseline")
 old_a=copy.deepcopy(A);old_a["parent_runtime"]=pin(old_adj_base)
 need(pin(enc(old_a))==ident(previous["adjoint_effective_spec"])==old_adjoint["spec"],"whole original adjoint data spec")
 new_a=copy.deepcopy(A);new_a["parent_runtime"]=pin(adjoint_base);adjoint_spec=enc(new_a)
 need(apply_dictionary(M.parse_source(adjoint_base)["definitions"],new_a)==current["definitions"],"all4459 adjoint definitions reconstruct exact current runtime")
 adjoint_spec_entry=put(out/"ADJOINT_CURRENT_COMPOSED_SPEC.json",adjoint_spec)
 adjoint_relation=packed(out/"ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(before=dict(pin(adjoint_base),whole_utf8=adjoint_base.decode()),after=dict(pin(semantic),whole_utf8=semantic.decode()),original_spec=dict(pin(enc(old_a)),whole_utf8=enc(old_a).decode()),current_spec=dict(pin(adjoint_spec),whole_utf8=adjoint_spec.decode()),original_two_exact_function_inverses=True,all4459_definitions_equal_current=True,verifier=pin(fixed["ADJOINT_MODEL.py"])))
 AM=module("_joint_original_adjoint_model",fixed["ADJOINT_MODEL.py"],root/"ADJOINT_MODEL.py")
 am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])
 need(am["status"]==old_adjoint["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"complete original1115/745")
 ac=copy.deepcopy(am);adjoint_identities=[]
 for field,new_pin,old_pin in(("runtime",pin(adjoint_base),pin(old_adj_base)),("spec",pin(adjoint_spec),pin(enc(old_a)))):
  need(ac[field]==new_pin and old_adjoint[field]==old_pin,"whole adjoint source identities")
  adjoint_identities.append(dict(path="/"+field,before=old_pin,after=new_pin));ac[field]=old_pin
 need(ac==old_adjoint,"entire original adjoint result, including all counts/traces/numeric data")
 for n,row in am["primitives"].items():need(row["whole_utf8"].encode()==current["definitions"][n],"every original adjoint synthetic-cutpoint source body bound")
 adjoint_result=packed(out/"COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib",dict(current=am,original=old_adjoint,only_source_identities_changed=adjoint_identities))
 mark("full_original_adjoint1115_legacy745_executed")
 extraction=[]
 for original,helper,proof,core_key,pin_key,indent in(
  ("component/models/HIA_GETTER_MODEL.py","GETTER_SEMANTICS.py","GETTER_SEMANTICS_PROOF.json","whole_original_semantic_core","semantic_core",True),
  ("component/models/CLIENT_MODEL.py","CLIENT_SEMANTICS.py","CLIENT_SEMANTICS_PROOF.json","whole_main_predicate_core","core",False)):
  ep=json.loads(fixed[proof]);core=ep[core_key].encode();orig=fixed[original];replay=fixed[helper]
  need(pin(orig)==ep["original"]and pin(core)==ep[pin_key]and orig.count(core)==1,"entire original semantic predicate core")
  expected=b"".join(b" "+line if line.strip()else line for line in core.splitlines(keepends=True))if indent else core
  need(replay.count(expected)==1,"every original predicate retained in callable")
  extraction.append(dict(original=pin(orig),helper=pin(replay),core=pin(core),entire_original_core=True,standalone_budget_replaced_by_original_outer180_seconds_2GiB=True))
 getter_report=json.loads(fixed["component/actual/HIA_REPORT.json"])
 old_getter=unpack(fixed["component/actual/HIA_COMPLETE_MODEL.json.zlib.b64"],getter_report["compressed"],getter_report["model"])
 Get=module("_joint_original_getter_semantics",fixed["GETTER_SEMANTICS.py"],root/"GETTER_SEMANTICS.py")
 getter=Get.verify(fixed["component/HIA_PATCH_SPEC.json"].decode(),fixed["component/FROZEN_HIA_VM.py"].decode())
 need(enc(getter)==old_getter and len(getter["states"])==4640 and len(getter["mutations"])==3,"all original4640 getter states and three mutations exactly equal")
 getter_result=packed(out/"COMPLETE_ORIGINAL_GETTER_CURRENT_RESULT.json.zlib",getter)
 mark("full_original_integer_getter4640_and3_executed")
 prep=json.loads(fixed["component/inputs/diagnostics160/REPORT.json"])
 selected=unpack(fixed["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=unpack(fixed["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 selected_entry=put(out/"client-inputs/SELECTED_ORIGINAL_RECORDS.json",selected);put(out/"client-inputs/ORIGINAL_1428_FIELDS.json",fields)
 DS=json.loads(fixed["component/PATCH_SPEC.json"]);PS=json.loads(fixed["POST28_SPEC.json"]);GS=json.loads(fixed["GRAPH_SPEC.json"])
 old_support=json.loads(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])
 need(pin(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])==ident(DS["parent_source_index"]),"whole original diagnostic support index")
 ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
 need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
 def pairs(body,spec,role,reverse=False):
  order=("backward","physical_backward_metadata")
  for n in reversed(order)if reverse else order:
   a,b=(spec["clients"][role][n][k]for k in(("after","before")if reverse else("before","after")))
   need(pin(a["whole_utf8"].encode())==ident(a)and pin(b["whole_utf8"].encode())==ident(b),"full original client method identities")
   body=once(body,a["whole_utf8"].encode(),b["whole_utf8"].encode())
  return body
 support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
 support_entry=put(out/"CLIENT_CURRENT_PHYSICAL_SUPPORT_INDEX.json",support)
 E=copy.deepcopy(DS);E["parent_source_index"]=support_entry;client_relations=[];client_baselines={}
 Post=module("_joint_frozen_post28_apply",fixed["POST28_APPLY.py"],root/"POST28_APPLY.py")
 for role in("client14","canonical_client14"):
  n="heptatorch/_tensor.py";current_file=context["after"][role][n];parent_file=context["parent"][role][n]
  need(current_file==parent_file,"all current ef9b Tensor diagnostic and graph methods unchanged by45")
  historical_diagnostic=once(parent_file,ga,gb);historical_post=pairs(historical_diagnostic,DS,role,True)
  historical_original=pairs(historical_post,PS,role,True)
  need(pin(historical_original)==ident(old_support[role][n]),"complete original client before post28/status5/graph")
  need(Post.apply(historical_original,role,PS)==historical_post and pairs(historical_post,DS,role)==historical_diagnostic,"all complete original client forward functions")
  need(once(historical_diagnostic,gb,ga)==parent_file,"complete graph forward reconstruction of parent")
  row=E["clients"][role]
  need(row["backward"]==DS["clients"][role]["backward"]and row["physical_backward_metadata"]==DS["clients"][role]["physical_backward_metadata"],"both original complete diagnostic method pairs unchanged")
  baseline=pairs(current_file,E,role,True)
  need(pairs(baseline,E,role)==current_file,"entire current module reconstructed by the original complete diagnostic pair")
  row["source_file"]=put(out/("client-inputs/"+role+"/_tensor.py"),baseline);client_baselines[role]=baseline
  rank_name="heptatorch/_rankn.py";rank_row=context["S"]["clients"][role+"/"+rank_name]
  rank_before=rank_row["before"]["text"].encode();rank_after=rank_row["after"]["text"].encode()
  need(context["parent"][role][rank_name]==rank_before and context["after"][role][rank_name]==rank_after,"complete exact45 rank-N client endpoints")
  need(pin(rank_before)==ident(old_support[role][rank_name])and pin(rank_after)==ident(after_rows[role][rank_name]),"original and physical rank-N support body identities")
  rank_back=rank_after
  for e in reversed(rank_row["exact_edits"]):rank_back=once(rank_back,e["after"].encode(),e["before"].encode())
  need(rank_back==rank_before,"whole original rank-N support inverse")
  client_relations.append(dict(role=role,current_module=dict(pin(current_file),whole_utf8=current_file.decode()),current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),original_support_module=dict(pin(historical_original),whole_utf8=historical_original.decode()),original_post28_module=pin(historical_post),original_status5_module=pin(historical_diagnostic),ef9b_parent_module=pin(parent_file),original160_before_and_after_methods_unmodified=True,all_whole_forward_and_inverse=True,rank_N_support_inverse=dict(before=dict(pin(rank_before),whole_utf8=rank_before.decode()),after=dict(pin(rank_after),whole_utf8=rank_after.decode()),exact_edits=rank_row["exact_edits"]),other12_support_files_unchanged=True))
  for name,b in context["after"][role].items():
   need(pin(b)==ident(after_rows[role][name]),"whole current physical client support")
   if name not in(n,rank_name):need(pin(b)==ident(old_support[role][name]),"all other24 support files identical to original model")
 Eraw=enc(E);client_spec_entry=put(out/"CLIENT_CURRENT_COMPOSED_SPEC.json",Eraw)
 client_relation=packed(out/"CLIENT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(original_spec=dict(pin(fixed["component/PATCH_SPEC.json"]),whole_utf8=fixed["component/PATCH_SPEC.json"].decode()),current_spec=dict(pin(Eraw),whole_utf8=Eraw.decode()),complete_two_client_relations=client_relations,current_all28_physical_support=support_entry,original_reference_records=pin(selected),original1428_fields=pin(fields),entire_original_population_retained=True))
 Client=module("_joint_original_client_semantics",fixed["CLIENT_SEMANTICS.py"],root/"CLIENT_SEMANTICS.py")
 client_raw,client_counts,client_changes=Client.verify(Eraw.decode(),fields.decode(),selected_entry,out/"client-diagnostics-model")
 crpt=json.loads(fixed["component/actual/CLIENT_REPORT.json"])
 prior_client_raw=unpack(fixed["component/actual/CLIENT_MODEL_COMPLETE.json.zlib.b64"],crpt["compressed"],crpt["complete_model"])
 need(client_counts==crpt["counts"],"all original160/480/1428/216 and all prior negative/malformed/mutation counts")
 clients=json.loads(client_raw);prior_clients=json.loads(prior_client_raw);cc=copy.deepcopy(clients);support_changes=[]
 need(len(cc["clients"])==len(prior_clients["clients"])==2,"both original client populations")
 for now,old in zip(cc["clients"],prior_clients["clients"]):
  role=now["role"];need(role==old["role"]and role in("client14","canonical_client14"),"original client role order")
  need(set(now["support_inputs"])==set(old["support_inputs"])==set(after_rows[role]),"all14 support members")
  for n in now["support_inputs"]:
   a=now["support_inputs"][n];b=old["support_inputs"][n]
   need(a==ident(after_rows[role][n])and b==ident(old_support[role][n]),"exact current and historical full support body identities")
   if a!=b:
    need(n in("heptatorch/_tensor.py","heptatorch/_rankn.py"),"only exact current Tensor or45 rank-N support differs")
    support_changes.append(dict(role=role,name=n,before=b,after=a,whole_file_inverse=next(x for x in client_relations if x["role"]==role)))
    now["support_inputs"][n]=b
  need(client_changes[role]==dict(before=pin(client_baselines[role]),after=pin(context["after"][role]["heptatorch/_tensor.py"]),whole_inverse=True),"both complete generated client outputs equal current physical files")
 need(enc(cc)==prior_client_raw,"entire original diagnostic result unchanged except exact full support-module identities")
 client_result=packed(out/"COMPLETE_ORIGINAL_CLIENT_CURRENT_RESULT.json.zlib",dict(current=clients,original=prior_clients,counts=client_counts,current_module_changes=client_changes,complete_support_identity_changes=support_changes,all_original_trace_error_warning_negative_mutation_records_equal=True))
 mark("full_original_client160_480_each_and_all_negatives_executed")
 return dict(adjoint_spec_entry=adjoint_spec_entry,adjoint_relation=adjoint_relation,adjoint_result=adjoint_result,extraction=extraction,getter_result=getter_result,client_result=client_result,client_relation=client_relation,client_spec_entry=client_spec_entry,client_counts=client_counts,support_entry=support_entry)

def verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark):
 tasks=[]
 try:return _verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks)
 finally:
  for task in tasks:task.cleanup()

def _verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 M=context["M"];physical=context["physical_parsed"];parent=context["parent"]["source82"][RP]
 current=M.parse_source(semantic);parent_parsed=context["old_parsed"]
 need(semantic==context["semantic"]and pin(semantic)==context["composition"]["semantic_runtime"]and len(current["definitions"])==4459,"complete exact seven-body-projected38 functional endpoint")
 need(pin(context["after"]["source82"][RP])==context["composition"]["physical_runtime"],"whole actual19645 physical runtime")
 need(set(physical["definitions"])==set(current["definitions"]),"same physical and model function set")
 F=context["S38"];frows=F["functions"];seven=context["projected_names"]
 need(len(frows)==38 and set(frows)==context["changed_names"]-seven and len(seven)==7,"all original38 plus seven explicit equivalent bodies")
 for n,b in physical["definitions"].items():
  if n not in seven:need(b==current["definitions"][n]and physical["calls"][n]==current["calls"][n],"all4452 nonprojected bodies and calls remain exact physical bytes")
  else:
   row=context["S"]["functions"][n]
   need(b==row["after"]["text"].encode()and current["definitions"][n]==row["before"]["text"].encode(),"complete explicit optimization preimage and actual45 postimage")
 for n,row in frows.items():
  need(context["S"]["functions"][n]==row and current["definitions"][n]==row["after"]["text"].encode()and parent_parsed["definitions"][n]==row["before"]["text"].encode(),"every original38 complete record and physical postimage unchanged")
 parent_report=json.loads(fixed["PARENT_REPORT.json"]);me=parent_report["model_proof"]
 original_models=unpack(fixed["PARENT_MODELS.json.zlib.b64"],me["file"],me["decoded"]);previous=json.loads(original_models)
 old_owner=previous["owner"];old_adjoint=previous["adjoint"]
 O=json.loads(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=json.loads(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=json.loads(fixed["DEAD_BLOCK_SPEC.json"])
 leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact prior unreachable-block correction")
 O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
 need(pin(enc(O))==ident(previous["owner_effective_spec"]),"complete original effective Owner spec")
 overlap=set(O["functions"])&set(frows)
 need(len(O["functions"])==9 and len(O["new_helpers"])==3 and overlap=={"capacity_graph_classification_shared_r46_v1","native_f32_owned_graph_query_r46_v1"},"exact original nine and current38 two-function overlap")
 HS=json.loads(fixed["component/HIA_PATCH_SPEC.json"]);getter_before=HS["before"]["whole_utf8"].encode();getter_after=HS["after"]["whole_utf8"].encode()
 need(current["definitions"][TARGET]==parent_parsed["definitions"][TARGET]==getter_after,"complete actual integer getter unchanged")
 owner_base=inverse_functions(parent,O,True);base_parsed=M.parse_source(owner_base)
 need(len(base_parsed["definitions"])==4456,"complete original Owner baseline population")
 old_base=once(owner_base,getter_after,getter_before)
 need(pin(old_base)==ident(O["parent_runtime"])==old_owner["runtime"],"whole historical baseline differs only by the already modeled getter")
 combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base);source_chains={}
 for n,row in frows.items():
  if n in overlap:
   original=O["functions"][n]
   need(row["before"]==original["after"],"exact overlapping complete intermediate endpoint")
   combined["functions"][n]=dict(before=copy.deepcopy(original["before"]),after=copy.deepcopy(row["after"]),exact_edits=[dict(before=original["before"]["text"],after=row["after"]["text"])])
   source_chains[n]=dict(original=copy.deepcopy(original),functional=copy.deepcopy(row),composed=copy.deepcopy(combined["functions"][n]),whole_intermediate_equal=True)
  else:combined["functions"][n]=copy.deepcopy(row)
 combined_raw=enc(combined)
 need(len(combined["functions"])==45 and combined["new_helpers"]==O["new_helpers"],"complete9+38-2 function relation with original three helpers")
 produced=apply_dictionary(base_parsed["definitions"],combined)
 need(produced==current["definitions"]and len(produced)==4459,"every current functional definition equals complete original-baseline composition")
 need(inverse_functions(semantic,combined,True)==owner_base,"whole current38 runtime inverses exactly to the4456 baseline")
 owner_spec_entry=put(out/"OWNER_CURRENT_COMPOSED_SPEC.json",combined_raw)
 owner_relation=packed(out/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(schema="r47.owner45.complete-owner-source-spec-relation.v1",historical_owner_spec=dict(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]),whole_utf8=fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"].decode()),effective_original_spec=dict(pin(enc(O)),whole_utf8=enc(O).decode()),current_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),complete_current_semantic_runtime=dict(pin(semantic),whole_utf8=semantic.decode()),complete_physical_runtime=pin(context["after"]["source82"][RP]),all4456_baseline_definitions=True,all4459_new_definitions_equal_current=True,all45_function_inverses=True,original3_helper_definitions=True,two_complete_function_composition_chains=source_chains,complete_seven_optimization_relations=context["composition"]["whole_seven_body_projection"],original38_specification=context["composition"]["original38_specification"],original_verifier=pin(fixed["OWNER_MODEL.py"]),original_owner196_is_separate_actual_gate=True))
 graph_task=GraphTask(context,after_rows,fixed,root,out,read,put,packed,mark);tasks.append(graph_task)
 mark("original_graph40and4_child_started_same180s2GiB_cgroup")
 three_task=ThreeGroupTask(lambda child_mark:three_original_groups(context,semantic,after_rows,fixed,root,out,read,put,packed,child_mark,M,current,A,parent,getter_after,getter_before,old_adjoint,previous),context,semantic,after_rows,fixed,root,out,read,put,mark);tasks.append(three_task)
 OM=module("_joint_original_owner_model",fixed["OWNER_MODEL.py"],root/"OWNER_MODEL.py")
 mark("full_original_owner_callable_start")
 om=OM.verify(owner_base,combined_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
 mark("full_original_owner_callable_return")
 owner_raw=packed(out/"COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib",om)
 need(om["status"]==old_owner["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","all original Owner predicates on current exact HIA")
 mark("full_original_owner_population_executed")
 comparable=copy.deepcopy(om);identity_changes=[];body_changes=[];counter_changes=[];serialization=[]
 for field,current_pin,historical_pin in(("runtime",pin(owner_base),pin(old_base)),("spec",pin(combined_raw),pin(enc(O)))):
  need(comparable[field]==current_pin and old_owner[field]==historical_pin,"all complete Owner source identities")
  identity_changes.append(dict(path="/"+field,before=historical_pin,after=current_pin));comparable[field]=historical_pin
 expected_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in combined["functions"].items()}
 need(comparable["full_function_inverses"]==expected_inverse,"entire current45 inverse records equal complete checked specification")
 historical_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in O["functions"].items()}
 need(old_owner["full_function_inverses"]==historical_inverse,"complete original nine inverse records")
 for n in list(comparable["full_function_inverses"]):
  row=comparable["full_function_inverses"][n]
  if n in O["functions"]:
   prior=historical_inverse[n]
   if row!=prior:
    need(n in overlap and source_chains[n]["composed"]==combined["functions"][n],"only two exact composed existing inverse records")
    body_changes.append(dict(path="/full_function_inverses/"+n,before=prior,after=copy.deepcopy(row),complete_source_chain=source_chains[n]))
    comparable["full_function_inverses"][n]=copy.deepcopy(prior)
  else:
   need(n in frows and combined["functions"][n]==frows[n],"every added inverse is a complete unchanged original38 row")
   body_changes.append(dict(path="/full_function_inverses/"+n,before=None,after=copy.deepcopy(row),complete_function_relation=frows[n]))
   del comparable["full_function_inverses"][n]
 need(comparable["full_function_inverses"]==historical_inverse,"entire original inverse table reconstructed")
 need(comparable["new_helpers"]=={n:ident(r)for n,r in combined["new_helpers"].items()}==old_owner["new_helpers"],"all three original helpers unchanged")
 need(set(comparable["complete_real_helpers"])==set(old_owner["complete_real_helpers"]),"original Owner population identical complete called-function set")
 for n,row in comparable["complete_real_helpers"].items():
  need(row["whole_utf8"].encode()==current["definitions"][n]and ident(row)==pin(current["definitions"][n]),"every actually executed current helper body")
  oldrow=old_owner["complete_real_helpers"][n]
  if row!=oldrow:
   need(n in frows and oldrow["whole_utf8"]==frows[n]["before"]["text"]and row["whole_utf8"]==frows[n]["after"]["text"]and ident(oldrow)==ident(frows[n]["before"])and ident(row)==ident(frows[n]["after"]),"only exact original38 complete helper metadata changes")
   body_changes.append(dict(path="/complete_real_helpers/"+n,before=oldrow,after=copy.deepcopy(row),complete_function_inverse=frows[n]))
   comparable["complete_real_helpers"][n]=copy.deepcopy(oldrow)
 need(len(comparable["lifecycles"])==len(old_owner["lifecycles"])==2,"both original release orders")
 for order in range(2):
  need(len(comparable["lifecycles"][order]["events"])==len(old_owner["lifecycles"][order]["events"])==2,"both original release events")
  for event in range(2):
   row=comparable["lifecycles"][order]["events"][event]["descriptors84"];prior=old_owner["lifecycles"][order]["events"][event]["descriptors84"]
   need(set(row)=={3,4}and all(type(k)is int for k in row)and set(prior)=={"3","4"},"only original integer JSON keys")
   need(all(type(row[n])is list and len(row[n])==84 and row[n]==prior[str(n)]for n in(3,4)),"all168 original descriptor words identical")
   comparable["lifecycles"][order]["events"][event]["descriptors84"]={str(n):row[n]for n in(3,4)}
   serialization.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",all168_original_values_identical=True))
 def counters(now,old,path):
  need(type(now)is type(old),"strict result type "+path)
  if type(now)is dict:
   need(set(now)==set(old),"complete result keys "+path)
   expected_steps=0
   if "calls"in now:
    current_calls=copy.deepcopy(now["calls"]);prior_calls=old["calls"]
    need(type(current_calls)is dict and type(prior_calls)is dict and all(type(v)is int and v>=0 for v in list(current_calls.values())+list(prior_calls.values())),"complete original dynamic call counter domains")
    private=prior_calls.get(PRIVATE_RELEASE,0);released=prior_calls.get(RELEASE,0)
    expected_calls=copy.deepcopy(prior_calls)
    for name,delta in(("dptr",private),(LOCAL_GETW,5*private)):
     if delta:expected_calls[name]=expected_calls.get(name,0)+delta
    need(current_calls==expected_calls,"only fully accounted exact low-rank release reads and call counts "+path)
    expected_steps=released+2*private
    named=re.fullmatch(r"/named_cases/([0-3])/lifecycles/([0-3])",path)
    if named:
     case_number,prefix_number=map(int,named.groups());case=old_owner["named_cases"][case_number]
     root_node=case["source_node"];view_node=case["constructor_result"]
     need(type(root_node)is int and type(view_node)is int and 0<root_node<view_node and case["source_dtype"]in(7,8),"exact original named complex parent and constructed view")
     order=[view_node,root_node]if prefix_number<2 else[root_node,view_node]
     prefix_length=1+(prefix_number%2)
     need(len(case["lifecycles"])==4 and old["order"]==order and len(old["events"])==prefix_length and [e["node"]for e in old["events"]]==order[:prefix_length]and released==private==2,"exact two named release orders, event prefix and shared final call counters")
     # The root's public release leaves its view-owned reference alive.
     # view-first retires one row; root-first retires none before the view drop.
     # Both final prefixes retire the two rows; calls dictionaries are shared.
     retired=2 if prefix_length==2 else int(order[0]==view_node)
     expected_steps=3*retired
    if current_calls!=prior_calls:
     counter_changes.append(dict(path=path+"/calls",before=copy.deepcopy(prior_calls),after=current_calls,exact_added=dict(dptr=private,**{LOCAL_GETW:5*private}),reason="Each original valid low-rank complex call to the complete private-release function passes its new table bound and reads rank,dtype,kind,requires before returning to the original previous block. The complete original model returns and all memory fields are separately compared.",complete_function=frows[PRIVATE_RELEASE],no_call_counter_discarded=True))
    now["calls"]=copy.deepcopy(prior_calls)
   if "steps"in now:
    need(type(now["steps"])is int and type(old["steps"])is int and now["steps"]==old["steps"]+expected_steps,"exact complete low-rank release block-count relation "+path)
    if expected_steps:
     counter_changes.append(dict(path=path+"/steps",before=old["steps"],after=now["steps"],delta=expected_steps,reason="One new high-complex admission block in each complete ua2019 low-rank release, and two bounded field blocks in each complete unifiedhalf low-rank release. Named lifecycle prefix rows retain the shared final calls dictionary but snapshot steps. Exact source/view nodes and release order prove that view-first retires one row, root-first retires no row before the view drop, and each final prefix retires both. All prefix and final values are checked explicitly.",complete_functions={n:frows[n]for n in(RELEASE,PRIVATE_RELEASE)},no_step_counter_discarded=True))
     now["steps"]=old["steps"]
   else:need(expected_steps==0,"no unrecorded release steps")
   for k in now:counters(now[k],old[k],path+"/"+str(k))
  elif type(now)is list:
   need(len(now)==len(old),"complete result list "+path)
   for i,(a,b)in enumerate(zip(now,old)):counters(a,b,path+"/"+str(i))
  else:need(now==old,"complete original result value "+path)
 counters(comparable,old_owner,"")
 need(comparable==old_owner,"entire original Owner result after exact whole-source and individually accounted lifecycle counter relations")
 owner_comparison=packed(out/"OWNER_COMPLETE_HISTORICAL_COMPARISON.json.zlib",dict(original_model=old_owner,current_model=om,source_identity_changes=identity_changes,exact_original38_body_metadata=body_changes,exact_integer_key_serialization=serialization,individually_accounted_counter_changes=counter_changes,all_original_return_error_memory_and_lifetime_fields_identical=True,full_original_population_and_verifier_retained=True,all_current_function_bodies_bound=True,no_dynamic_fields_ignored=True))
 three_result=three_task.complete()
 adjoint_spec_entry=three_result["adjoint_spec_entry"]
 adjoint_relation=three_result["adjoint_relation"]
 adjoint_result=three_result["adjoint_result"]
 extraction=three_result["extraction"]
 getter_result=three_result["getter_result"]
 client_result=three_result["client_result"]
 client_relation=three_result["client_relation"]
 client_spec_entry=three_result["client_spec_entry"]
 client_counts=three_result["client_counts"]
 support_entry=three_result["support_entry"]
 mark("all_three_original_groups_complete_and_every_result_reverified")
 graph_report_raw,graph_report,gp,graph_relation=graph_task.complete(support_entry);graph_root=graph_task.root
 mark("full_original_graph40_and4_executed")
 final=dict(schema="r47.highcomplex196.owner45.five-complete-original-semantic-groups.v1",status="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",physical_runtime=pin(context["after"]["source82"][RP]),exact38_functional_runtime=pin(semantic),current_function_count=4459,original_Owner_baseline_function_count=4456,original_owner_verifier=pin(fixed["OWNER_MODEL.py"]),original_adjoint_verifier=pin(fixed["ADJOINT_MODEL.py"]),original_getter_verifier=pin(fixed["GETTER_SEMANTICS.py"]),original_client_verifier=pin(fixed["CLIENT_SEMANTICS.py"]),original_graph_verifier=pin(fixed["GRAPH_MODEL.original.py"]),owner=dict(result=owner_raw,comparison=owner_comparison,source_spec_relation=owner_relation,effective_spec=owner_spec_entry),adjoint=dict(result=adjoint_result,source_spec_relation=adjoint_relation,effective_spec=adjoint_spec_entry,total_controls=1115,legacy_complete_trace_matches=745),integer_getter=dict(result=getter_result,total_states=4640,mutations=3,actual_function=pin(current["definitions"][TARGET]),synthetic_external_contracts_preserved=True),client_diagnostics=dict(result=client_result,source_spec_relation=client_relation,effective_spec=client_spec_entry,counts=client_counts),graph_lifecycle=dict(report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_report_raw)),proof=gp,source_relation=graph_relation,comparisons=40,mutants=4,child=graph_task.receipt),complete_original_semantic_core_extraction=extraction,three_group_execution=three_task.receipt,all_original_populations_retained=True,all_verifier_callables_original=True,all4452_nonprojected_HIA_bodies_match_current_physical=True,all38_functional_postimages_exact=True,exact_seven_whole_body_projection=context["composition"]["whole_seven_body_projection"],original196_actual_gate_separate=True,complete_physical_SOURCE_gate_required=True,compiler_executed=False,native_executed=False,prior_qualification_transferred=False)
 return final
