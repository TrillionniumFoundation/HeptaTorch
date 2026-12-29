"""Two unchanged recorded bindings run before query models in their existing child."""
import contextlib,hashlib,io,json,os,time,traceback,types
from pathlib import Path
BINDING_PROGRAM={"bytes":9067,"sha256":"940ab7c98d63b2adf1356c849bdea3a9af4fa372f2d8a1f144f8bc887b328a76"}
VIEW_PROGRAM={"bytes":13089,"sha256":"022a3f2e02d38aecbf6ebe264dad2ad5d10dba9dc3817cc6cce80cf39ee4050a"}
BUDGET={"timeout_seconds":180,"memory_max_bytes":2147483648}
UNIT="heptatorch-r47-c188-source-owner-match-cache-39d4e389-v5-followupv2.service"
ARCHIVE_STDOUT={"compiler_executed":False,"files":70,"getter7_controls":1302,"getter7_mutations":8,"large_proofs_in_this_archive":False,"model_counts":{"helper_mutations":4,"negative_controls":130,"original_cases":4,"original_repeat_steps":8,"rollback_mutations":6,"rollback_states":32},"model_executed":False,"native_executed":False,"original_record_files":65,"source_gate_executed":False,"status":"PASS_SMALL_ORIGINAL_RECORD_ARCHIVE_ONLY"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(x):return{k:x[k]for k in("bytes","sha256")}
def groups(g):return{k:{n:pin(b)for n,b in rows.items()}for k,rows in g.items()}
def context_state(c):return dict(groups=groups(c["after"]),counts=dict(c["counts"]),limits=dict(c["M"].LIMITS))
def declaration(controller,model_code,input_raw,view_code,view_fixed,c,v,out):
 need(pin(model_code)==BINDING_PROGRAM and pin(view_code)==VIEW_PROGRAM,"two complete unchanged binding programs")
 return dict(schema="r47.f32-view.recorded-bindings-query-prelude.v1",source_controller=controller,
  original_binding=BINDING_PROGRAM,original_binding_inputs=pin(input_raw),original_view_component=VIEW_PROGRAM,
  view_inputs={n:pin(b)for n,b in view_fixed.items()},complete_original_corner=context_state(c),
  complete_view_before=groups(v["before"]),complete_view_after=groups(v["after"]),output_root=str(out),
  unit=UNIT,outer_resource=BUDGET,execution_order=["original_view_record_binding","original_FP8_getter_record_binding","all_original_query_models"],
  original_query_callable_and_result_fields_unchanged=True,no_new_fork=True,no_HIA_state_or_result_cache=True,
  original_readonly_postcheck=dict(timeout_seconds=90,cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=90))
def run(declared,model_code,input_raw,archive,c,VC,view_code,view_fixed,v,parent_parsed,out,read,put,parse,enc,cgroup):
 need(declared==declaration(declared["source_controller"],model_code,input_raw,view_code,view_fixed,c,v,out),"complete declared recorded-binding inputs")
 out=Path(out);start=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();cg=cgroup()
 need(cg["memory_max"].strip()=="2147483648"and UNIT in cg["path"],"same original total180s/2GiB cgroup")
 need(read(Path(VC.__file__),VIEW_PROGRAM)==view_code,"unchanged entire view record-binding module")
 before=context_state(c);so=io.StringIO();se=io.StringIO();view_result=None;binding_pin=None;error=None;times=[]
 try:
  with contextlib.redirect_stdout(so),contextlib.redirect_stderr(se):
   t=time.monotonic_ns();p=time.process_time_ns()
   view_result=VC.bind_model(view_fixed,v,parent_parsed,read,put,out)
   times.append(dict(name="original_view_record_binding",wall_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-p))
   V=types.ModuleType("_getw32_fp8_complete_source_model_binding");V.__file__=str(Path(archive).parent/"MODEL_BINDING_CHECK.py")
   need(read(Path(V.__file__),BINDING_PROGRAM)==model_code,"unchanged entire original record verifier")
   exec(compile(model_code,V.__file__,"exec"),V.__dict__);t=time.monotonic_ns();p=time.process_time_ns()
   binding=V.verify(parse(input_raw),archive,c["after"],c,out,read,put,parse,enc)
   need(binding["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and binding["original_models_replayed"]is False,"complete original binding result")
   binding_pin=put(out/"COMPLETED_ORIGINAL_MODEL_BINDING.json",binding)
   times.append(dict(name="original_FP8_getter_record_binding",wall_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-p))
  need(so.getvalue()==json.dumps(ARCHIVE_STDOUT,sort_keys=True)+"\n"and se.getvalue()=="","full original archive stdout and empty stderr")
  need(context_state(c)==before==declared["complete_original_corner"],"complete110/counters/limits unchanged by original record checks")
  need(groups(v["before"])==declared["complete_view_before"]and groups(v["after"])==declared["complete_view_after"],"whole view endpoints unchanged")
  need(cgroup()==cg,"same original cgroup throughout")
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  stdout=put(out/"recorded-binding-prelude.stdout.log",so.getvalue().encode());stderr=put(out/"recorded-binding-prelude.stderr.log",se.getvalue().encode())
  A=dict(schema="r47.f32-view.recorded-bindings-query-prelude-actual.v1",status="PASS_TWO_COMPLETE_RECORDED_BINDINGS_IN_EXISTING_QUERY_CHILD"if error is None else"FAIL_TWO_RECORDED_BINDINGS_IN_QUERY_CHILD",
   controller=dict(path=str(Path(__file__).absolute()),**pin(read(Path(__file__).absolute()))),declaration=declared,
   pid=os.getpid(),ppid=os.getppid(),started_ns=start,finished_ns=time.time_ns(),wall_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,
   phases=times,initial_cgroup=cg,final_cgroup=cgroup(),stdout=stdout,stderr=stderr,view_binding=view_result,original_binding=binding_pin,error=error,
   outer_resource=BUDGET,new_fork=False,HIA_model_reexecuted=False,native_executed=False,compiler_executed=False)
  ap=put(out/"RECORDED_BINDING_PRELUDE_ACTUAL.json",A)
 if error is not None:raise AssertionError("original recorded-binding prelude failed: "+error["type"]+": "+error["message"])
 return ap
def collect(declared,task,input_raw,out,read,put,parse):
 out=Path(out);path=out/"RECORDED_BINDING_PRELUDE_ACTUAL.json";raw=read(path);A=parse(raw)
 need(task.collected and task.receipt is not None and task.wait_result["exit_code"]==0,"complete successful query child first")
 need(A["status"]=="PASS_TWO_COMPLETE_RECORDED_BINDINGS_IN_EXISTING_QUERY_CHILD"and A["error"]is None,"both original record checks passed")
 need(A["declaration"]==declared and A["pid"]==task.pid and A["ppid"]==os.getpid(),"exact original query child and SOURCE parent")
 need(A["initial_cgroup"]==A["final_cgroup"]==task.cg and A["outer_resource"]==BUDGET,"one total180s/2GiB envelope")
 need(A["new_fork"]is False and A["HIA_model_reexecuted"]is False and A["native_executed"]is False and A["compiler_executed"]is False,"record-only prelude")
 need(read(A["controller"]["path"],A["controller"])==read(Path(__file__).absolute()),"entire actual prelude controller")
 need(read(A["stdout"]["path"],A["stdout"])==(json.dumps(ARCHIVE_STDOUT,sort_keys=True)+"\n").encode()and read(A["stderr"]["path"],A["stderr"])==b"","entire unchanged original record-check streams")
 need([r["name"]for r in A["phases"]]==["original_view_record_binding","original_FP8_getter_record_binding"],"both unchanged callables in declared order")
 qa=parse(read(task.receipt["actual"]["path"],task.receipt["actual"]))
 need(qa["started_ns"]<=A["started_ns"]<=A["finished_ns"]<=qa["finished_ns"],"prelude entirely inside original query child lifetime")
 model=parse(read(A["original_binding"]["path"],A["original_binding"]));view=parse(read(A["view_binding"]["path"],A["view_binding"]))
 need(model["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and model["original_models_replayed"]is False,"complete unchanged recorded model result")
 need(view["status"]=="PASS_RECORDED_COMPLETE_VIEW_MODEL_BOUND_TO_CURRENT_TWO_POSTIMAGES"and view["recorded_model_reexecuted_here"]is False,"complete unchanged recorded view result")
 Q=parse(input_raw);receipt=parse(read(model["readonly_recheck_receipt"]["path"],model["readonly_recheck_receipt"]))
 request=parse(read(receipt["request"]["path"],receipt["request"]))
 need(request["controller"]==Q["original_postcheck"]and request["timeout_seconds"]==90 and request["child_code_enforced_cpu_seconds"]==30 and request["child_code_enforced_address_space_bytes"]==2147483648 and request["child_code_enforced_alarm_seconds"]==90,"all original POST callable and resource bounds")
 need(request["source_cgroup_budget"]==BUDGET and request["models_replayed"]is False and request["HIA_executed"]is False,"same original POST scope")
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"]is True and receipt["stderr_EOF"]is True,"complete actual original POST terminal")
 sout=read(receipt["stdout"]["path"],receipt["stdout"]);need(read(receipt["stderr"]["path"],receipt["stderr"])==b"","entire original POST stderr")
 report=parse(read(model["readonly_recheck_report"]["path"],model["readonly_recheck_report"]));summary=parse(sout.splitlines()[-1])
 need(summary["status"]==report["status"]and summary["report"]==model["readonly_recheck_report"]and summary["counts"]==report["FP8_original_counts"]and summary["execution"]==report["execution"],"entire original POST stdout/report relation")
 artifacts={};seen=set()
 def collect_files(value):
  if type(value)is dict:
   if {"path","bytes","sha256"}<=set(value):
    p=value["path"];need(p not in artifacts or artifacts[p]==ident(value),"one whole artifact identity")
    if p not in seen:read(p,value);artifacts[p]=ident(value);seen.add(p)
   for child in value.values():collect_files(child)
  elif type(value)is list:
   for child in value:collect_files(child)
 collect_files(model);collect_files(view);collect_files(receipt);collect_files(request)
 proof=dict(schema="r47.f32-view.recorded-bindings-query-prelude-collection.v1",actual=dict(path=str(path),**pin(raw)),declaration=declared,
  query_child_actual=task.receipt["actual"],query_child_wait4=task.wait_pin,complete_original_binding=A["original_binding"],complete_view_binding=A["view_binding"],
  complete_POST_request=receipt["request"],complete_POST_receipt=model["readonly_recheck_receipt"],complete_POST_report=model["readonly_recheck_report"],
  complete_original_artifacts=artifacts,all_original_predicates_retained=True,all_original_postcheck_budgets_retained=True,single_original_source_budget=BUDGET,
  original_query_RESULT_and_phase_fields_unchanged=True,no_new_fork=True,source_qualification=None,native_qualification=None)
 pp=put(out/"COMPLETE_RECORDED_BINDING_SCHEDULE.json",proof)
 return model,A["original_binding"],A["view_binding"],pp
