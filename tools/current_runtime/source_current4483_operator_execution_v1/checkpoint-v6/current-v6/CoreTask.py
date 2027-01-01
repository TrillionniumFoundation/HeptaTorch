"""Early immutable Core preparation; original five models wait for the real physical gate."""
import concurrent.futures,copy,hashlib,json,os,resource,signal,sys,time,traceback,zlib
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
UNIT='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
CURRENT_MANIFEST={'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}
GATE_FIELDS=("units","summary","unit_comparisons","ssa","declarations","cfg","counts")
RESULT_KEYS=tuple(["schema","status","physical_runtime","exact32_projected_runtime","current_function_count","original_Owner_baseline_function_count","original_owner_verifier","original_adjoint_verifier","original_getter_verifier","original_client_verifier","original_graph_verifier","current_client_verifier","current_client_warning_fixture","current_client_result_relation","current_asset_manifest","current_input_readback","owner","adjoint","integer_getter","client_diagnostics","graph_lifecycle","complete_original_semantic_core_extraction","three_group_execution","all_original_populations_retained","all_original_population_results_compared","all_verifier_callables_original","original_owner_adjoint_getter_graph_callables_unchanged","legacy_e09_ordinary_body_and_source_relations_rechecked","all_current110_physical_bytes_bound","all4470_current_semantic_definitions_reconstructed","current_physical_and_model_endpoints_bound","current_root_function_source_relations","owner_function_rows","owner_helper_rows","root_component","root_component_scope","complete_physical_SOURCE_gate_required","compiler_executed","native_executed","prior_qualification_transferred"])
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
class ParentCancelled(BaseException):pass
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for k,v in rows:need(k not in result,"unique complete JSON key");result[k]=v
 return result
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def source_cgroup():
 raw=Path("/proc/self/cgroup").read_text();rows=[r[3:]for r in raw.splitlines()if r.startswith("0::")]
 need(len(rows)==1,"one unified original SOURCE cgroup");base=Path("/sys/fs/cgroup")/rows[0].lstrip("/")
 return dict(text=raw,path=rows[0],memory_max=(base/"memory.max").read_text(),cpu_max=(base/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
def source_memory(cg):
 base=Path("/sys/fs/cgroup")/cg["path"].lstrip("/")
 raw={n:(base/n).read_text()for n in("memory.current","memory.peak","memory.events")};events={}
 for line in raw["memory.events"].splitlines():
  name,value=line.split();need(name not in events and value.isdecimal(),"unique actual cgroup event");events[name]=int(value)
 current=int(raw["memory.current"].strip());peak=int(raw["memory.peak"].strip())
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"original total2GiB and no OOM kill")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=raw)
def gate_values(shape,context,counts,limits):
 need(all(k in context for k in GATE_FIELDS),"all seven original physical context outputs exist")
 need(context["counts"]==shape["counts"]==counts and shape["original_limits"]==limits,"actual unchanged complete physical counts and14 limits")
 need(shape["all64_original14"]is True and shape["original_native_ssa_limit"]==2047 and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True,"every original physical predicate succeeded")
 need(shape["summary"]==context["summary"]and shape["unit_comparisons"]==context["unit_comparisons"]and len(context["units"])==len(context["unit_comparisons"])==64,"all seven outputs retained, including complete64 parsed units and comparisons")
 ssa=context["ssa"];cfg=context["cfg"]
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4470 and ssa["unit_function_instances"]==4498,"full original SSA population")
 need(context["declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4470 and cfg["unit_function_instances"]==4498,"full original declaration/CFG populations")
 return dict(physical=shape,original_SSA=ssa,full_declarations=context["declarations"],full_CFG=cfg)
def current_asset_rows(value):
 rows={}
 def walk(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    row=dict(path=v["path"],**ident(v))
    need(row["path"]not in rows or rows[row["path"]]==row,"one complete current asset identity per path")
    rows[row["path"]]=row
   for x in v.values():walk(x)
  elif type(v)is list:
   for x in v:walk(x)
 walk(value)
 return rows

def unpack_gate(read,row):
 raw=read(row["compressed"]["path"],row["compressed"]);z=zlib.decompressobj();decoded=z.decompress(raw,row["decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==row["decoded"],"whole bounded original physical gate proof")
 value=parse(decoded);need(type(value)is dict and set(value)=={"physical","original_SSA","full_declarations","full_CFG"},"complete original physical gate proof fields")
 return value
def write_pipe(fd,raw):
 view=memoryview(raw)
 while view:
  n=os.write(fd,view);need(n>0,"complete one-shot barrier descriptor write");view=view[n:]
def read_pipe(fd,limit=4096):
 parts=[];total=0
 while True:
  b=os.read(fd,min(1024,limit-total+1))
  if not b:break
  total+=len(b);need(total<=limit,"bounded complete gate descriptor");parts.append(b)
 raw=b"".join(parts);need(raw,"parent closed before a real physical gate grant");return raw
def collection_key(args):
 need(type(args)is tuple and len(args)in(1,2),"complete original collection read arity")
 path=Path(args[0]);need(path.is_absolute(),"absolute original collection read path")
 expected=None
 if len(args)==2:
  need(type(args[1])is dict and type(args[1].get("bytes"))is int and args[1]["bytes"]>=0 and type(args[1].get("sha256"))is str,"complete original collection read identity")
  expected=copy.deepcopy(args[1])
 return dict(path=str(path),arity=len(args),expected=expected)
class OrderedCollectionReads:
 def __init__(self,original_read,jobs,original_jobs):
  need(callable(original_read)and type(jobs)is list and type(original_jobs)is list and len(original_jobs)==77 and len(jobs)>=82,"all77 original collection roles plus every current relation/input role")
  self.expected_count=len(jobs);self.original_keys=tuple(collection_key(tuple(x))for x in original_jobs)
  scan=0;indices=[]
  for key in self.original_keys:
   while scan<len(jobs)and collection_key(tuple(jobs[scan]))!=key:scan+=1
   need(scan<len(jobs),"every original collection role remains in original relative order")
   indices.append(scan);scan+=1
  self.original_role_indices=tuple(indices)
  self.original_read=original_read;self.jobs=tuple(tuple(x)for x in jobs);self.keys=tuple(collection_key(x)for x in self.jobs)
  self.cursor=0;self.rows=[];self.pending={};self.pool=None;self.closed=False;self.completed=False;self.maximum_pending=0
  self.started_ns=time.monotonic_ns();self.started_cpu_ns=time.process_time_ns()
 def _work(self,i):
  args=self.jobs[i];need(collection_key(args)==self.keys[i],"unchanged complete collection read arguments")
  start=time.monotonic_ns();cpu=time.thread_time_ns();value=self.original_read(*args)
  return value,dict(index=i,call=self.keys[i],result=pin(value),wall_ns=time.monotonic_ns()-start,thread_cpu_ns=time.thread_time_ns()-cpu)
 def _submit(self,i):
  need(self.pool is not None and not self.closed and i not in self.pending,"one live original collection read")
  self.pending[i]=self.pool.submit(self._work,i);self.maximum_pending=max(self.maximum_pending,len(self.pending))
  need(self.maximum_pending<=4,"at most four pending original collection reads or results")
 def __enter__(self):
  need(self.pool is None and not self.closed,"one collection read pool")
  self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=4)
  try:
   for i in range(4):self._submit(i)
  except BaseException:
   self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True;raise
  return self
 def read(self,*args):
  i=self.cursor;need(self.pool is not None and not self.closed and i<len(self.jobs),"original collection read within its exact scope")
  need(collection_key(args)==self.keys[i],"unchanged original collection read order, arity and entire arguments")
  value,row=self.pending.pop(i).result();need(row["index"]==i and row["call"]==self.keys[i],"exact current collection result")
  self.rows.append(row);self.cursor+=1
  if i+4<len(self.jobs):self._submit(i+4)
  return value
 def __exit__(self,kind,error,tb):
  try:
   if kind is None:
    need(self.cursor==self.expected_count and len(self.rows)==self.expected_count and not self.pending,"all original and current collection reads consumed")
    self.completed=True
  finally:
   need(self.pool is not None,"collection pool existed");self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True
  return False
 def report(self):
  need(self.closed and self.completed and self.cursor==self.expected_count and len(self.rows)==self.expected_count,"all original and current collection reads and workers complete")
  need([r["index"]for r in self.rows]==list(range(self.expected_count))and [r["call"]for r in self.rows]==list(self.keys),"all original and current collection roles and order")
  need([self.rows[i]["call"]for i in self.original_role_indices]==list(self.original_keys),"all77 original collection roles actually consumed")
  return dict(schema="r47.current47.complete-core-collection-readback.v1",status="PASS_ALL_ORIGINAL77_AND_CURRENT_TERMINAL_COLLECTION_READS",logical_reads=self.expected_count,original_logical_roles=77,original_role_indices=list(self.original_role_indices),maximum_pending=self.maximum_pending,max_workers=4,all_workers_joined=True,original_reader_unchanged=True,all_original_collector_predicates_retained=True,no_input_or_result_cache=True,all_logical_roles_retained=True,total_read_bytes=sum(r["result"]["bytes"]for r in self.rows),elapsed_ns=time.monotonic_ns()-self.started_ns,cpu_ns=time.process_time_ns()-self.started_cpu_ns,rows=self.rows)
class CoreGroupTask:
 def __init__(self,work,context,semantic,physical,after_rows,fixed,root,out,read,put,mark,source_start_ns,core_source,source_program):
  self.root=Path(out)/"core-group-child";self.root.mkdir(parents=True,exist_ok=False)
  self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.after_rows=after_rows;self.counts=dict(context["expected_counts"]);self.limits=dict(context["M"].LIMITS)
  self.collected=False;self.authorized=False;self.closed_write=False;self.receipt=None;self.pid=None
  self.controls=copy.deepcopy(context["feature"]["current_controls"])
  need(set(self.controls)=={"schema","manifest","source","core","source_unit"}and self.controls["schema"]=="r47.current47.core-control-binding.v1"
       and self.controls["source_unit"]==UNIT and {k:self.controls["manifest"][k]for k in("bytes","sha256")}==CURRENT_MANIFEST,"whole explicit current Core binding")
  self.manifest_raw=read(self.controls["manifest"]["path"],self.controls["manifest"]);self.manifest=parse(self.manifest_raw)
  need(self.manifest["source_unit"]==UNIT and self.manifest["resource"]==RESOURCE
       and self.manifest["physical_expected"]["functions"]==4470 and self.manifest["physical_expected"]["unit_function_instances"]==4498,"actual current source counts and unchanged total budget")
  self.current_inputs=current_asset_rows(self.manifest)
  self.controller_path=Path(__file__).absolute();self.controller_raw=read(self.controller_path)
  self.core_path=Path(self.controls["core"]["path"]);self.core_raw=core_source
  self.source_path=Path(self.controls["source"]["path"]);self.source_raw=source_program
  need(read(self.core_path,self.controls["core"])==core_source and read(self.source_path,self.controls["source"])==source_program,"entire current Core and SOURCE bytes")
  self.cg=source_cgroup();need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+UNIT),"exact original total180s/2GiB unit")
  self.memory_at_launch=source_memory(self.cg);self.parent_pid=os.getpid();self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.source_start_ns=source_start_ns;self.expected_semantic=pin(semantic);self.expected_core_physical=pin(context["feature"]["current_after"]["source82"][RP])
  need(self.expected_core_physical==pin(physical)==self.manifest["physical_runtime"],"complete actual current physical runtime for this gate")
  self.q=dict(schema="r47.e09.early-core-gate-inputs.v2",operation="fork_prepare_then_wait_actual_physical_gate",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),source=dict(path=str(self.source_path),**pin(source_program)),core=dict(path=str(self.core_path),**pin(core_source)),expected_semantic_runtime=self.expected_semantic,core_physical_runtime=self.expected_core_physical,current_physical_runtime=pin(physical),physical_all110=after_rows,expected_counts=self.counts,original14_limits=self.limits,all35_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_pid=self.parent_pid,parent_argv=self.original_argv,env=self.environment,outer_resource=RESOURCE,gate_context_fields=list(GATE_FIELDS),original_four_callables_unchanged=True,current_client_derived_callable_explicit=True,current_controls=self.controls,all_current_inputs=self.current_inputs,preparation_is_not_gate_authorization=True,source_monotonic_start_ns=source_start_ns)
  need(len(fixed)==35 and [len(after_rows[g])for g in("source82","client14","canonical_client14")]==[82,14,14],"entire original35 and physical110 inputs")
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.e09.early-core-fork-launch.v2",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,input=self.input_pin,stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),same_parent_cgroup=self.cg,owned_process_group="new child's pid; all its model descendants inherit",outer_resource=RESOURCE,no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb");self.reader,self.writer=os.pipe()
  os.set_inheritable(self.reader,False);os.set_inheritable(self.writer,False);sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns()
  try:self.pid=os.fork()
  except BaseException:
   os.close(self.reader);os.close(self.writer);self.so.close();self.se.close();raise
  if self.pid==0:
   try:
    os.close(self.writer);self.closed_write=True
    os.setpgid(0,0);os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
    self.child(work)
   except BaseException:
    traceback.print_exc();sys.stderr.flush()
   finally:os._exit(1)
  os.close(self.reader);self.reader=None
  try:
   need(self.pid>0,"one real early-Core child");os.setpgid(self.pid,self.pid)
   need(os.getpgid(self.pid)==self.pid and os.getpgrp()!=self.pid,"separate owned Core process group in unchanged cgroup")
   mark("early_core_preparation_child_started_no_gate_authority")
  except BaseException:
   self.cleanup();raise
 def child(self,work):
  started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;barrier_count=0
  R=dict(schema="r47.e09.early-core-child.v2",status="FAIL_CORE_PREPARATION_OR_ORIGINAL_MODELS",started_ns=started,pid=os.getpid(),ppid=os.getppid(),process_group=os.getpgrp(),input=self.input_pin,launch=self.launch_pin,outer_resource=RESOURCE,model_gate_authorized=False,original_four_callables_unchanged=True,current_client_derived_callable_explicit=True,compiler_executed=False,native_executed=False)
  def cancelled(signum,frame):
   signal.signal(signal.SIGTERM,signal.SIG_IGN)
   raise ParentCancelled("parent cancelled the owned Core process group")
  signal.signal(signal.SIGTERM,cancelled)
  def child_mark(name):
   now=time.monotonic_ns();row=dict(name=name,elapsed_ns=now-clock,source_elapsed_ns=now-self.source_start_ns,cpu_ns=time.process_time_ns()-cpu);phases.append(row)
   print(json.dumps(dict(core_group_phase=row),sort_keys=True),flush=True)
  def barrier():
   nonlocal barrier_count
   need(barrier_count==0,"exactly one original-model authorization boundary");barrier_count+=1
   need(os.getpgrp()==os.getpid()and os.getppid()==self.parent_pid,"owned child identity before barrier")
   ready=dict(schema="r47.e09.core-preparation-ready.v2",pid=os.getpid(),ppid=self.parent_pid,process_group=os.getpgrp(),input=self.input_pin,original_models_started=False,source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory=source_memory(self.cg))
   R["ready"]=self.put(self.root/"READY.json",ready);child_mark("original_core_preparation_complete_waiting_for_real_gate")
   descriptor=parse(read_pipe(self.reader));os.close(self.reader);self.reader=None
   need(type(descriptor)is dict and set(descriptor)=={"path","bytes","sha256"}and descriptor["path"]==str(self.root/"GATE_GRANTED.json"),"one complete grant descriptor at exact independent path")
   raw=self.read(descriptor["path"],descriptor);g=parse(raw)
   need(g["schema"]=="r47.e09.actual-physical-gate-grant.v2"and g["input"]==self.input_pin and g["launch"]==self.launch_pin,"complete current invocation grant")
   need(g["parent_pid"]==self.parent_pid==os.getppid()and g["child_pid"]==os.getpid()and g["child_process_group"]==os.getpgrp(),"exact parent/child grant identity")
   need(g["parent_cgroup"]==source_cgroup()==self.cg and g["outer_resource"]==RESOURCE and g["source"]==self.q["source"]and g["current_controls"]==self.controls and g["current_asset_manifest"]==pin(self.manifest_raw),"unchanged total cgroup and complete current SOURCE grant")
   need(g["counts"]==self.counts and g["all110"]==self.after_rows and g["gate_context_fields"]==list(GATE_FIELDS),"exact actual physical110, counts and all seven fields")
   proof=unpack_gate(self.read,g["physical_gate_proof"]);s=proof["physical"]
   need(s["counts"]==self.counts and s["original_limits"]==self.limits and len(s["unit_comparisons"])==64 and s["all64_original14"]is True and s["original_native_ssa_limit"]==2047 and s["all_declared_names_unique"]is True and s["all_CFGs_reachable"]is True and s["physical_source_not_projected"]is True,"full physical gate proof before any original models")
   need(proof["original_SSA"]["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and proof["original_SSA"]["maximum_highest_slot"]<=2047 and proof["original_SSA"]["aggregate_functions"]==4470 and proof["original_SSA"]["unit_function_instances"]==4498,"complete SSA proof grant")
   need(proof["full_declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and proof["full_CFG"]["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and proof["full_CFG"]["aggregate_functions"]==4470 and proof["full_CFG"]["unit_function_instances"]==4498,"complete declaration/CFG proof grant")
   need(g["parent_gate_returned"]is True and g["all_seven_context_outputs_retained_in_parent"]is True,"grant is issued after actual original parent gate return")
   R.update(model_gate_authorized=True,gate=descriptor,gate_source_elapsed_ns=g["source_elapsed_ns"],barrier_source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory_after_gate=source_memory(self.cg))
   child_mark("actual_physical_gate_verified_original_models_authorized")
   return dict(g["counts"])
  try:
   R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(self.cg)
   need(os.getppid()==self.parent_pid and os.getpgrp()==os.getpid()and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"whole forked Core environment and resource identity")
   need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"complete four executable/invocation input identities")
   result=work(child_mark,barrier)
   need(barrier_count==1 and R["model_gate_authorized"]is True,"all original models passed one actual physical gate barrier")
   need(type(result)is dict and set(result)=={"core_result","projection","semantic_runtime"}and result["semantic_runtime"]==self.expected_semantic,"complete early-Core return envelope")
   core=result["core_result"];need(type(core)is dict and set(core)==set(RESULT_KEYS),"all original Core result fields")
   need(core["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"and core["all_original_populations_retained"]is True and core["all_original_population_results_compared"]is True and core["all_verifier_callables_original"]is False and core["original_owner_adjoint_getter_graph_callables_unchanged"]is True and core["owner_function_rows"]==147 and core["owner_helper_rows"]==14 and core["current_function_count"]==4470,"complete current original-population model contract")
   need(core["physical_runtime"]==self.expected_core_physical and core["exact32_projected_runtime"]==self.expected_semantic,"both complete model runtime identities")
   result_pin=self.put(self.root/"RESULT.json",result)
   for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 complete original inputs unchanged in Core child")
   need(self.read(self.controls["manifest"]["path"],self.controls["manifest"])==self.manifest_raw,"whole current input manifest unchanged in child")
   for path,row in sorted(self.current_inputs.items()):self.read(path,row)
   R.update(all_current_inputs_unchanged=True,current_controls=self.controls,current_asset_manifest=pin(self.manifest_raw))
   need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire control inputs unchanged after all models")
   R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(self.cg)
   need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original total cgroup throughout")
   R.update(status="PASS_CORE_PREPARATION_REAL_GATE_AND_FIVE_ORIGINAL_GROUPS",result=result_pin,all_original_results_written=True);exit_code=0
  except BaseException as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  finally:
   if self.reader is not None:os.close(self.reader);self.reader=None
  R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code,barrier_calls=barrier_count,phases=phases)
  try:
   actual=self.put(self.root/"ACTUAL.json",R);print(json.dumps(dict(status=R["status"],actual=actual),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
  except BaseException:traceback.print_exc();sys.stderr.flush();exit_code=1
  os._exit(exit_code)
 def close_writer(self):
  if not self.closed_write:os.close(self.writer);self.closed_write=True
 def authorize(self,shape,physical_context,proof):
  need(not self.authorized and not self.closed_write and not self.collected,"one parent authorization after the original gate")
  value=gate_values(shape,physical_context,self.counts,self.limits)
  need(proof["decoded"]==pin(enc(value)),"exact whole original physical gate proof before grant")
  need(source_cgroup()==self.cg and os.getpid()==self.parent_pid,"original parent authority and same cgroup")
  grant=dict(schema="r47.e09.actual-physical-gate-grant.v2",input=self.input_pin,launch=self.launch_pin,source=self.q["source"],current_controls=self.controls,current_asset_manifest=pin(self.manifest_raw),parent_pid=self.parent_pid,child_pid=self.pid,child_process_group=self.pid,parent_cgroup=self.cg,outer_resource=RESOURCE,all110=self.after_rows,counts=self.counts,gate_context_fields=list(GATE_FIELDS),all_seven_context_outputs_retained_in_parent=True,parent_gate_returned=True,physical_gate_proof=proof,source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory=source_memory(self.cg))
  self.grant_raw=enc(grant);self.grant=self.put(self.root/"GATE_GRANTED.json",self.grant_raw)
  try:write_pipe(self.writer,enc(self.grant))
  finally:self.close_writer()
  self.authorized=True
  return self.grant
 def group_members(self):
  rows=[]
  ids=(Path("/sys/fs/cgroup")/self.cg["path"].lstrip("/")/"cgroup.procs").read_text().splitlines()
  need(all(v.isdecimal()for v in ids)and len(ids)==len(set(ids)),"actual distinct processes in this original SOURCE cgroup")
  for name in ids:
   p=Path("/proc")/name
   try:
    raw=(p/"stat").read_text();end=raw.rfind(") ");need(end>=0,"complete process stat");fields=raw[end+2:].split()
    if int(fields[2])==self.pid:rows.append(dict(pid=int(p.name),state=fields[0],ppid=int(fields[1]),process_group=int(fields[2]),stat=raw))
   except(FileNotFoundError,ProcessLookupError):continue
  return sorted(rows,key=lambda r:r["pid"])
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  self.close_writer();terminated=False
  if cancel:
   try:os.killpg(self.pid,signal.SIGTERM);terminated=True
   except ProcessLookupError:pass
  terminal=os.waitid(os.P_PID,self.pid,os.WEXITED|os.WNOWAIT)
  need(terminal.si_pid==self.pid,"own child exited but remains unreaped during group cleanup")
  members=self.group_members();descendants=[r for r in members if r["pid"]!=self.pid]
  killed_remaining=False
  if descendants:
   try:os.killpg(self.pid,signal.SIGKILL);killed_remaining=True
   except ProcessLookupError:pass
   stop=time.monotonic()+0.5
   while any(r["pid"]!=self.pid and r["state"]!="Z"for r in self.group_members())and time.monotonic()<stop:time.sleep(0.005)
  after=self.group_members();live=[r for r in after if r["pid"]!=self.pid and r["state"]!="Z"]
  pid,status,usage=os.wait4(self.pid,0);self.collected=True
  need(pid==self.pid,"exact full wait4 of the owned Core child")
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status),elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_owned_process_group=terminated,group_members_at_child_exit=members,descendants_at_child_exit=descendants,remaining_group_sigkill=killed_remaining,group_members_after_cleanup=after,live_descendants_after_cleanup=live,child_pid_retained_until_group_cleanup=True,direct_child_reaped=True,stdout=dict(path=str(self.root/"stdout.log"),**pin(self.read(self.root/"stdout.log"))),stderr=dict(path=str(self.root/"stderr.log"),**pin(self.read(self.root/"stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg,memory_at_launch=self.memory_at_launch,memory_at_collection=source_memory(self.cg))
  self.wait_pin=self.put(self.root/"WAIT4.json",self.wait_result)
  need(not live,"no active model descendants after owned group cleanup")
  if not cancel:need(not descendants,"normal completion must have collected both original model children itself")
  return self.wait_result
 def _complete_original(self):
  waited=self.wait()
  need(self.authorized and waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"complete authorized original Core exit0")
  actual_raw=self.read(self.root/"ACTUAL.json");a=parse(actual_raw)
  need(a["status"]=="PASS_CORE_PREPARATION_REAL_GATE_AND_FIVE_ORIGINAL_GROUPS"and a["exit_code"]==0 and a["pid"]==a["process_group"]==self.pid and a["ppid"]==self.parent_pid,"complete original Core terminal identity")
  need(a["input"]==self.input_pin and a["launch"]==self.launch_pin and a["initial_cgroup"]==a["final_cgroup"]==self.cg and a["outer_resource"]==RESOURCE,"complete unchanged child invocation")
  need(a["gate"]==self.grant and self.read(self.grant["path"],self.grant)==self.grant_raw and a["model_gate_authorized"]is True and a["barrier_calls"]==1,"exact once-only real parent gate authority")
  need(a["gate_source_elapsed_ns"]<=a["barrier_source_elapsed_ns"],"no original model start before actual gate")
  ready_raw=self.read(a["ready"]["path"],a["ready"]);ready=parse(ready_raw)
  need(ready["pid"]==ready["process_group"]==self.pid and ready["ppid"]==self.parent_pid and ready["input"]==self.input_pin and ready["original_models_started"]is False,"complete pre-model preparation receipt")
  need(a["original_four_callables_unchanged"]is True and a["current_client_derived_callable_explicit"]is True and a["all_original_results_written"]is True and a["all_current_inputs_unchanged"]is True and a["current_controls"]==self.controls and a["current_asset_manifest"]==pin(self.manifest_raw),"all five original populations and complete current inputs with explicit client adapter")
  printed=[parse(row)for row in self.read(self.root/"stdout.log").splitlines()]
  need(len(printed)==len(a["phases"])+1 and [r["core_group_phase"]for r in printed[:-1]]==a["phases"],"every original Core child phase and complete stdout")
  need(printed[-1]["status"]==a["status"]and self.read(printed[-1]["actual"]["path"],printed[-1]["actual"])==actual_raw and self.read(self.root/"stderr.log")==b"","complete original Core terminal and empty successful stderr")
  names=[r["name"]for r in a["phases"]]
  sequence=["original_core_preparation_complete_waiting_for_real_gate","actual_physical_gate_verified_original_models_authorized","original_graph40and4_child_started_same180s2GiB_cgroup","full_original_owner_callable_start","full_original_owner_callable_return","full_original_owner_population_executed","all_three_original_groups_complete_and_every_result_reverified","full_original_graph40_and4_executed"]
  need(all(names.count(n)==1 for n in sequence)and [names.index(n)for n in sequence]==sorted(names.index(n)for n in sequence),"original dynamic phases remain ordered after the real gate")
  raw=self.read(a["result"]["path"],a["result"]);result=parse(raw)
  need(type(result)is dict and set(result)=={"core_result","projection","semantic_runtime"}and result["semantic_runtime"]==self.expected_semantic,"entire Core return envelope")
  core=result["core_result"];need(type(core)is dict and set(core)==set(RESULT_KEYS),"entire original five-group result field set")
  need(core["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"and core["physical_runtime"]==self.expected_core_physical and core["exact32_projected_runtime"]==self.expected_semantic and core["owner_function_rows"]==147 and core["owner_helper_rows"]==14 and core["current_function_count"]==4470,"complete actual current Core endpoint and population")
  for k in("all_original_populations_retained","all_original_population_results_compared","original_owner_adjoint_getter_graph_callables_unchanged","legacy_e09_ordinary_body_and_source_relations_rechecked","all_current110_physical_bytes_bound","all4470_current_semantic_definitions_reconstructed","current_physical_and_model_endpoints_bound","complete_physical_SOURCE_gate_required"):need(core[k]is True,"complete current full-Core predicate "+k)
  need(core["all_verifier_callables_original"]is False,"derived current client callable never labeled byte-identical to the original")
  for k,n in(("original_owner_verifier","OWNER_MODEL.py"),("original_adjoint_verifier","ADJOINT_MODEL.py"),("original_getter_verifier","GETTER_SEMANTICS.py"),("original_client_verifier","CLIENT_SEMANTICS.py"),("original_graph_verifier","GRAPH_MODEL.original.py")):need(core[k]==pin(self.fixed[n]),"unchanged complete original verifier "+n)
  need(core["current_client_verifier"]=={k:self.manifest["client"]["model"][k]for k in("bytes","sha256")}
       and core["current_client_warning_fixture"]=={k:self.manifest["client"]["warning_fixture"][k]for k in("bytes","sha256")}
       and core["current_client_result_relation"]=={k:self.manifest["client"]["result_relation"][k]for k in("bytes","sha256")}
       and core["current_asset_manifest"]==pin(self.manifest_raw),"entire actual current client and relation controls")
  current_readback=parse(self.read(core["current_input_readback"]["path"],core["current_input_readback"]))
  need(current_readback["all_complete_current_assets_unchanged"]is True
       and current_readback["manifest"]==self.controls["manifest"]
       and current_readback["complete_current_control_binding"]==self.controls
       and current_readback["assets"]==[self.current_inputs[p]for p in sorted(self.current_inputs)],"every complete current input checked inside the actual model child")
  need(core["adjoint"]["total_controls"]==1115 and core["adjoint"]["legacy_complete_trace_matches"]==745 and core["integer_getter"]["total_states"]==4640 and core["integer_getter"]["mutations"]==3 and core["graph_lifecycle"]["comparisons"]==40 and core["graph_lifecycle"]["mutants"]==4,"all original complete populations")
  need(core["integer_getter"]["current_states"]==4640 and core["integer_getter"]["current_mutations"]==3
       and core["integer_getter"]["current_helper_bounded_contract_explicit"]is True
        and core["integer_getter"]["current_copy54_bounded_states"]==2640
        and core["integer_getter"]["current_copy54_guard_rejections"]==15
        and core["integer_getter"]["current_checked_intrinsic_rejections"]==5
        and core["integer_getter"]["whole_getter_readonly_claimed"]is False
       and core["integer_getter"]["current_contract_controller"]=={'bytes': 55543, 'sha256': 'ea1ac61cc43275f4e2380ff13ab3b1fd6bdc9af0f293597afb7fa837a72d2016'}
       and core["integer_getter"]["current_derived_verifier"]=={'bytes': 3219, 'sha256': '7041e448e70922055981fc4507dc8845319bf95730435c890ab26571cd662cf1'},
       "complete additional current getter population and exact bounded-contract controllers")
  for g in("client14","canonical_client14"):need(core["client_diagnostics"]["counts"][g]["original_cases"]==160 and core["client_diagnostics"]["counts"][g]["original_backward_calls"]==480,"complete original client population")
  artifacts=[]
  def check(value):
   if type(value)is dict:
    if {"path","bytes","sha256"}<=set(value):
     body=self.read(value["path"],value);artifacts.append(dict(path=value["path"],**pin(body)))
    for v in value.values():check(v)
   elif type(value)is list:
    for v in value:check(v)
  check(result)
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 original semantic inputs unchanged at parent collection")
  need(self.read(self.controls["manifest"]["path"],self.controls["manifest"])==self.manifest_raw,"whole current manifest unchanged at parent collection")
  for path,row in sorted(self.current_inputs.items()):self.read(path,row)
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"complete four input identities at collection")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=a["result"],ready=a["ready"],gate=self.grant,wait4=self.wait_pin,input=self.input_pin,launch=self.launch_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,all_seven_parent_gate_fields_preserved=True,no_original_models_before_actual_gate=True,all_model_children_collected=True)
  return core,result["projection"]
 def collection_plan(self):
  actual_raw=self.read(self.root/"ACTUAL.json");a=parse(actual_raw)
  printed=[parse(row)for row in self.read(self.root/"stdout.log").splitlines()]
  need(printed and type(printed[-1])is dict and "actual"in printed[-1],"whole original child terminal for read planning")
  result_raw=self.read(a["result"]["path"],a["result"]);result=parse(result_raw)
  need(set(result)=={"core_result","projection","semantic_runtime"}and set(result["core_result"])==set(RESULT_KEYS),"complete current collection result schema")
  prefix=[(self.root/"ACTUAL.json",),(self.grant["path"],self.grant),(a["ready"]["path"],a["ready"]),(self.root/"stdout.log",),(printed[-1]["actual"]["path"],printed[-1]["actual"]),(self.root/"stderr.log",),(a["result"]["path"],a["result"])]
  core=result["core_result"];extra=core["current_input_readback"]
  getter_proof=core["integer_getter"]["current_relation"]
  need(type(getter_proof)is dict and set(getter_proof)=={"compressed","decoded"},"whole additional current getter proof descriptor")
  getter_row=getter_proof["compressed"];three_artifacts=core["three_group_execution"]["complete_result_artifacts"]
  need(type(getter_row)is dict and set(getter_row)=={"path","bytes","sha256"}
       and three_artifacts and three_artifacts[-1]==getter_row and three_artifacts.count(getter_row)==1,
       "current getter proof appended after every original three-group artifact")
  getter_artifact_path=("core_result","three_group_execution","complete_result_artifacts",len(three_artifacts)-1)
  additions={("core_result","current_input_readback"),("core_result","owner","current_to_e09_relation"),
             ("core_result","owner","prior_e09_source_spec_relation"),("core_result","owner","prior_e09_effective_spec"),
             ("core_result","integer_getter","current_relation"),getter_artifact_path}
  visited=set()
  def collect(value,path=(),base=False):
   rows=[]
   if path in additions:
    visited.add(path)
    if base:return rows
   if type(value)is dict:
    if {"path","bytes","sha256"}<=set(value):rows.append((value["path"],value))
    for key,v in value.items():rows.extend(collect(v,path+(key,),base))
   elif type(value)is list:
    for index,v in enumerate(value):rows.extend(collect(v,path+(index,),base))
   return rows
  original_jobs=prefix+collect(result,base=True)
  original_jobs.extend((self.fixed_root/n,pin(b))for n,b in self.fixed.items())
  controls=[(self.controller_path,),(self.core_path,),(self.source_path,),(self.input_pin["path"],self.input_pin)]
  original_jobs.extend(controls)
  need(len(self.fixed)==35 and len(original_jobs)==77 and visited==additions,"every original35 input and original77 result/control role retained")
  jobs=prefix+[(extra["path"],extra)]+collect(result)
  jobs.extend((self.fixed_root/n,pin(b))for n,b in self.fixed.items())
  jobs.append((self.controls["manifest"]["path"],self.controls["manifest"]))
  jobs.extend((path,row)for path,row in sorted(self.current_inputs.items()))
  jobs.extend(controls)
  need(len(jobs)==85+len(self.current_inputs),"exact original77 plus four prior outputs, two current getter roles, one explicit relation readback, manifest and every current asset")
  return jobs,original_jobs
 def complete(self):
  need(self.receipt is None,"one complete Core collection")
  waited=self.wait()
  need(self.authorized and waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"complete authorized original Core exit0")
  jobs,original_jobs=self.collection_plan();original_read=self.read
  with OrderedCollectionReads(original_read,jobs,original_jobs)as reads:
   try:
    self.read=reads.read
    result=self._complete_original()
   finally:self.read=original_read
  self.receipt["ordered_collection_readback"]=self.put(self.root/"COLLECTION_READBACK.json",reads.report())
  return result
 def cleanup(self):
  self.close_writer()
  if not self.collected:self.wait(cancel=True)

# New physical identity; the complete original Core task above remains verbatim.
CURRENT4483_TASK_UNIT = "heptatorch-current4483-source-7d8a-v6.service"
CURRENT4483_TASK_MANIFEST = {"bytes":5058,"sha256":"c58782469bd4b4aa2d6288a22bdb365af9adc627d697b6f0210d78ed26012309"}
CURRENT4483_TASK_CORE = {"bytes":220347,"sha256":"bb69a7a2f4b2f8603ba71c4a692bbecc8097a3c350a0d400f2fd69170a49a3ab"}
CURRENT4483_REFERENCE_CORE = {"bytes":137873,"sha256":"7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2"}
CURRENT4483_REFERENCE_SOURCE = {"bytes":58191,"sha256":"8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223"}
CURRENT4483_GETTER = {"bytes":81671,"sha256":"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0"}
CURRENT4483_RESULT_KEYS = tuple("exact35_projected_runtime" if key=="exact32_projected_runtime" else "all4483_current_semantic_definitions_reconstructed" if key=="all4470_current_semantic_definitions_reconstructed" else key for key in RESULT_KEYS)

def current4483_task_assets(feature,controls,manifest,read):
 reference=copy.deepcopy(feature["current_reference_controls"])
 need(type(reference)is dict and set(reference)=={"schema","manifest","source","core","source_unit"}
      and reference["schema"]=="r47.current47.core-control-binding.v1"
      and reference["source_unit"]==UNIT and ident(reference["manifest"])==CURRENT_MANIFEST,
      "complete original147 reference control identity")
 need(ident(reference["source"])==CURRENT4483_REFERENCE_SOURCE
      and ident(reference["core"])==CURRENT4483_REFERENCE_CORE,
      "entire original SOURCE/Core reference bodies remain explicitly distinguished")
 reference_raw=read(reference["manifest"]["path"],reference["manifest"]);original=parse(reference_raw)
 need(original["schema"]=="r54.c8fd.five-group-fixed-assets.v1"
      and original["resource"]==RESOURCE and original["source_unit"]==UNIT
      and original["preparation_state"]=="PREPARED_INPUTS_ONLY"and original["full_SOURCE_admission"]is None,
      "whole original147 fixed inputs cannot grant new SOURCE authority")
 need(manifest["schema"]=="heptatorch.current4483.five-original-groups-fixed-inputs.v1"
      and manifest["reference_manifest"]==CURRENT_MANIFEST
      and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY"
      and manifest["full_SOURCE_admission"]is None and manifest["Core_gate_grant_issued"]is False
      and manifest["native_qualification"]is None and manifest["full_pytorch_rewrite_complete"]is False,
      "the new fixed manifest is input preparation only")
 need(ident(controls["core"])==CURRENT4483_TASK_CORE,
      "one complete current4483 five-group callable")
 original_rows=current_asset_rows(original);fresh_rows=current_asset_rows(manifest)
 need(len(original_rows)==53 and len(fresh_rows)==16 and not(set(original_rows)&set(fresh_rows)),
      "all53 original asset identities and16 separate complete new identities")
 rows=dict(original_rows);rows.update(fresh_rows)
 for row in(reference["manifest"],controls["manifest"]):
  need(type(row["path"])is str and Path(row["path"]).is_absolute()
       and row["path"]not in rows,"each complete manifest has its own physical role")
  rows[row["path"]]=dict(path=row["path"],**ident(row))
 need(len(rows)==71,"all original53, new16 and both complete manifest roles")
 return reference,original,reference_raw,rows

def gate_values_current4483(shape,context,counts,limits):
 need(all(k in context for k in GATE_FIELDS),"all seven original physical context outputs exist")
 need(context["counts"]==shape["counts"]==counts and shape["original_limits"]==limits,"actual unchanged complete physical counts and14 limits")
 need(shape["all64_original14"]is True and shape["original_native_ssa_limit"]==2047 and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True,"every original physical predicate succeeded")
 need(shape["summary"]==context["summary"]and shape["unit_comparisons"]==context["unit_comparisons"]and len(context["units"])==len(context["unit_comparisons"])==64,"all seven outputs retained, including complete64 parsed units and comparisons")
 ssa=context["ssa"];cfg=context["cfg"]
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4483 and ssa["unit_function_instances"]==4513,"full original SSA population")
 need(context["declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4483 and cfg["unit_function_instances"]==4513,"full original declaration/CFG populations")
 return dict(physical=shape,original_SSA=ssa,full_declarations=context["declarations"],full_CFG=cfg)

class CoreGroupTaskCurrent4483:
 def __init__(self,work,context,semantic,physical,after_rows,fixed,root,out,read,put,mark,source_start_ns,core_source,source_program):
  self.root=Path(out)/"core-group-child";self.root.mkdir(parents=True,exist_ok=False)
  self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.after_rows=after_rows;self.counts=dict(context["expected_counts"]);self.limits=dict(context["M"].LIMITS)
  self.collected=False;self.authorized=False;self.closed_write=False;self.receipt=None;self.pid=None
  self.controls=copy.deepcopy(context["feature"]["current_controls"])
  need(set(self.controls)=={"schema","manifest","source","core","source_unit"}and self.controls["schema"]=="heptatorch.current4483.full-source.core-control-binding.v1"
       and self.controls["source_unit"]==CURRENT4483_TASK_UNIT and {k:self.controls["manifest"][k]for k in("bytes","sha256")}==CURRENT4483_TASK_MANIFEST,"whole explicit current Core binding")
  self.manifest_raw=read(self.controls["manifest"]["path"],self.controls["manifest"]);self.manifest=parse(self.manifest_raw)
  need(self.manifest["source_unit"]==CURRENT4483_TASK_UNIT and self.manifest["resource"]==RESOURCE
       and self.manifest["physical_expected"]["functions"]==4483 and self.manifest["physical_expected"]["unit_function_instances"]==4513,"actual current source counts and unchanged total budget")
  self.reference_controls,self.reference_manifest,self.reference_manifest_raw,self.current_inputs=current4483_task_assets(context["feature"],self.controls,self.manifest,read)
  self.controller_path=Path(__file__).absolute();self.controller_raw=read(self.controller_path)
  self.core_path=Path(self.controls["core"]["path"]);self.core_raw=core_source
  self.source_path=Path(self.controls["source"]["path"]);self.source_raw=source_program
  need(read(self.core_path,self.controls["core"])==core_source and read(self.source_path,self.controls["source"])==source_program,"entire current Core and SOURCE bytes")
  self.cg=source_cgroup();need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT4483_TASK_UNIT),"exact original total180s/2GiB unit")
  self.memory_at_launch=source_memory(self.cg);self.parent_pid=os.getpid();self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.source_start_ns=source_start_ns;self.expected_semantic=pin(semantic);self.expected_core_physical=pin(context["feature"]["current_after"]["source82"][RP])
  need(self.expected_core_physical==pin(physical)==self.manifest["physical_runtime"],"complete actual current physical runtime for this gate")
  self.q=dict(schema="heptatorch.current4483.early-core-gate-inputs.v1",operation="fork_prepare_then_wait_actual_physical_gate",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),source=dict(path=str(self.source_path),**pin(source_program)),core=dict(path=str(self.core_path),**pin(core_source)),expected_semantic_runtime=self.expected_semantic,core_physical_runtime=self.expected_core_physical,current_physical_runtime=pin(physical),physical_all110=after_rows,expected_counts=self.counts,original14_limits=self.limits,all35_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_pid=self.parent_pid,parent_argv=self.original_argv,env=self.environment,outer_resource=RESOURCE,gate_context_fields=list(GATE_FIELDS),original_four_callables_unchanged=True,current_client_derived_callable_explicit=True,current_controls=self.controls,reference_controls=self.reference_controls,reference_asset_manifest=pin(self.reference_manifest_raw),all_current_inputs=self.current_inputs,preparation_is_not_gate_authorization=True,source_monotonic_start_ns=source_start_ns)
  need(len(fixed)==35 and [len(after_rows[g])for g in("source82","client14","canonical_client14")]==[82,14,14],"entire original35 and physical110 inputs")
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="heptatorch.current4483.early-core-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,input=self.input_pin,stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),same_parent_cgroup=self.cg,owned_process_group="new child's pid; all its model descendants inherit",outer_resource=RESOURCE,no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb");self.reader,self.writer=os.pipe()
  os.set_inheritable(self.reader,False);os.set_inheritable(self.writer,False);sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns()
  try:self.pid=os.fork()
  except BaseException:
   os.close(self.reader);os.close(self.writer);self.so.close();self.se.close();raise
  if self.pid==0:
   try:
    os.close(self.writer);self.closed_write=True
    os.setpgid(0,0);os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
    self.child(work)
   except BaseException:
    traceback.print_exc();sys.stderr.flush()
   finally:os._exit(1)
  os.close(self.reader);self.reader=None
  try:
   need(self.pid>0,"one real early-Core child");os.setpgid(self.pid,self.pid)
   need(os.getpgid(self.pid)==self.pid and os.getpgrp()!=self.pid,"separate owned Core process group in unchanged cgroup")
   mark("early_core_preparation_child_started_no_gate_authority")
  except BaseException:
   self.cleanup();raise
 def child(self,work):
  started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;barrier_count=0
  R=dict(schema="heptatorch.current4483.early-core-child.v1",status="FAIL_CORE_PREPARATION_OR_ORIGINAL_MODELS",started_ns=started,pid=os.getpid(),ppid=os.getppid(),process_group=os.getpgrp(),input=self.input_pin,launch=self.launch_pin,outer_resource=RESOURCE,model_gate_authorized=False,original_four_callables_unchanged=True,current_client_derived_callable_explicit=True,compiler_executed=False,native_executed=False)
  def cancelled(signum,frame):
   signal.signal(signal.SIGTERM,signal.SIG_IGN)
   raise ParentCancelled("parent cancelled the owned Core process group")
  signal.signal(signal.SIGTERM,cancelled)
  def child_mark(name):
   now=time.monotonic_ns();row=dict(name=name,elapsed_ns=now-clock,source_elapsed_ns=now-self.source_start_ns,cpu_ns=time.process_time_ns()-cpu);phases.append(row)
   print(json.dumps(dict(core_group_phase=row),sort_keys=True),flush=True)
  def barrier():
   nonlocal barrier_count
   need(barrier_count==0,"exactly one original-model authorization boundary");barrier_count+=1
   need(os.getpgrp()==os.getpid()and os.getppid()==self.parent_pid,"owned child identity before barrier")
   ready=dict(schema="heptatorch.current4483.core-preparation-ready.v1",pid=os.getpid(),ppid=self.parent_pid,process_group=os.getpgrp(),input=self.input_pin,original_models_started=False,source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory=source_memory(self.cg))
   R["ready"]=self.put(self.root/"READY.json",ready);child_mark("original_core_preparation_complete_waiting_for_real_gate")
   descriptor=parse(read_pipe(self.reader));os.close(self.reader);self.reader=None
   need(type(descriptor)is dict and set(descriptor)=={"path","bytes","sha256"}and descriptor["path"]==str(self.root/"GATE_GRANTED.json"),"one complete grant descriptor at exact independent path")
   raw=self.read(descriptor["path"],descriptor);g=parse(raw)
   need(g["schema"]=="heptatorch.current4483.actual-physical-gate-grant.v1"and g["input"]==self.input_pin and g["launch"]==self.launch_pin,"complete current invocation grant")
   need(g["parent_pid"]==self.parent_pid==os.getppid()and g["child_pid"]==os.getpid()and g["child_process_group"]==os.getpgrp(),"exact parent/child grant identity")
   need(g["parent_cgroup"]==source_cgroup()==self.cg and g["outer_resource"]==RESOURCE and g["source"]==self.q["source"]and g["current_controls"]==self.controls and g["current_asset_manifest"]==pin(self.manifest_raw)and g["reference_controls"]==self.reference_controls and g["reference_asset_manifest"]==pin(self.reference_manifest_raw),"unchanged total cgroup and complete current SOURCE grant")
   need(g["counts"]==self.counts and g["all110"]==self.after_rows and g["gate_context_fields"]==list(GATE_FIELDS),"exact actual physical110, counts and all seven fields")
   proof=unpack_gate(self.read,g["physical_gate_proof"]);s=proof["physical"]
   need(s["counts"]==self.counts and s["original_limits"]==self.limits and len(s["unit_comparisons"])==64 and s["all64_original14"]is True and s["original_native_ssa_limit"]==2047 and s["all_declared_names_unique"]is True and s["all_CFGs_reachable"]is True and s["physical_source_not_projected"]is True,"full physical gate proof before any original models")
   need(proof["original_SSA"]["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and proof["original_SSA"]["maximum_highest_slot"]<=2047 and proof["original_SSA"]["aggregate_functions"]==4483 and proof["original_SSA"]["unit_function_instances"]==4513,"complete SSA proof grant")
   need(proof["full_declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and proof["full_CFG"]["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and proof["full_CFG"]["aggregate_functions"]==4483 and proof["full_CFG"]["unit_function_instances"]==4513,"complete declaration/CFG proof grant")
   need(g["parent_gate_returned"]is True and g["all_seven_context_outputs_retained_in_parent"]is True,"grant is issued after actual original parent gate return")
   R.update(model_gate_authorized=True,gate=descriptor,gate_source_elapsed_ns=g["source_elapsed_ns"],barrier_source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory_after_gate=source_memory(self.cg))
   child_mark("actual_physical_gate_verified_original_models_authorized")
   return dict(g["counts"])
  try:
   R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(self.cg)
   need(os.getppid()==self.parent_pid and os.getpgrp()==os.getpid()and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"whole forked Core environment and resource identity")
   need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"complete four executable/invocation input identities")
   result=work(child_mark,barrier)
   need(barrier_count==1 and R["model_gate_authorized"]is True,"all original models passed one actual physical gate barrier")
   need(type(result)is dict and set(result)=={"core_result","projection","semantic_runtime"}and result["semantic_runtime"]==self.expected_semantic,"complete early-Core return envelope")
   core=result["core_result"];need(type(core)is dict and set(core)==set(CURRENT4483_RESULT_KEYS),"all original Core result fields")
   need(core["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"and core["all_original_populations_retained"]is True and core["all_original_population_results_compared"]is True and core["all_verifier_callables_original"]is False and core["original_owner_adjoint_getter_graph_callables_unchanged"]is True and core["owner_function_rows"]==157 and core["owner_helper_rows"]==27 and core["current_function_count"]==4483,"complete current original-population model contract")
   need(core["physical_runtime"]==self.expected_core_physical and core["exact35_projected_runtime"]==self.expected_semantic,"both complete model runtime identities")
   result_pin=self.put(self.root/"RESULT.json",result)
   for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 complete original inputs unchanged in Core child")
   need(self.read(self.controls["manifest"]["path"],self.controls["manifest"])==self.manifest_raw,"whole current input manifest unchanged in child")
   for path,row in sorted(self.current_inputs.items()):self.read(path,row)
   R.update(all_current_inputs_unchanged=True,current_controls=self.controls,current_asset_manifest=pin(self.manifest_raw),reference_controls=self.reference_controls,reference_asset_manifest=pin(self.reference_manifest_raw))
   need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire control inputs unchanged after all models")
   R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(self.cg)
   need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original total cgroup throughout")
   R.update(status="PASS_CORE_PREPARATION_REAL_GATE_AND_FIVE_ORIGINAL_GROUPS",result=result_pin,all_original_results_written=True);exit_code=0
  except BaseException as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  finally:
   if self.reader is not None:os.close(self.reader);self.reader=None
  R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code,barrier_calls=barrier_count,phases=phases)
  try:
   actual=self.put(self.root/"ACTUAL.json",R);print(json.dumps(dict(status=R["status"],actual=actual),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
  except BaseException:traceback.print_exc();sys.stderr.flush();exit_code=1
  os._exit(exit_code)
 def close_writer(self):
  if not self.closed_write:os.close(self.writer);self.closed_write=True
 def authorize(self,shape,physical_context,proof):
  need(not self.authorized and not self.closed_write and not self.collected,"one parent authorization after the original gate")
  value=gate_values_current4483(shape,physical_context,self.counts,self.limits)
  need(proof["decoded"]==pin(enc(value)),"exact whole original physical gate proof before grant")
  need(source_cgroup()==self.cg and os.getpid()==self.parent_pid,"original parent authority and same cgroup")
  grant=dict(schema="heptatorch.current4483.actual-physical-gate-grant.v1",input=self.input_pin,launch=self.launch_pin,source=self.q["source"],current_controls=self.controls,current_asset_manifest=pin(self.manifest_raw),reference_controls=self.reference_controls,reference_asset_manifest=pin(self.reference_manifest_raw),parent_pid=self.parent_pid,child_pid=self.pid,child_process_group=self.pid,parent_cgroup=self.cg,outer_resource=RESOURCE,all110=self.after_rows,counts=self.counts,gate_context_fields=list(GATE_FIELDS),all_seven_context_outputs_retained_in_parent=True,parent_gate_returned=True,physical_gate_proof=proof,source_elapsed_ns=time.monotonic_ns()-self.source_start_ns,memory=source_memory(self.cg))
  self.grant_raw=enc(grant);self.grant=self.put(self.root/"GATE_GRANTED.json",self.grant_raw)
  try:write_pipe(self.writer,enc(self.grant))
  finally:self.close_writer()
  self.authorized=True
  return self.grant
 def group_members(self):
  rows=[]
  ids=(Path("/sys/fs/cgroup")/self.cg["path"].lstrip("/")/"cgroup.procs").read_text().splitlines()
  need(all(v.isdecimal()for v in ids)and len(ids)==len(set(ids)),"actual distinct processes in this original SOURCE cgroup")
  for name in ids:
   p=Path("/proc")/name
   try:
    raw=(p/"stat").read_text();end=raw.rfind(") ");need(end>=0,"complete process stat");fields=raw[end+2:].split()
    if int(fields[2])==self.pid:rows.append(dict(pid=int(p.name),state=fields[0],ppid=int(fields[1]),process_group=int(fields[2]),stat=raw))
   except(FileNotFoundError,ProcessLookupError):continue
  return sorted(rows,key=lambda r:r["pid"])
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  self.close_writer();terminated=False
  if cancel:
   try:os.killpg(self.pid,signal.SIGTERM);terminated=True
   except ProcessLookupError:pass
  terminal=os.waitid(os.P_PID,self.pid,os.WEXITED|os.WNOWAIT)
  need(terminal.si_pid==self.pid,"own child exited but remains unreaped during group cleanup")
  members=self.group_members();descendants=[r for r in members if r["pid"]!=self.pid]
  killed_remaining=False
  if descendants:
   try:os.killpg(self.pid,signal.SIGKILL);killed_remaining=True
   except ProcessLookupError:pass
   stop=time.monotonic()+0.5
   while any(r["pid"]!=self.pid and r["state"]!="Z"for r in self.group_members())and time.monotonic()<stop:time.sleep(0.005)
  after=self.group_members();live=[r for r in after if r["pid"]!=self.pid and r["state"]!="Z"]
  pid,status,usage=os.wait4(self.pid,0);self.collected=True
  need(pid==self.pid,"exact full wait4 of the owned Core child")
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status),elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_owned_process_group=terminated,group_members_at_child_exit=members,descendants_at_child_exit=descendants,remaining_group_sigkill=killed_remaining,group_members_after_cleanup=after,live_descendants_after_cleanup=live,child_pid_retained_until_group_cleanup=True,direct_child_reaped=True,stdout=dict(path=str(self.root/"stdout.log"),**pin(self.read(self.root/"stdout.log"))),stderr=dict(path=str(self.root/"stderr.log"),**pin(self.read(self.root/"stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg,memory_at_launch=self.memory_at_launch,memory_at_collection=source_memory(self.cg))
  self.wait_pin=self.put(self.root/"WAIT4.json",self.wait_result)
  need(not live,"no active model descendants after owned group cleanup")
  if not cancel:need(not descendants,"normal completion must have collected both original model children itself")
  return self.wait_result
 def _complete_original(self):
  waited=self.wait()
  need(self.authorized and waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"complete authorized original Core exit0")
  actual_raw=self.read(self.root/"ACTUAL.json");a=parse(actual_raw)
  need(a["status"]=="PASS_CORE_PREPARATION_REAL_GATE_AND_FIVE_ORIGINAL_GROUPS"and a["exit_code"]==0 and a["pid"]==a["process_group"]==self.pid and a["ppid"]==self.parent_pid,"complete original Core terminal identity")
  need(a["input"]==self.input_pin and a["launch"]==self.launch_pin and a["initial_cgroup"]==a["final_cgroup"]==self.cg and a["outer_resource"]==RESOURCE,"complete unchanged child invocation")
  need(a["gate"]==self.grant and self.read(self.grant["path"],self.grant)==self.grant_raw and a["model_gate_authorized"]is True and a["barrier_calls"]==1,"exact once-only real parent gate authority")
  need(a["gate_source_elapsed_ns"]<=a["barrier_source_elapsed_ns"],"no original model start before actual gate")
  ready_raw=self.read(a["ready"]["path"],a["ready"]);ready=parse(ready_raw)
  need(ready["pid"]==ready["process_group"]==self.pid and ready["ppid"]==self.parent_pid and ready["input"]==self.input_pin and ready["original_models_started"]is False,"complete pre-model preparation receipt")
  need(a["original_four_callables_unchanged"]is True and a["current_client_derived_callable_explicit"]is True and a["all_original_results_written"]is True and a["all_current_inputs_unchanged"]is True and a["current_controls"]==self.controls and a["current_asset_manifest"]==pin(self.manifest_raw)and a["reference_controls"]==self.reference_controls and a["reference_asset_manifest"]==pin(self.reference_manifest_raw),"all five original populations and complete current inputs with explicit client adapter")
  printed=[parse(row)for row in self.read(self.root/"stdout.log").splitlines()]
  need(len(printed)==len(a["phases"])+1 and [r["core_group_phase"]for r in printed[:-1]]==a["phases"],"every original Core child phase and complete stdout")
  need(printed[-1]["status"]==a["status"]and self.read(printed[-1]["actual"]["path"],printed[-1]["actual"])==actual_raw and self.read(self.root/"stderr.log")==b"","complete original Core terminal and empty successful stderr")
  names=[r["name"]for r in a["phases"]]
  sequence=["original_core_preparation_complete_waiting_for_real_gate","actual_physical_gate_verified_original_models_authorized","original_graph40and4_child_started_same180s2GiB_cgroup","full_original_owner_callable_start","full_original_owner_callable_return","full_original_owner_population_executed","all_three_original_groups_complete_and_every_result_reverified","full_original_graph40_and4_executed"]
  need(all(names.count(n)==1 for n in sequence)and [names.index(n)for n in sequence]==sorted(names.index(n)for n in sequence),"original dynamic phases remain ordered after the real gate")
  raw=self.read(a["result"]["path"],a["result"]);result=parse(raw)
  need(type(result)is dict and set(result)=={"core_result","projection","semantic_runtime"}and result["semantic_runtime"]==self.expected_semantic,"entire Core return envelope")
  core=result["core_result"];need(type(core)is dict and set(core)==set(CURRENT4483_RESULT_KEYS),"entire original five-group result field set")
  need(core["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"and core["physical_runtime"]==self.expected_core_physical and core["exact35_projected_runtime"]==self.expected_semantic and core["owner_function_rows"]==157 and core["owner_helper_rows"]==27 and core["current_function_count"]==4483,"complete actual current Core endpoint and population")
  for k in("all_original_populations_retained","all_original_population_results_compared","original_owner_adjoint_getter_graph_callables_unchanged","legacy_e09_ordinary_body_and_source_relations_rechecked","all_current110_physical_bytes_bound","all4483_current_semantic_definitions_reconstructed","current_physical_and_model_endpoints_bound","complete_physical_SOURCE_gate_required"):need(core[k]is True,"complete current full-Core predicate "+k)
  need(core["all_verifier_callables_original"]is False,"derived current client callable never labeled byte-identical to the original")
  for k,n in(("original_owner_verifier","OWNER_MODEL.py"),("original_adjoint_verifier","ADJOINT_MODEL.py"),("original_getter_verifier","GETTER_SEMANTICS.py"),("original_client_verifier","CLIENT_SEMANTICS.py"),("original_graph_verifier","GRAPH_MODEL.original.py")):need(core[k]==pin(self.fixed[n]),"unchanged complete original verifier "+n)
  need(core["current_client_verifier"]=={k:self.reference_manifest["client"]["model"][k]for k in("bytes","sha256")}
       and core["current_client_warning_fixture"]=={k:self.reference_manifest["client"]["warning_fixture"][k]for k in("bytes","sha256")}
       and core["current_client_result_relation"]=={k:self.reference_manifest["client"]["result_relation"][k]for k in("bytes","sha256")}
       and core["current_asset_manifest"]==pin(self.manifest_raw),"entire actual current client and relation controls")
  current_readback=parse(self.read(core["current_input_readback"]["path"],core["current_input_readback"]))
  need(current_readback["all_complete_current_assets_unchanged"]is True
       and current_readback["manifest"]==self.controls["manifest"]
       and current_readback["complete_current_control_binding"]==self.controls
       and current_readback["assets"]==[self.current_inputs[p]for p in sorted(self.current_inputs)],"every complete current input checked inside the actual model child")
  need(core["adjoint"]["total_controls"]==1115 and core["adjoint"]["legacy_complete_trace_matches"]==745 and core["integer_getter"]["total_states"]==4640 and core["integer_getter"]["mutations"]==3 and core["graph_lifecycle"]["comparisons"]==40 and core["graph_lifecycle"]["mutants"]==4,"all original complete populations")
  need(core["integer_getter"]["current_states"]==4640 and core["integer_getter"]["current_mutations"]==3
       and core["integer_getter"]["current_helper_bounded_contract_explicit"]is True
        and core["integer_getter"]["current_copy54_bounded_states"]==2640
        and core["integer_getter"]["current_copy54_guard_rejections"]==15
        and core["integer_getter"]["current_checked_intrinsic_rejections"]==5
        and core["integer_getter"]["whole_getter_readonly_claimed"]is False
       and core["integer_getter"]["current_contract_controller"]==CURRENT4483_GETTER
       and core["integer_getter"]["current_derived_verifier"]=={'bytes': 3219, 'sha256': '7041e448e70922055981fc4507dc8845319bf95730435c890ab26571cd662cf1'},
       "complete additional current getter population and exact bounded-contract controllers")
  for g in("client14","canonical_client14"):need(core["client_diagnostics"]["counts"][g]["original_cases"]==160 and core["client_diagnostics"]["counts"][g]["original_backward_calls"]==480,"complete original client population")
  artifacts=[]
  def check(value):
   if type(value)is dict:
    if {"path","bytes","sha256"}<=set(value):
     body=self.read(value["path"],value);artifacts.append(dict(path=value["path"],**pin(body)))
    for v in value.values():check(v)
   elif type(value)is list:
    for v in value:check(v)
  check(result)
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 original semantic inputs unchanged at parent collection")
  need(self.read(self.controls["manifest"]["path"],self.controls["manifest"])==self.manifest_raw,"whole current manifest unchanged at parent collection")
  for path,row in sorted(self.current_inputs.items()):self.read(path,row)
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.core_path)==self.core_raw and self.read(self.source_path)==self.source_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"complete four input identities at collection")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=a["result"],ready=a["ready"],gate=self.grant,wait4=self.wait_pin,input=self.input_pin,launch=self.launch_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,all_seven_parent_gate_fields_preserved=True,no_original_models_before_actual_gate=True,all_model_children_collected=True)
  return core,result["projection"]
 def collection_plan(self):
  actual_raw=self.read(self.root/"ACTUAL.json");a=parse(actual_raw)
  printed=[parse(row)for row in self.read(self.root/"stdout.log").splitlines()]
  need(printed and type(printed[-1])is dict and "actual"in printed[-1],"whole original child terminal for read planning")
  result_raw=self.read(a["result"]["path"],a["result"]);result=parse(result_raw)
  need(set(result)=={"core_result","projection","semantic_runtime"}and set(result["core_result"])==set(CURRENT4483_RESULT_KEYS),"complete current collection result schema")
  prefix=[(self.root/"ACTUAL.json",),(self.grant["path"],self.grant),(a["ready"]["path"],a["ready"]),(self.root/"stdout.log",),(printed[-1]["actual"]["path"],printed[-1]["actual"]),(self.root/"stderr.log",),(a["result"]["path"],a["result"])]
  core=result["core_result"];extra=core["current_input_readback"]
  getter_proof=core["integer_getter"]["current_relation"]
  need(type(getter_proof)is dict and set(getter_proof)=={"compressed","decoded"},"whole additional current getter proof descriptor")
  getter_row=getter_proof["compressed"];three_artifacts=core["three_group_execution"]["complete_result_artifacts"]
  need(type(getter_row)is dict and set(getter_row)=={"path","bytes","sha256"}
       and three_artifacts and three_artifacts[-1]==getter_row and three_artifacts.count(getter_row)==1,
       "current getter proof appended after every original three-group artifact")
  getter_artifact_path=("core_result","three_group_execution","complete_result_artifacts",len(three_artifacts)-1)
  additions={("core_result","current_input_readback"),("core_result","owner","current_to_e09_relation"),
             ("core_result","owner","prior_e09_source_spec_relation"),("core_result","owner","prior_e09_effective_spec"),
             ("core_result","integer_getter","current_relation"),getter_artifact_path}
  visited=set()
  def collect(value,path=(),base=False):
   rows=[]
   if path in additions:
    visited.add(path)
    if base:return rows
   if type(value)is dict:
    if {"path","bytes","sha256"}<=set(value):rows.append((value["path"],value))
    for key,v in value.items():rows.extend(collect(v,path+(key,),base))
   elif type(value)is list:
    for index,v in enumerate(value):rows.extend(collect(v,path+(index,),base))
   return rows
  original_jobs=prefix+collect(result,base=True)
  original_jobs.extend((self.fixed_root/n,pin(b))for n,b in self.fixed.items())
  controls=[(self.controller_path,),(self.core_path,),(self.source_path,),(self.input_pin["path"],self.input_pin)]
  original_jobs.extend(controls)
  need(len(self.fixed)==35 and len(original_jobs)==77 and visited==additions,"every original35 input and original77 result/control role retained")
  jobs=prefix+[(extra["path"],extra)]+collect(result)
  jobs.extend((self.fixed_root/n,pin(b))for n,b in self.fixed.items())
  jobs.append((self.controls["manifest"]["path"],self.controls["manifest"]))
  jobs.extend((path,row)for path,row in sorted(self.current_inputs.items()))
  jobs.extend(controls)
  need(len(jobs)==85+len(self.current_inputs),"exact original77 plus four prior outputs, two current getter roles, one explicit relation readback, manifest and every current asset")
  return jobs,original_jobs
 def complete(self):
  need(self.receipt is None,"one complete Core collection")
  waited=self.wait()
  need(self.authorized and waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"complete authorized original Core exit0")
  jobs,original_jobs=self.collection_plan();original_read=self.read
  with OrderedCollectionReads(original_read,jobs,original_jobs)as reads:
   try:
    self.read=reads.read
    result=self._complete_original()
   finally:self.read=original_read
  self.receipt["ordered_collection_readback"]=self.put(self.root/"COLLECTION_READBACK.json",reads.report())
  return result
 def cleanup(self):
  self.close_writer()
  if not self.collected:self.wait(cancel=True)
