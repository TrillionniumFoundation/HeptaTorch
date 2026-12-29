"""Original physical gate in the existing query child; one unchanged SOURCE budget."""
import contextlib,hashlib,io,json,os,select,time,traceback
from pathlib import Path
PG_PROGRAM={"bytes":5099,"sha256":"d2f58e5f92ec2fa248e6eb27b08d8decd7422ac515f78f6d321ead5d1874d75f"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
UNIT="heptatorch-r47-c188-source-owner-match-cache-39d4e389-v5-followupv2.service"
BUDGET={"timeout_seconds":180,"memory_max_bytes":2147483648}
MUTATED=("units","summary","unit_comparisons","ssa","declarations","cfg","counts")
CONSUMED=("counts","ssa","declarations","cfg")
RP="tools/current_runtime/source/runtime.hepta"
BP="tools/current_runtime/build.py"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def canonical(v):
 with io.StringIO()as stream:
  stream.writelines(json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(v))
  stream.write("\n")
  return stream.getvalue().encode()
def groups(g):return{k:{n:pin(b)for n,b in rows.items()}for k,rows in g.items()}
def declaration(controller,program,context,fixed,candidate,counts,out):
 need(pin(program)==PG_PROGRAM and pin(context["parent"]["source82"][BP])==BUILDER,"entire original physical gate and builder")
 need(len(context["M"].LIMITS)==14,"all original14 limits")
 return dict(schema="r47.f32-view.original-physical-gate-in-query-child.v1",source_controller=controller,
  original_gate=PG_PROGRAM,original_builder=BUILDER,complete_physical110=groups(context["after"]),
  original_controls={n:pin(b)for n,b in fixed.items()},candidate_root=str(candidate),output_root=str(out),
  expected_counts=dict(counts),original_limits=dict(context["M"].LIMITS),all_gate_mutation_fields=list(MUTATED),
  parent_consumed_gate_fields=list(CONSUMED),complete_original_gate_return_preserved=True,
  unused_unit_objects_are_not_required_by_parent=True,execution_order=["original64_14_SSA_CFG","both_original_record_bindings","all_original_query_models"],
  one_existing_query_child=True,new_fork=False,unit=UNIT,outer_resource=BUDGET)
class Channel:
 def __init__(self,root,deadline_ns,read,put,parse,cgroup):
  self.root=Path(root)/"physical-gate-child";self.root.mkdir(parents=True,exist_ok=False)
  self.deadline_ns=deadline_ns;self.read=read;self.put=put;self.parse=parse;self.cgroup=cgroup
  self.rd,self.wr=os.pipe2(os.O_CLOEXEC);self.parent=os.getpid();self.collected=False;self.receipt=None
  self.cg=cgroup();need(self.cg["memory_max"].strip()=="2147483648"and UNIT in self.cg["path"],"one original SOURCE unit and total2GiB")
 def close(self):
  for n in("rd","wr"):
   fd=getattr(self,n,None)
   if fd is not None:
    try:os.close(fd)
    except OSError:pass
    setattr(self,n,None)
 def parent_started(self,task):
  need(os.getpid()==self.parent and task.parent_pid==self.parent and task.cg==self.cg,"exact original query child parent")
  if self.wr is not None:os.close(self.wr);self.wr=None
 def child_gate(self,declared,PG,program,context,fixed,candidate,counts,out):
  need(os.getpid()!=self.parent and os.getppid()==self.parent,"original fork child only")
  if self.rd is not None:os.close(self.rd);self.rd=None
  need(declared==declaration(declared["source_controller"],program,context,fixed,candidate,counts,out),"complete unchanged gate declaration")
  need(self.read(Path(PG.__file__),PG_PROGRAM)==program,"whole unchanged original gate module")
  before=dict(context);cg=self.cgroup();need(cg==self.cg,"same original cgroup before gate")
  started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();so=io.StringIO();se=io.StringIO()
  A=dict(schema="r47.f32-view.original-physical-gate-child-actual.v1",status="FAIL_ORIGINAL_PHYSICAL_GATE",
   declaration=declared,pid=os.getpid(),ppid=os.getppid(),started_ns=started,initial_cgroup=cg,
   controller=dict(path=str(Path(__file__).absolute()),**pin(self.read(Path(__file__).absolute()))),
   original_complete_callable="PG.physical_gate(context,fixed,candidate)",original_gate=PG_PROGRAM,new_fork=False,
   native_executed=False,compiler_executed=False,outer_resource=BUDGET)
  error=None
  try:
   with contextlib.redirect_stdout(so),contextlib.redirect_stderr(se):
    result=PG.physical_gate(context,fixed,Path(candidate))
   need(so.getvalue()==""and se.getvalue()=="","entire original silent physical-gate streams")
   need(set(context)==set(before)|set(MUTATED)and all(context[n]is before[n]for n in before if n not in MUTATED),"only original seven context assignments")
   need(groups(context["after"])==declared["complete_physical110"]and {n:pin(b)for n,b in fixed.items()}==declared["original_controls"],"all complete physical110 and original controls unchanged")
   need(context["counts"]==result["counts"]==declared["expected_counts"],"entire independently computed physical counts")
   need(result["original_limits"]==declared["original_limits"]and result["all64_original14"]is True and result["original_native_ssa_limit"]==2047 and result["all_declared_names_unique"]is True and result["all_CFGs_reachable"]is True,"all unchanged original physical predicates")
   need(result["unit_comparisons"]==context["unit_comparisons"]and result["summary"]==context["summary"]and len(context["units"])==64,"all original auxiliary gate results")
   units=[dict(entry=e,source=pin(b))for e,b,p in context["units"]]
   need([r["entry"]["name"]for r in units]==[r["owner"]for r in result["unit_comparisons"]],"complete ordered64 unit identities")
   payload=dict(schema="r47.f32-view.original-physical-gate-return.v1",complete_original_return=result,
    parent_updates={n:context[n]for n in CONSUMED},ordered64_unit_inputs=units,
    original_internal_mutations=list(MUTATED),parent_consumed_fields=list(CONSUMED),
    unused_internal_projection=dict(units="ordered64_unit_inputs; complete parsed-body predicates executed by original PG",summary="/complete_original_return/summary",unit_comparisons="/complete_original_return/unit_comparisons"),
    all_original_assertions_executed=True,all_input_bytes_unchanged=True)
   encoded=canonical(payload)
   need(canonical(self.parse(encoded))==encoded,"complete original gate result canonical JSON roundtrip")
   A["result"]=self.put(self.root/"RESULT.json",encoded);A["complete_result_serialization_roundtrip_exact"]=True
   # The existing query callable never consumes this child-only gate context again.
   # Its complete return and all consumed fields are already durably published.
   for name in MUTATED:
    if name in before:context[name]=before[name]
    else:context.pop(name,None)
   need(set(context)==set(before)and all(context[name]is before[name]for name in before),"child-only gate working context restored after complete durable result")
   A["gate_working_context_restored_before_query"]=True
   need(self.read(Path(PG.__file__),PG_PROGRAM)==program and self.cgroup()==cg,"whole gate module and original envelope unchanged")
   A["status"]="PASS_COMPLETE_ORIGINAL64_14_SSA_CFG"
  except BaseException as e:
   error=e;A["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  finally:
   A.update(finished_ns=time.time_ns(),wall_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,
    final_cgroup=self.cgroup(),stdout=self.put(self.root/"stdout.log",so.getvalue().encode()),
    stderr=self.put(self.root/"stderr.log",se.getvalue().encode()))
   try:
    actual=self.put(self.root/"ACTUAL.json",A)
    ready=dict(schema="r47.f32-view.physical-gate-ready.v1",actual=actual,pid=os.getpid(),ppid=os.getppid(),status=A["status"])
    packet=(json.dumps(ready,sort_keys=True,separators=(",",":"))+"\n").encode()
    need(len(packet)<=4096,"one bounded atomic readiness message")
    need(os.write(self.wr,packet)==len(packet),"complete exact gate readiness message")
   finally:
    if self.wr is not None:os.close(self.wr);self.wr=None
  if error is not None:raise error
 def collect_before_models(self,declared,task,context):
  need(os.getpid()==self.parent and not self.collected and self.wr is None and self.rd is not None,"one exact parent gate collection")
  packet=b""
  try:
   while True:
    remaining=(self.deadline_ns-time.monotonic_ns())/1_000_000_000
    need(remaining>0,"unchanged total SOURCE deadline")
    ready,_,_=select.select([self.rd],[],[],remaining);need(ready==[self.rd],"gate ready within original total SOURCE")
    part=os.read(self.rd,4097-len(packet))
    if not part:break
    packet+=part;need(len(packet)<=4096,"bounded whole gate readiness")
   need(packet.endswith(b"\n")and packet.count(b"\n")==1,"one complete readiness JSON record")
  finally:
   os.close(self.rd);self.rd=None
  msg=self.parse(packet);need(set(msg)=={"schema","actual","pid","ppid","status"}and msg["schema"]=="r47.f32-view.physical-gate-ready.v1","strict complete gate readiness fields")
  need(msg["pid"]==task.pid and msg["ppid"]==self.parent and msg["actual"]["path"]==str(self.root/"ACTUAL.json"),"exact existing query child and output")
  A=self.parse(self.read(msg["actual"]["path"],msg["actual"]))
  need(A["declaration"]==declared and A["pid"]==task.pid and A["ppid"]==self.parent and A["status"]==msg["status"],"entire original gate actual binding")
  need(A["status"]=="PASS_COMPLETE_ORIGINAL64_14_SSA_CFG"and "error"not in A and A["complete_result_serialization_roundtrip_exact"]is True,"complete unchanged original gate and exact result roundtrip before semantic models")
  need(A["initial_cgroup"]==A["final_cgroup"]==task.cg==self.cg and A["outer_resource"]==BUDGET and A["new_fork"]is False,"same original total180s/2GiB child")
  need(self.read(A["controller"]["path"],A["controller"])==self.read(Path(__file__).absolute()),"whole current gate scheduling control")
  need(self.read(A["stdout"]["path"],A["stdout"])==b""and self.read(A["stderr"]["path"],A["stderr"])==b"","complete original gate streams")
  need(A["result"]["path"]==str(self.root/"RESULT.json"),"one exact complete physical-gate result")
  result_raw=self.read(A["result"]["path"],A["result"]);payload=self.parse(result_raw)
  need(canonical(payload)==result_raw,"complete result canonical bytes retained in parent")
  need(set(payload["parent_updates"])==set(CONSUMED)and payload["original_internal_mutations"]==list(MUTATED)and payload["parent_consumed_fields"]==list(CONSUMED),"only declared original gate field projection")
  shape=payload["complete_original_return"];updates=payload["parent_updates"]
  need(shape["counts"]==updates["counts"]==declared["expected_counts"]and shape["original_limits"]==declared["original_limits"],"full original returned physical counts and limits")
  need(len(payload["ordered64_unit_inputs"])==64 and groups(context["after"])==declared["complete_physical110"],"complete unchanged parent physical inputs")
  need([(r["entry"]["name"],r["source"])for r in payload["ordered64_unit_inputs"]]==[(r["owner"],r["after"])for r in shape["unit_comparisons"]],"all original ordered64 full input/result identities")
  need(shape["all64_original14"]is True and shape["original_native_ssa_limit"]==2047 and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True,"all original gate flags fully collected")
  need(payload["all_original_assertions_executed"]is True and payload["all_input_bytes_unchanged"]is True,"no reduced original gate")
  context.update(updates)
  proof=dict(schema="r47.f32-view.original-physical-gate-parent-collection.v1",actual=msg["actual"],result=A["result"],
   complete_ready_utf8=packet.decode(),declaration=declared,child_pid=task.pid,parent_pid=self.parent,
   collected_ns=time.time_ns(),source_original_shared_budget=BUDGET,all_original_gate_return_fields_preserved=True,
   parent_exact_field_projection=list(CONSUMED),all_original_seven_context_assignments_checked=True,
   complete_result_serialization_roundtrip_exact=True,all_ordered64_identity_rows_checked=True,
   original_gate_before_any_five_group_execution=True,no_new_fork=True,query_terminal_still_required=True,
   SOURCE_qualification=None,native_qualification=None)
  self.receipt=self.put(self.root/"PARENT_COLLECTION.json",proof);self.collected=True
  return shape,self.receipt
 def bind_final_query_terminal(self,task,read):
  need(self.collected and self.receipt is not None and task.collected and task.receipt is not None and task.wait_result["exit_code"]==0,"whole physical gate and original query child terminal")
  A=self.parse(read(self.root/"ACTUAL.json"));Q=self.parse(read(task.receipt["actual"]["path"],task.receipt["actual"]))
  need(A["pid"]==Q["pid"]==task.pid and A["ppid"]==Q["ppid"]==self.parent,"same exact gate/query child")
  need(Q["started_ns"]<=A["started_ns"]<=A["finished_ns"]<=Q["finished_ns"],"gate completely inside original query child")
  return dict(physical_gate_collection=self.receipt,query_child_actual=task.receipt["actual"],query_child_wait4=task.wait_pin,same_original_query_child=True,total180s2GiB_unchanged=True)
