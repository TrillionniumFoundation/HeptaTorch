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
 def lifetime_scope(raw):
  tree=ast.parse(raw);m=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
  body=next(n for n in m.body if isinstance(n,ast.Try)).body
  def one_call(name):
   matches=[n for n in ast.walk(m)if isinstance(n,ast.Call)and ast.unparse(n.func)==name]
   need(len(matches)==1,"one lifetime-order call "+name);return matches[0]
  def assignments(name):
   return[n for n in ast.walk(m)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
  def expression(text):return ast.dump(ast.parse(text,mode="eval").body,include_attributes=False)
  cuts=[n for n in assignments("prepared")if isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="dict"]
  need(len(cuts)==1,"one explicit parent prepared cut");cut=cuts[0]
  need(ast.dump(cut.value,include_attributes=False)==expression('dict(endpoint=prepared["endpoint"],fixed=dict(e09_index=prepared["fixed"]["e09_index"]))'),"entire retained parent prepared fields")
  physical=[n for n in assignments("physical_context")if isinstance(n.value,ast.DictComp)]
  need(len(physical)==1,"one explicit parent physical-context cut");pcut=physical[0]
  need(ast.dump(pcut.value,include_attributes=False)==expression('{name:physical_context[name]for name in(*CTASK.GATE_FIELDS,"pure_parser_reuse")}'),"all seven complete physical outputs and parser proof retained")
  need(one_call("CTASK.CoreGroupTask").lineno<one_call("CT.run_physical_gate").lineno<one_call("core_task.authorize").lineno<pcut.lineno<cut.lineno,"cuts only in parent after the real fork and complete actual grant")
  late=ast.Module(body=[n for n in body if n.lineno>cut.lineno],type_ignores=[])
  parents={c:n for n in ast.walk(late)for c in ast.iter_child_nodes(n)}
  chains=[]
  for n in ast.walk(late):
   if not(isinstance(n,ast.Subscript)and isinstance(n.slice,ast.Constant)and type(n.slice.value)is str):continue
   keys=[];v=n
   while isinstance(v,ast.Subscript)and isinstance(v.slice,ast.Constant)and type(v.slice.value)is str:
    keys.append(v.slice.value);v=v.value
   if isinstance(v,ast.Name)and v.id=="prepared":
    keys=list(reversed(keys));need(keys[0]in("endpoint","fixed")and(keys[0]!="fixed"or len(keys)==1 or keys[1]=="e09_index"),"no released prepared field read later")
    chains.append(keys)
  for n in ast.walk(late):
   if not(isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)):continue
   if n.id=="prepared":need(isinstance(parents[n],ast.Subscript)and parents[n].value is n,"no opaque later use of reduced prepared")
   if n.id=="physical_context":
    p=parents[n]
    need(isinstance(p,ast.Subscript)and p.value is n or isinstance(p,ast.Call)and ast.unparse(p.func)=="CT.physical_proof_value","no opaque later physical-context use")
  released={"todo","futures","written","candidate_reads","donor_reads","parent_reads"}
  deletes=[n for n in ast.walk(m)if isinstance(n,ast.Delete)and {t.id for t in n.targets if isinstance(t,ast.Name)}==released]
  need(len(deletes)==1 and deletes[0].lineno<one_call("QTASK.QueryGroupTask").lineno,"completed input/write containers released before either fork")
  need(not any(isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)and n.id in released and n.lineno>deletes[0].lineno for n in ast.walk(m)),"no later access to released parent collections")
  parent_alias=[n for n in assignments("physical_parent")if isinstance(n.value,ast.DictComp)]
  need(len(parent_alias)==1 and ast.dump(parent_alias[0].value,include_attributes=False)==expression('{g:dict(rows)for g,rows in context["after"].items()}'),"independent group containers share immutable equal byte payload only")
  comparison='need(context["after"]==physical_parent,"complete reconstructed original FP8 parent equals all actual110 files")'
  need(raw.decode().count(comparison)==1 and raw.decode().index(comparison)<raw.decode().index(ast.get_source_segment(raw.decode(),parent_alias[0])),"whole110 comparison before independent-container byte reuse")
  work=next(n for n in ast.walk(m)if isinstance(n,ast.FunctionDef)and n.name=="core_work")
  d=[n for n in ast.walk(work)if isinstance(n,ast.Delete)and any(isinstance(t,ast.Name)and t.id=="construction"for t in n.targets)]
  need(len(d)==1,"one complete construction lifetime cut")
  wcalls=[n for n in ast.walk(work)if isinstance(n,ast.Call)]
  semantic_check=[n for n in wcalls if isinstance(n.func,ast.Name)and n.func.id=="need"and n.args and ast.dump(n.args[0],include_attributes=False)==expression("current_semantic==semantic")]
  need(len(semantic_check)==1 and semantic_check[0].lineno<d[0].lineno,"full computed semantic bytes verified before reuse and release")
  aliases=[n for n in ast.walk(work)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="current_semantic"for t in n.targets)and isinstance(n.value,ast.Name)and n.value.id=="semantic"]
  need(len(aliases)==1 and semantic_check[0].lineno<aliases[0].lineno<d[0].lineno,"reuse only the exact immutable compared semantic bytes")
  need(not any(isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)and n.id=="construction"and n.lineno>d[0].lineno for n in ast.walk(work)),"no construction return table use after release")
  need(one_call("CT.verify_semantic_construction").lineno<semantic_check[0].lineno<d[0].lineno<one_call("Core.verify").lineno,"all source construction predicates and durable proof precede original Core")
  defs=[n for n in ast.walk(work)if isinstance(n,ast.Delete)and {t.id for t in n.targets if isinstance(t,ast.Name)}=={"legacy_semantic","legacy_projection"}]
  need(len(defs)==1 and not any(isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)and n.id in("legacy_semantic","legacy_projection")and n.lineno>defs[0].lineno for n in ast.walk(work)),"complete legacy projection has no later child use")
  names=[n for n in assignments("memory_names")]
  expected=("core_legacy_projection_complete_before_release","core_legacy_projection_released","core_current_construction_complete_before_release","core_current_construction_released","parent_actual_gate_complete_before_release","parent_redundant_contexts_released")
  need(len(names)==1 and ast.literal_eval(names[0].value)==expected,"exact six independent observations")
  observations=[n for n in ast.walk(m)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="memory_mark"]
  need(len(observations)==6 and sorted(ast.literal_eval(n.args[0])for n in observations)==sorted(expected),"all six observed lifetime points")
  return dict(name="complete_parent_lifetime_last_use_scope",retained_gate_fields=["units","summary","unit_comparisons","ssa","declarations","cfg","counts"],extra_parent_gate_field="pure_parser_reuse",parent_prepared_later_subscript_chains=chains,all_original_fork_gate_model_and_final_read_order_retained=True,independent_parent_containers=True,actual_peak_reduction_claimed=False)
 checks.append(lifetime_scope(raws["current_source"]))
 def changed_source(before,after):
  source=raws["current_source"].decode();need(source.count(before)==1,"one lifetime rejection input");return source.replace(before,after,1).encode()
 reject("lifetime no parent byte-container alias",lambda:lifetime_scope(changed_source('physical_parent={g:dict(rows)for g,rows in context["after"].items()}','physical_parent=context["after"]')))
 reject("lifetime missing one original gate output",lambda:lifetime_scope(changed_source('in(*CTASK.GATE_FIELDS,"pure_parser_reuse")','in(*CTASK.GATE_FIELDS[1:],"pure_parser_reuse")')))
 reject("lifetime released parent parsed lookup",lambda:lifetime_scope(changed_source('  memory_mark("parent_redundant_contexts_released")','  memory_mark("parent_redundant_contexts_released")\n  leaked=prepared["parsed"]')))
 reject("lifetime missing collection release",lambda:lifetime_scope(changed_source('  del todo,futures,written,candidate_reads,donor_reads,parent_reads\n','')))
 reject("lifetime missing construction release",lambda:lifetime_scope(changed_source('   del construction\n','')))
 reject("lifetime missing semantic equality",lambda:lifetime_scope(changed_source(';need(current_semantic==semantic,"complete current33 projection and70plus5 inverse produce exact current semantic bytes")','')))
 reject("lifetime wrong semantic replacement",lambda:lifetime_scope(changed_source('   current_semantic=semantic\n','   current_semantic=b"wrong"\n')))
 reject("lifetime construction use after release",lambda:lifetime_scope(changed_source('   del construction\n','   del construction\n   leaked=construction["parsed"]\n')))
 cut_text='  physical_context={name:physical_context[name]for name in(*CTASK.GATE_FIELDS,"pure_parser_reuse")}\n  prepared=dict(endpoint=prepared["endpoint"],fixed=dict(e09_index=prepared["fixed"]["e09_index"]))\n'
 early=raws["current_source"].decode();need(early.count(cut_text)==1,"one cut for early-release rejection")
 early=early.replace(cut_text,"").replace('  core_gate=core_task.authorize(shape,physical_context,physical_gate_proof)\n',cut_text+'  core_gate=core_task.authorize(shape,physical_context,physical_gate_proof)\n')
 reject("lifetime parent cut before actual gate grant",lambda:lifetime_scope(early.encode()))
 def module_inverse(label,before,after,value,changed_name):
  need(value["before"]["whole_utf8"].encode()==before and value["after"]["whole_utf8"].encode()==after
       and ident(value["before"])==pin(before)and ident(value["after"])==pin(after),"entire module lifetime inverse endpoints "+label)
  current=before
  for e in value["edits"]:
   a,b=e["before"].encode(),e["after"].encode();need(current.count(a)==1,"unique entire module forward "+label);current=current.replace(a,b,1)
  need(current==after,"complete module lifetime forward "+label)
  for e in reversed(value["edits"]):
   a,b=e["before"].encode(),e["after"].encode();need(current.count(b)==1,"unique entire module reverse "+label);current=current.replace(b,a,1)
  need(current==before,"complete module lifetime reverse "+label)
  trees=[ast.parse(x)for x in(before,after)];defs=[{n.name:n for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}for t in trees]
  need(set(defs[0])==set(defs[1])and changed_name in defs[0],"unchanged complete module callable population "+label)
  for name,node in defs[0].items():
   if name!=changed_name:need(ast.get_source_segment(before.decode(),node)==ast.get_source_segment(after.decode(),defs[1][name]),"whole unchanged callable "+label+"."+name)
  def loads(tree,names,line):
   return sorted({n.id for n in ast.walk(tree)if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)and n.id in names and n.lineno>line})
  fn=defs[1][changed_name];deleted=[]
  for d in ast.walk(fn):
   if not isinstance(d,ast.Delete):continue
   names={n.id for n in d.targets if isinstance(n,ast.Name)}
   if names:need(not loads(fn,names,d.lineno),"no subsequent deleted-local use "+label);deleted.append(sorted(names))
  return dict(name=label,before=pin(before),after=pin(after),edits=len(value["edits"]),only_changed_callable=changed_name,all_other_complete_callables_equal=True,full_forward_and_reverse=True,deleted_local_last_use_verified=deleted)
 for key in("core_before","core_current","query_before","query_current","core_task","query_task"):
  ast.parse(raws[key],filename=q["files"][key]["path"]);compile(raws[key],q["files"][key]["path"],"exec")
 checks.append(module_inverse("Core_lifetime",raws["core_before"],raws["core_current"],S.parse(raws["core_inverse"]),"_verify"))
 checks.append(module_inverse("Query_lifetime",raws["query_before"],raws["query_current"],S.parse(raws["query_inverse"]),"replay"))
 need(raws["core_current"][:51605]==raws["core_before"][:51605],"all original Core helpers, models, relation functions and fork classes before _verify identical")
 need(len(S.parse(raws["core_inverse"])["edits"])==7 and len(S.parse(raws["query_inverse"])["edits"])==2,"all reviewed module lifetime substitutions")
 checks.append(dict(name="lifetime_controls_are_source_preparation_only",model_population_modified=False,model_runtime_executed=False,original_source180s_2GiB_unchanged=True,all_diagnostic_values_excluded_from_static_semantic_proof=True))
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
