"""One controlled query-model child within the original total SOURCE cgroup."""
import hashlib,json,os,resource,signal,sys,time
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
QUERY_FUNCTION={"bytes":4562,"sha256":"ae04910381ad9f9aa76ec5bfa648cf4c40d5b323741742d374960338ae20a69d"}
QUERY_INTEGRATION={"bytes":19794,"sha256":"4f30de6f22ade8332971087b60a05122ad728cf8c1f8d069df6a7c12c43f00bb"}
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
class QueryGroupTask:
 def __init__(self,work,context,semantic,after_rows,fixed,root,out,read,put,mark):
  self.root=Path(out)/"query-group-child";self.root.mkdir(parents=True,exist_ok=False);self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.collected=False;self.receipt=None
  self.controller_path=Path(__file__);self.controller_raw=read(self.controller_path);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and "heptatorch-r47-c188-source-owner-match-cache-39d4e389-v5-followupv2.service"in self.cg["path"],"original total180s/2GiB source unit")
  self.memory_at_launch=source_memory(self.cg);self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.q=dict(schema="r47.getw32-fp8.query-original-groups-fork-inputs.v1",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),callable=dict(name="replay_query_groups",source=QUERY_FUNCTION,integration=QUERY_INTEGRATION,original_query_control=QUERY_CONTROL),execution="fork_frozen_complete_callable",current_physical_runtime=pin(semantic),parent_runtime=pin(context["parent"]["source82"][RP]),physical_all110=after_rows,counts=context["counts"],recorded_binding_prelude=context["recorded_binding_prelude"],physical_gate_prelude=context["physical_gate_prelude"],all163_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_argv=self.original_argv,env=self.environment,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),populations=dict(seven_controls=1302,seven_mutations=8,unroll_controls=202,unroll_mutations=5,loop_concrete_controls=2304,loop_mutations=6,directory_controls=338,directory_successful=192,directory_trapping=146,directory_mutations=6),original_callables_and_all_predicates_unchanged=True,no_model_result_reused=True)
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.getw32-fp8.query-original-groups-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,stdin="inherited_original_source_stdin",stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),controller=self.q["controller"],callable=self.q["callable"],input=self.input_pin,same_parent_cgroup=self.cg,outer_resource=self.q["outer_resource"],no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns();self.parent_pid=os.getpid()
  try:self.pid=os.fork()
  except BaseException:self.so.close();self.se.close();raise
  if self.pid==0:
   os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
   started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;R=dict(schema="r47.getw32-fp8.query-original-groups-child.v1",status="FAIL_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",started_ns=started,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),input=self.input_pin,launch=self.launch_pin,controller=self.q["controller"],callable=self.q["callable"],recorded_binding_prelude=self.q["recorded_binding_prelude"],physical_gate_prelude=self.q["physical_gate_prelude"],original_callables_and_all_predicates_unchanged=True,outer_resource=self.q["outer_resource"],compiler_executed=False,native_executed=False)
   def child_mark(name):
    row=dict(name=name,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(query_group_phase=row),sort_keys=True),flush=True)
   try:
    R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(R["initial_cgroup"])
    need(os.getppid()==self.parent_pid and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"fork child unchanged parent identity and resource envelope")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"complete frozen child controller and invocation")
    result=work(child_mark)
    need(type(result)is dict and set(result)==set(QUERY_RESULT_KEYS),"complete three-group result fields")
    result_pin=put(self.root/"RESULT.json",result)
    for n,b in fixed.items():need(read(self.fixed_root/n,pin(b))==b,"all163 original query inputs unchanged in child")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"final unchanged complete child control")
    R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(R["final_cgroup"])
    need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original cgroup and environment throughout")
    R.update(status="PASS_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",result=result_pin,all_original_populations_retained=True,full_original_results_written=True);exit_code=0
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
  need(actual["status"]=="PASS_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==self.pid and actual["ppid"]==self.parent_pid,"exact original child terminal identity")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==self.q["outer_resource"]and actual["input"]==self.input_pin and actual["launch"]==self.launch_pin,"complete original same-cgroup invocation")
  need(actual["controller"]==self.q["controller"]and actual["callable"]==self.q["callable"]and actual["all_original_populations_retained"]is True and actual["full_original_results_written"]is True,"complete original three-group execution")
  need(actual["recorded_binding_prelude"]==self.q["recorded_binding_prelude"],"exact unchanged recorded-binding prelude declaration")
  need(actual["physical_gate_prelude"]==self.q["physical_gate_prelude"],"entire original physical-gate prelude declaration")
  names=[r["name"]for r in actual["phases"]]
  need(names==["query_child_original1302_and8_passed","query_child_original202_and5_passed","query_child_original2304_and6_passed","query_child_original338_and6_passed"],"all four original query population phase markers")
  stdout=self.read(self.root/"stdout.log");printed=[json.loads(line)for line in stdout.splitlines()]
  need(len(printed)==5 and [r["query_group_phase"]for r in printed[:-1]]==actual["phases"],"complete child phase stream")
  last=printed[-1];need(last["status"]==actual["status"]and self.read(last["actual"]["path"],last["actual"])==actual_raw,"complete child terminal stdout")
  need(self.read(self.root/"stderr.log")==b"","complete original successful three-group stderr")
  result_raw=self.read(actual["result"]["path"],actual["result"]);result=json.loads(result_raw)
  need(type(result)is dict and set(result)==set(QUERY_RESULT_KEYS),"complete three-group returned result")
  artifacts=[]
  def check(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     b=self.read(v["path"],v);artifacts.append(dict(path=v["path"],**pin(b)))
    for x in v.values():check(x)
   elif type(v)is list:
    for x in v:check(x)
  check(result)
  need(result["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS"and all(result[k]==v for k,v in self.q["populations"].items())and result["original_complete_callables_and_VM_unchanged"]is True and result["whole_proofs_equal_original"]is True and result["all163_inputs_unchanged"]is True,"complete original query populations and predicates")
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all163 original query input bytes unchanged after child")
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire child controller and input unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=actual["result"],wait4=self.wait_pin,launch=self.launch_pin,input=self.input_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,memory_peak_within_original_limit=True)
  return result
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)
