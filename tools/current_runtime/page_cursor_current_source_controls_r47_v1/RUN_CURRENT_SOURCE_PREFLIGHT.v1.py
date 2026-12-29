"""SOURCE wiring and post-model input controls; no model or physical gate execution."""
import ast,concurrent.futures,copy,hashlib,json,resource,signal,sys,threading,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
q=json.loads(sys.stdin.buffer.read());oldrow=q["files"]["original_source"]
old=Path(oldrow["path"]).read_bytes();need(pin(old)==ident(oldrow),"entire original source bootstrap")
S=types.ModuleType("_original_source_preflight_io");S.__file__=oldrow["path"];exec(compile(old,S.__file__,"exec"),S.__dict__)
controller=S.read(q["controller"]["path"],q["controller"]);need(controller==S.read(__file__),"complete actual preflight controller")
raws={n:S.read(r["path"],r)for n,r in q["files"].items()}
out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"new preflight output");out.mkdir(parents=True)
started=time.monotonic_ns();cpu=time.process_time_ns();checks=[];negative=[]
def reject(name,fn,expected=(AssertionError,)):
 try:fn()
 except BaseException as e:
  need(isinstance(e,expected),"expected controlled rejection "+name+": "+type(e).__name__)
  row=dict(name=name,rejected=True,type=type(e).__name__,message=str(e));negative.append(row);return row
 raise AssertionError("missing rejection "+name)
def whole_inverse(name,before,after,value):
 need(value["before"]["whole_utf8"].encode()==before and ident(value["before"])==pin(before)
      and value["after"]["whole_utf8"].encode()==after and ident(value["after"])==pin(after),"whole endpoints "+name)
 v=before
 for e in value["edits"]:
  a,b=e["before"].encode(),e["after"].encode()
  need(pin(v)==e["whole_before"]and v.count(a)==1 and v.find(a)==e["offset"],"whole forward position "+name)
  v=v.replace(a,b);need(pin(v)==e["whole_after"],"whole forward bytes "+name)
 need(v==after,"entire forward "+name)
 for e in reversed(value["edits"]):
  a,b=e["before"].encode(),e["after"].encode();need(v[e["offset"]:e["offset"]+len(b)]==b,"whole reverse position "+name)
  v=v[:e["offset"]]+a+v[e["offset"]+len(b):]
 need(v==before,"entire reverse "+name)
 return dict(name=name,before=pin(before),after=pin(after),edits=len(value["edits"]),whole_forward_and_reverse=True)
def module(name,key):
 raw=raws[key];ast.parse(raw);m=types.ModuleType(name);m.__file__=q["files"][key]["path"];sys.modules[name]=m
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
R=dict(schema="r47.current47.source-parent-preflight.v1",status="STARTING",
 original_models_executed=False,physical_gate_executed=False,compiler_executed=False,native_executed=False,
 synthetic_controls_are_not_source_qualification=True,full_SOURCE_admission=None)
try:
 for name,raw in raws.items():
  if name.endswith("_source")or name in("support","helper","runner"):
   ast.parse(raw,filename=name);compile(raw,name,"exec")
 original=ast.parse(old);current=ast.parse(raws["current_source"])
 def top_nodes(tree):
  return [n for n in tree.body if not(isinstance(n,ast.Expr)and isinstance(n.value,ast.Constant)and isinstance(n.value.value,str))and not(isinstance(n,ast.FunctionDef)and n.name=="main")and not isinstance(n,ast.If)]
 need([ast.dump(n,include_attributes=False)for n in top_nodes(original)]==[ast.dump(n,include_attributes=False)for n in top_nodes(current)],"all original top-level definitions imports and constants unchanged")
 original_defs={n.name:n for n in original.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 current_defs={n.name:n for n in current.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(set(original_defs)==set(current_defs),"all original top-level function and class names")
 unchanged=[]
 for name,node in original_defs.items():
  if name=="main":continue
  a=ast.get_source_segment(old.decode(),node).encode();b=ast.get_source_segment(raws["current_source"].decode(),current_defs[name]).encode()
  need(a==b,"whole original callable bytes "+name);unchanged.append(dict(name=name,**pin(a)))
 inverse=S.parse(raws["source_inverse"]);checks.append(whole_inverse("SOURCE",old,raws["current_source"],inverse))
 main=current_defs["main"];calls=sorted([n for n in ast.walk(main)if isinstance(n,ast.Call)],key=lambda n:(n.lineno,n.col_offset))
 required=["QTASK.QueryGroupTask","CTASK.CoreGroupTask","CT.run_physical_gate","core_task.authorize",
           "query_task.complete","core_task.complete","final_readback","SUP.final_extra_reads","CT.finalize_static_endpoint"]
 positions=[]
 for name in required:
  matches=[n for n in calls if ast.unparse(n.func)==name];need(len(matches)==1,"one complete phase call "+name)
  positions.append((matches[0].lineno,matches[0].col_offset))
 need(positions==sorted(positions),"all model collection precedes both final read phases and static finalization")
 checks.append(dict(name="whole_original_callables_and_complete_phase_order",callables=unchanged,phase_order=required,all_phase_calls_unique=True))
 P=module("_current_parent_binding_control","support");H=module("_current_static_finalizer_control","helper")
 def row(path,body):return dict(path=path,**pin(body))
 empty=pin(b"");base="/synthetic-r47-post-model-control"
 original_rows=[dict(index=i,call=dict(path=base+"/old%03d"%i),result=dict(empty))for i in range(587)]
 original_rows[0]["result"]=dict(bytes=111542261,sha256="1"*64)
 tail=dict(status="PASS_ALL587_ORIGINAL_STABLE_READS",logical_reads=587,all_workers_joined=True,
  original_reader_unchanged=True,all_original_byte_comparisons_executed=True,original_complete_tail_returned=True,
  rows=original_rows,total_read_bytes=111542261)
 bodies={base+"/new%02d"%i:("fixture-%d"%i).encode()for i in range(11)}
 added=[row(p,bodies[p])for p in sorted(bodies)];covered=row(base+"/old001",b"")
 static_rows=P.row_union(added[:5],[covered])
 class FixtureHelper:
  @staticmethod
  def static_input_plan(q,endpoint):return copy.deepcopy(static_rows)
 current_fixture=dict(modules=dict(helper=FixtureHelper),static={},loaded_rows=added[5:7],core_rows=added[7:9],
  query_rows=added[9:],qrow=added[0],original_source=covered)
 plan=P.current_input_plan(current_fixture,{})
 need(len(plan)==12 and len(P.row_union(added,added))==11,"complete synthetic row union and exact duplicate identity")
 reject("same path changed complete identity",lambda:P.row_union(added,[dict(added[0],sha256="2"*64)]))
 reject("relative input path",lambda:P.full_row(dict(added[0],path="relative")))
 reject("noninteger input size",lambda:P.full_row(dict(added[0],bytes="1")))
 lock=threading.Lock();event=threading.Event();completed=[];active=[0,0];indices={r["path"]:i for i,r in enumerate(added)}
 def fixture_read(path,expected=None):
  need(path in bodies and expected==row(path,bodies[path]),"exact fixture read arguments")
  i=indices[path]
  with lock:active[0]+=1;active[1]=max(active)
  try:
   if i==0:need(event.wait(3),"fourth read completes before first read")
   return bodies[path]
  finally:
   with lock:completed.append(i);active[0]-=1
   if i==3:event.set()
 result=P.final_extra_reads(current_fixture,{},tail,fixture_read)
 need(result["additional_logical_reads"]==11 and result["maximum_pending"]==4 and result["complete_current_inputs"]==plan,"all extra rows and exact4 pending bound")
 need([r["input"]for r in result["additional_rows"]]==added and completed.index(3)<completed.index(0)
      and sorted(completed)==list(range(11))and active[0]==0 and active[1]<=4,"out-of-order completions collected in full input order and joined")
 checks.append(dict(name="synthetic_original587_then11_added_reads",complete_result=result,completion_order=completed,
  total_read_calls=11,maximum_active_readers=active[1],all_workers_joined=True,
  original587_descriptor_fixture_only=True,not_an_actual_source_tail=True))
 for key,value in(("status","FAIL"),("logical_reads",586),("all_workers_joined",False),("original_reader_unchanged",False),
  ("all_original_byte_comparisons_executed",False),("original_complete_tail_returned",False),("total_read_bytes",111542262)):
  bad=copy.deepcopy(tail);bad[key]=value
  reject("original tail "+key,lambda bad=bad:P.final_extra_reads(current_fixture,{},bad,fixture_read))
 bad=copy.deepcopy(tail);bad["rows"]=bad["rows"][:-1]
 reject("missing original587 row",lambda:P.final_extra_reads(current_fixture,{},bad,fixture_read))
 bad=copy.deepcopy(tail);bad["rows"][0],bad["rows"][1]=bad["rows"][1],bad["rows"][0]
 reject("reordered original587 rows",lambda:P.final_extra_reads(current_fixture,{},bad,fixture_read))
 bad=copy.deepcopy(tail);bad["rows"][1]["result"]["sha256"]="3"*64
 reject("changed already-covered whole input",lambda:P.final_extra_reads(current_fixture,{},bad,fixture_read))
 reject("changed added complete bytes",lambda:P.final_extra_reads(current_fixture,{},tail,lambda path,expected:b"changed"))
 failed_calls=[];failed_completed=[];failed_active=[0]
 def failing_read(path,expected=None):
  i=indices[path]
  with lock:failed_calls.append(i);failed_active[0]+=1
  try:
   if i==0:raise OSError("controlled original-reader failure")
   return bodies[path]
  finally:
   with lock:failed_completed.append(i);failed_active[0]-=1
 reject("reader exception joins all submitted work",lambda:P.final_extra_reads(current_fixture,{},tail,failing_read),(OSError,))
 need(sorted(failed_calls)==sorted(failed_completed)==list(range(4))and failed_active[0]==0,"all first four submitted reads finished before failure escapes")
 checks.append(dict(name="exception_waits_for_all_submitted_reads",started=failed_calls,completed=failed_completed,
  active_after_exception=failed_active[0],all_workers_joined=True,no_further_reads_submitted=True))
 original_plan=H.static_input_plan
 H.static_input_plan=lambda q,endpoint:copy.deepcopy(static_rows)
 physical=dict(physical=dict(counts=dict(H.K["counts"]),all64_original14=True,original_limits=dict(control=1)),
  ssa=dict(aggregate_functions=4461,unit_function_instances=4489),declarations=dict(unit_function_instances=4489),
  cfg=dict(unit_function_instances=4489))
 endpoint=dict(index=dict(limits=dict(control=1)))
 construction=dict(compressed=added[0],decoded=pin(b"fixture"))
 writes=[]
 class UnexpectedWrite(RuntimeError):pass
 def forbidden_put(path,raw):
  writes.append(str(path));raise UnexpectedWrite("synthetic invalid finalizer inputs must never publish")
 try:
  reject("finalizer missing complete final input",lambda:H.finalize_static_endpoint({},endpoint,physical,construction,static_rows[:-1],forbidden_put,Path(base)))
  reject("finalizer reordered complete final inputs",lambda:H.finalize_static_endpoint({},endpoint,physical,construction,list(reversed(static_rows)),forbidden_put,Path(base)))
  bad=copy.deepcopy(physical);bad["physical"]["counts"]["functions"]=4460
  reject("finalizer old function count",lambda:H.finalize_static_endpoint({},endpoint,bad,construction,static_rows,forbidden_put,Path(base)))
  bad=copy.deepcopy(physical);bad["ssa"]["unit_function_instances"]=4488
  reject("finalizer old SSA population",lambda:H.finalize_static_endpoint({},endpoint,bad,construction,static_rows,forbidden_put,Path(base)))
  reject("finalizer incomplete construction envelope",lambda:H.finalize_static_endpoint({},endpoint,physical,dict(decoded=pin(b"fixture")),static_rows,forbidden_put,Path(base)))
  need(not writes,"every invalid synthetic finalizer input rejected before any output")
 finally:H.static_input_plan=original_plan
 checks.append(dict(name="invalid_static_finalizer_inputs_publish_nothing",writes=writes,original_callable_restored=H.static_input_plan is original_plan))
 for name,row_value in q["files"].items():need(S.read(row_value["path"],row_value)==raws[name],"every complete preflight input unchanged "+name)
 proof=S.put(out/"COMPLETE_CONTROL_PROOF.json",dict(schema="r47.current47.source-parent-complete-preflight-proof.v1",
  input_rows=q["files"],checks=checks,negative_controls=negative,
  synthetic_data_controls_only=True,original_models_executed=False,physical_gate_executed=False,full_SOURCE_admission=None))
 R.update(status="PASS_COMPLETE_SOURCE_PARENT_AST_INVERSES_AND_POST_MODEL_READ_CONTROLS",proof=proof,
  original_helpers_unchanged=True,complete_phase_order=True,additional_input_controls=True,
  all_inputs_reread=True,negative_controls=len(negative))
except BaseException as e:R.update(status="FAIL_SOURCE_PARENT_PREFLIGHT",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
 resource=dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),controller=q["controller"])
rp=S.put(out/"REPORT.json",R);S.put(out/"REQUEST.json",q);S.put(out/"CONTROLLER.py",controller)
print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
