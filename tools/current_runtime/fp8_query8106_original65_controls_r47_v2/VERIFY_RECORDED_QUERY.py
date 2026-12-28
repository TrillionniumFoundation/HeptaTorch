"""Bind full actual query-model records through the original structural predicates.
No HIA, fork, compiler or native process is invoked. Original source qualification
comes only from the fixed complete SOURCE actual receipt.
"""
import ast,copy,hashlib,json,types
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def verify_records(read,SC,I,H,context,J,JI,fixed,query_fixed,actual_source,registry,module,packed_read):
 P=Path(SC["proposal"]);C=Path(SC["source_controls"]);root=P/"query-group-child";out=P/"query-models"
 def register(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    e=dict(path=v["path"],**ident(v));need(e["path"]not in registry or registry[e["path"]]==e,"one complete immutable query record");registry[e["path"]]=e
   for x in v.values():register(x)
  elif type(v)is list:
   for x in v:register(x)
 receipt=json.loads(read(SC["query_group_receipt"]));register(receipt)
 result_raw=read(SC["query_models"]);result=json.loads(result_raw);register(result)
 packed_index={}
 def index(v):
  if type(v)is dict:
   if set(v)=={"compressed","decoded"}:
    p=v["compressed"]["path"];need(p not in packed_index or packed_index[p]==v,"single complete compressed query proof");packed_index[p]=v
   for x in v.values():index(x)
  elif type(v)is list:
   for x in v:index(x)
 index(result)
 def ro(path,expected=None):
  path=str(path)
  if expected is None:need(path in registry,"complete fixed query record descriptor "+path);expected=registry[path]
  e=dict(path=path,**ident(expected));register(e);return read(e)
 def same_put(path,value):
  path=Path(path);need(path.is_relative_to(P),"existing original query products only")
  raw=value if type(value)is bytes else enc(value);e=dict(path=str(path),**pin(raw))
  need(read(e)==raw,"complete original query product bytes "+str(path));register(e);return e
 def same_packed(path,value):
  p=str(path);need(p in packed_index,"original whole compressed query product")
  entry=packed_index[p];raw,_=packed_read(entry,False);need(raw==enc(value),"complete original query proof unchanged");return entry
 actual=json.loads(read(receipt["actual"]));wait=json.loads(read(receipt["wait4"]));launch=json.loads(read(receipt["launch"]))
 qraw=read(receipt["input"]);q=json.loads(qraw)
 for v in(actual,wait,launch,q):register(v)
 need(wait["status"]==wait["exit_code"]==actual["exit_code"]==0 and wait["pid"]==actual["pid"]and actual["ppid"]==actual_source["pid"],"actual SOURCE parent and query child")
 need(wait["both_streams_EOF"]is True and wait["cancelled_due_to_parent_failure"]is False and wait["terminated_by_parent"]is False,"complete original query terminal")
 need(actual["uid"]==actual["gid"]==1000 and all(type(actual[k])is int for k in("started_ns","finished_ns","elapsed_ns","cpu_ns"))and actual["finished_ns"]>=actual["started_ns"],"original account clocks and precision")
 cg=actual["initial_cgroup"]
 need(cg==actual["final_cgroup"]==wait["source_cgroup_at_launch"]==q["parent_cgroup"]==launch["same_parent_cgroup"],"full same-cgroup identity")
 need(cg["path"].endswith("/"+SC["source_expected"]["unit"])and cg["memory_max"].strip()=="2147483648"and cg["cpu_max"].split()[0]=="max","original180s total2GiB query resource group")
 for value in(actual["initial_memory"],actual["final_memory"],wait["memory_at_launch"],wait["memory_at_collection"],q["parent_memory"]):
  need(type(value["peak_bytes"])is int and 0<=value["current_bytes"]<=value["peak_bytes"]<=2147483648 and value["events"]["oom_kill"]==0,"original actual query memory peak and oom-kill check")
 need(q["outer_resource"]==actual["outer_resource"]==launch["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"same original total resource declaration")
 need(q["current_physical_runtime"]==pin(J["after"]["source82"][RP])and q["parent_runtime"]==pin(context["after"]["source82"][RP])and q["counts"]==SC["source_counts"],"actual query physical and complete parent source")
 need(q["physical_all110"]=={g:I[g]for g,_ in GROUPS},"all actual query110 exact physical compiler inputs")
 need(q["all163_original_inputs"]=={n:dict(path=str(C/"query_core"/n),**pin(b))for n,b in query_fixed.items()}and len(query_fixed)==163,"all original query input identities")
 need(q["original_callables_and_all_predicates_unchanged"]is True and q["no_model_result_reused"]is True,"original execution record scope")
 need(launch["operation"]=="os.fork"and launch["command"]==q["parent_argv"]==SC["source_expected"]["command"]and launch["cwd"]==SC["source_expected"]["cwd"]and launch["env"]==q["env"]and launch["stdin"]=="inherited_original_source_stdin"and launch["no_independent_deadline_or_memory_allowance"]is True,"whole actual controlled query fork declaration")
 need(launch["input"]==receipt["input"]and launch["controller"]==q["controller"]and launch["callable"]==q["callable"]and launch["stdout"]==wait["stdout"]["path"]and launch["stderr"]==wait["stderr"]["path"],"full original query launch fields")
 Task=module(read,dict(path=str(C/"QUERY_GROUP_TASK.py"),**pin(fixed["QUERY_GROUP_TASK.py"])),"_fp8_query_completed_task",pin(fixed["QUERY_GROUP_TASK.py"]))
 need(q["controller"]==dict(path=str(C/"QUERY_GROUP_TASK.py"),**pin(fixed["QUERY_GROUP_TASK.py"]))and q["callable"]==dict(name="replay_query_groups",source=Task.QUERY_FUNCTION,integration=Task.QUERY_INTEGRATION,original_query_control=Task.QUERY_CONTROL),"whole original query callable and controller")
 funcs=[n for n in ast.parse(fixed["FP8_QUERY_INTEGRATION.py"]).body if isinstance(n,ast.FunctionDef)and n.name=="replay_query_groups"];need(len(funcs)==1,"one frozen full query callable")
 f=funcs[0];whole=b"".join(fixed["FP8_QUERY_INTEGRATION.py"].splitlines(keepends=True)[f.lineno-1:f.end_lineno])
 need(pin(whole)==Task.QUERY_FUNCTION and pin(fixed["FP8_QUERY_INTEGRATION.py"])==Task.QUERY_INTEGRATION and pin(query_fixed["QUERY96_COMBINED_INTEGRATION.py"])==Task.QUERY_CONTROL,"complete callable and integration byte identities")
 task=Task.QueryGroupTask.__new__(Task.QueryGroupTask)
 task.root=root;task.read=ro;task.fixed=query_fixed;task.fixed_root=C/"query_core";task.collected=True;task.wait_result=wait;task.wait_pin=receipt["wait4"]
 task.controller_path=C/"QUERY_GROUP_TASK.py";task.controller_raw=fixed["QUERY_GROUP_TASK.py"];task.q=q;task.qraw=qraw;task.cg=cg;task.pid=actual["pid"];task.parent_pid=actual_source["pid"];task.input_pin=receipt["input"];task.launch_pin=receipt["launch"];task.receipt=None
 need(enc(task.complete())==result_raw and enc(task.receipt)==read(SC["query_group_receipt"]),"unmodified complete query collector and all original predicates")
 for key in("reference_all110_equal_independent_corner","physical_source_not_projected"):need(result[key]is True,"complete physical query predicate "+key)
 need(result["qualification_transferred"]is False and result["native_qualification"]is None,"no inherited native query qualification")
 original_g=query_fixed["GETW32_INTEGRATION.py"];record_g=read(SC["query_record_getw"]);inverse=json.loads(read(SC["query_record_getw_inverse"]))
 need(original_g==inverse["whole_before_utf8"].encode()and record_g==inverse["whole_after_utf8"].encode()and pin(original_g)==inverse["before"]and pin(record_g)==inverse["after"]and len(inverse["edits"])==1,"one complete recorded-seven execution substitution")
 x=original_g
 for e in inverse["edits"]:
  a=e["before"].encode();b=e["after"].encode();need(x.count(a)==1 and pin(x)==e["input"],"exact original seven execution block")
  x=x.replace(a,b,1);need(pin(x)==e["output"]and x.count(b)==1,"exact record-only block")
 need(x==record_g,"entire record-only seven module")
 for e in reversed(inverse["edits"]):x=x.replace(e["after"].encode(),e["before"].encode(),1)
 need(x==original_g,"entire original seven integration restored")
 G=module(read,SC["query_record_getw"],"_fp8_query_record_seven",SC["query_record_getw"])
 seven_binding=json.loads(read(result["outputs"]["seven"]));register(seven_binding)
 original7=seven_binding["original_complete_replay"];r7raw=read(original7["report"]);r7=json.loads(r7raw);register(r7)
 supplied=dict(seven=0,unroll=0,loop=0,directory=0)
 def recorded_seven_invocation(inputs,model,capture):
  need(model==query_fixed["GETW7_MODEL_REPLAY.py"],"entire actual original1302 controller")
  mq=json.loads(inputs);need(Path(mq["root"])==out/"seven-body-model","actual original seven output")
  same_put(out/"seven-body-model"/"MODEL.py",model);same_put(out/"seven-body-model"/"INPUTS.json",inputs)
  need(r7["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and r7["total_controls"]==1302 and r7["mutation_controls"]==8 and r7["resource_limits"]["outer_SOURCE_timeout_seconds"]==180 and r7["resource_limits"]["outer_SOURCE_memory_max_bytes"]==2147483648,"actual complete1302/8 record and original budget")
  for p,e in r7["all_inputs"].items():ro(p,e)
  printed=(json.dumps(dict(status=r7["status"],report=original7["report"],controls=r7.get("controls"),error=r7.get("error")),sort_keys=True)+"\n").encode()
  same_put(out/"SEVEN_MODEL_STDOUT.log",printed);capture.write(printed.decode());supplied["seven"]+=1;return 0
 G.recorded_seven_invocation=recorded_seven_invocation
 unroll=packed_read(result["outputs"]["unroll_model"],True)[1];loop=packed_read(result["outputs"]["loop_model"],True)[1];directory=packed_read(result["outputs"]["directory_model"],True)[1]
 def record_unroll(spec,vm):
  need(enc(spec)==enc(J["US"])and vm==query_fixed["SOURCE_MODEL.original.py"],"whole original202 spec and VM")
  supplied["unroll"]+=1;return copy.deepcopy(unroll)
 def record_loop(spec):
  need(enc(spec)==enc(J["LS"]),"whole original2304 spec");supplied["loop"]+=1;return copy.deepcopy(loop)
 def record_directory(spec,unroll_spec,vm):
  need(enc(spec)==enc(J["DS"])and enc(unroll_spec)==enc(J["US"])and vm==query_fixed["SOURCE_MODEL.original.py"],"whole original338 spec and VM")
  supplied["directory"]+=1;return copy.deepcopy(directory)
 CJ=dict(J);CJ["mods"]=dict(J["mods"]);CJ["mods"].update(UM=types.SimpleNamespace(verify=record_unroll),LV=types.SimpleNamespace(verify=record_loop),DM=types.SimpleNamespace(verify=record_directory))
 ctx=dict(context);ctx["G"]=G;phases=[]
 recomputed=JI.replay_query_groups(None,ctx,CJ,query_fixed,C/"query_core",out,ro,same_put,same_packed,phases.append)
 need(enc(recomputed)==result_raw and phases==[r["name"]for r in actual["phases"]]and supplied==dict(seven=1,unroll=1,loop=1,directory=1),"entire original query result and all static/post-model predicates")
 for n,b in query_fixed.items():need(ro(C/"query_core"/n,pin(b))==b,"all163 original bytes unchanged")
 return dict(status="PASS_COMPLETE_ACTUAL_QUERY_RECORDS_AND_ALL_ORIGINAL_POSTCONDITIONS",source_actual=SC["source_authority"],query_models=SC["query_models"],query_group_receipt=SC["query_group_receipt"],all_original_populations_fully_read=True,all_original_complete_result_postconditions_recomputed=True,all110_physical_model_and_compiler_rows_identical=True,all163_original_inputs_read=True,original_collector_complete_method_unchanged=True,original_query_full_callable_unchanged=True,record_only_seven=SC["query_record_getw"],record_only_seven_inverse=SC["query_record_getw_inverse"],HIA_executed=False,models_reexecuted=False,compiler_executed=False,native_executed=False)
