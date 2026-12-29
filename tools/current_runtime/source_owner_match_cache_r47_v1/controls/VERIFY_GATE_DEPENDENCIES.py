"""Static whole-source dependency proof for one existing query-child gate.
This verifier does not invoke SOURCE, a HIA model, a compiler, or a native process.
"""
import ast,hashlib
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique_function(raw,name):
 t=ast.parse(raw);v=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(v)==1,"one whole function "+name);return v[0]
def full(raw,node):return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def name(n):
 if isinstance(n,ast.Name):return n.id
 if isinstance(n,ast.Attribute):return name(n.value)+"."+n.attr
 return ""
def calls(node,target):return[n for n in ast.walk(node)if isinstance(n,ast.Call)and name(n.func)==target]
def one(node,target):
 v=calls(node,target);need(len(v)==1,"one exact call "+target);return v[0]
def literal(raw,key):
 vals=[n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==key]
 need(len(vals)==1,"one literal "+key);return ast.literal_eval(vals[0])
def flow(raw):
 m=unique_function(raw,"main");consumers=[]
 for n in ast.walk(m):
  if isinstance(n,ast.Subscript)and isinstance(n.value,ast.Name)and n.value.id=="physical_context":
   need(isinstance(n.slice,ast.Constant)and type(n.slice.value)is str and isinstance(n.ctx,ast.Load),"explicit readonly context field")
   consumers.append(dict(field=n.slice.value,line=n.lineno))
 need({r["field"]for r in consumers}=={"counts","ssa","declarations","cfg"},"exact four consumed gate fields")
 need(not calls(m,"PG.physical_gate"),"original gate not repeated in parent")
 collect=one(m,"gate_channel.collect_before_models");core=one(m,"Core.verify")
 need(one(m,"JI.project").lineno<one(m,"JI.negatives").lineno<one(m,"VC.semantic_context").lineno<collect.lineno<core.lineno,"original projection followed by complete gate followed by all five groups")
 work=[n for n in ast.walk(m)if isinstance(n,ast.FunctionDef)and n.name=="query_with_recorded_bindings"]
 need(len(work)==1 and len(work[0].body)==3,"exact existing query work body")
 need(name(work[0].body[0].value.func)=="gate_channel.child_gate"and name(work[0].body[1].value.func)=="PB.run"and isinstance(work[0].body[2],ast.Return)and name(work[0].body[2].value.func)=="JI.replay_query_groups","unchanged original callable ordering after complete gate")
 channel=one(m,"GC.Channel")
 need(ast.dump(channel.args[1],include_attributes=False)==ast.dump(ast.parse("monotonic_start+180_000_000_000",mode="eval").body,include_attributes=False),"same one original180s deadline")
 need(one(m,"QTASK.QueryGroupTask").lineno<one(m,"gate_channel.parent_started").lineno<one(m,"JI.project").lineno,"same existing fork before independent original projection")
 need(one(m,"query_task.complete").lineno<one(m,"gate_channel.bind_final_query_terminal").lineno<one(m,"PB.collect").lineno,"complete original wait/result before both final bindings")
 outer=[n for n in m.body if isinstance(n,ast.Try)];need(len(outer)==1,"one original parent try/finally")
 final=outer[0].finalbody
 need(isinstance(final[0],ast.If)and name(one(final[0],"gate_channel.close").func)=="gate_channel.close"and isinstance(final[1],ast.If)and name(one(final[1],"query_task.cleanup").func)=="query_task.cleanup","pipe close and original child failure cleanup always present")
 need(not any(isinstance(n,ast.Call)and name(n.func)in("os.fork","resource.setrlimit","os.setsid")for n in ast.walk(m)),"no new fork or resource change in SOURCE")
 return dict(parent_field_reads=consumers,collect_line=collect.lineno,all_five_groups_line=core.lineno,query_work_whole_utf8=full(raw,work[0]).decode(),original_total_seconds=180,new_parent_fork=False)
def verify(before,after,pg,g,helper,task_before,task_after,core_before,core_after,graph_before,graph_after,expected):
 supplied=dict(SOURCE_before=before,SOURCE_after=after,original_physical_gate=pg,original_integration=g,gate_helper=helper,query_task_before=task_before,query_task_after=task_after,core_before=core_before,core_after=core_after,graph_before=graph_before,graph_after=graph_after)
 need(set(expected)==set(supplied),"complete static dependency closure")
 for n,b in supplied.items():need(pin(b)==expected[n],"whole fixed input "+n)
 a=flow(after);oldmain=unique_function(before,"main")
 oldwork=[n for n in ast.walk(oldmain)if isinstance(n,ast.FunctionDef)and n.name=="query_with_recorded_bindings"]
 newwork=[n for n in ast.walk(unique_function(after,"main"))if isinstance(n,ast.FunctionDef)and n.name=="query_with_recorded_bindings"]
 need(len(oldwork)==len(newwork)==1 and len(oldwork[0].body)==2,"whole original existing child")
 need([ast.dump(n,include_attributes=False)for n in oldwork[0].body]==[ast.dump(n,include_attributes=False)for n in newwork[0].body[1:]],"both original record/query call statements unchanged")
 for target in("JI.project","JI.negatives","VC.semantic_context","Core.verify","query_task.complete","PB.collect"):
  need(ast.dump(one(oldmain,target),include_attributes=False)==ast.dump(one(unique_function(after,"main"),target),include_attributes=False),"whole original callable/arguments unchanged "+target)
 pf=unique_function(pg,"physical_gate");update=one(pf,"C.update");keys=[k.arg for k in update.keywords]
 need(not update.args and keys==["units","summary","unit_comparisons","ssa","declarations","cfg","counts"],"original complete seven context assignments")
 need(not any(isinstance(n,ast.Subscript)and isinstance(n.ctx,ast.Store)and isinstance(n.value,ast.Name)and n.value.id=="C"for n in ast.walk(pf)),"no other direct context field write")
 need(literal(helper,"MUTATED")==tuple(keys)and literal(helper,"CONSUMED")==("counts","ssa","declarations","cfg"),"exact mutation/consumer projection")
 gf=unique_function(g,"original_gate");one(gf,"M.check_sources")
 need(not any(isinstance(n,(ast.Global,ast.Nonlocal))for n in ast.walk(gf)),"original integration has no global/nonlocal declaration")
 need(not any(isinstance(n,(ast.Attribute,ast.Subscript))and isinstance(n.ctx,ast.Store)for n in ast.walk(gf)),"original integration only creates local manifest/root/mapping/read")
 need(literal(task_before,"QUERY_RESULT_KEYS")==literal(task_after,"QUERY_RESULT_KEYS"),"complete original query result fields unchanged")
 def method(raw,cls,fun):
  cs=[n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name==cls];need(len(cs)==1,"one complete class")
  fs=[n for n in cs[0].body if isinstance(n,ast.FunctionDef)and n.name==fun];need(len(fs)==1,"one complete method");return full(raw,fs[0])
 for fun in("wait","cleanup"):need(method(task_before,"QueryGroupTask",fun)==method(task_after,"QueryGroupTask",fun),"entire original child "+fun+" unchanged")
 oldunit=b"heptatorch-r47-c188-f32-view-c6d8-source-v2-followupv2.service";newunit=oldunit.replace(b"source-v2-",b"source-v3-")
 need(graph_after.replace(newunit,oldunit)==graph_before,"graph callable identical except declared new unit")
 c=core_after.replace(newunit,oldunit)
 oldpin=literal(core_before,"GRAPH_CHILD");newpin=literal(core_after,"GRAPH_CHILD")
 need(oldpin==pin(graph_before)and newpin==pin(graph_after),"exact graph-child complete bindings")
 oldline=next(x for x in core_before.splitlines(keepends=True)if x.startswith(b"GRAPH_CHILD="));newline=next(x for x in c.splitlines(keepends=True)if x.startswith(b"GRAPH_CHILD="))
 need(c.count(newline)==1 and c.replace(newline,oldline,1)==core_before,"all five original semantic callables and full core bytes preserved except unit/graph binding")
 h=ast.parse(helper);need(not any(isinstance(n,ast.Call)and name(n.func)in("os.fork","subprocess.Popen","resource.setrlimit","os.setsid")for n in ast.walk(h)),"no added helper process or resource allowance")
 one(h,"PG.physical_gate")
 need(literal(helper,"BUDGET")==dict(timeout_seconds=180,memory_max_bytes=2147483648),"original total SOURCE envelope")
 mutations=[
 ("extra_gate_consumer",after.replace(b'**physical_context["counts"]',b'**physical_context["units"]',1)),
 ("parent_gate_reintroduced",after.replace(b'  gate_channel.parent_started(query_task)\n',b'  gate_channel.parent_started(query_task)\n  PG.physical_gate(physical_context,fixed,out/"candidate")\n',1)),
 ("deadline_increased",after.replace(b"monotonic_start+180_000_000_000",b"monotonic_start+181_000_000_000",1)),
 ("collection_after_core",after.replace(b"  shape,gate_collection=gate_channel.collect_before_models(gate_declaration,query_task,physical_context)\n",b"",1).replace(b'  core_result=Core.verify(core_context,semantic,core_rows,core_fixed,core_root,out/"full-semantic-core",read,put,packed,mark)\n',b'  core_result=Core.verify(core_context,semantic,core_rows,core_fixed,core_root,out/"full-semantic-core",read,put,packed,mark)\n  shape,gate_collection=gate_channel.collect_before_models(gate_declaration,query_task,physical_context)\n',1)),
 ("missing_final_child_binding",after.replace(b"  gate_terminal=gate_channel.bind_final_query_terminal(query_task,read)\n",b"  gate_terminal={}\n",1)),
 ("missing_pipe_cleanup",after.replace(b"  if gate_channel is not None:gate_channel.close()\n",b"",1))]
 negatives=[]
 for n,b in mutations:
  need(b!=after,"effective specific control mutation")
  try:flow(b)
  except (AssertionError,IndexError,AttributeError)as e:negatives.append(dict(name=n,rejected=True,error_type=type(e).__name__,message=str(e)))
  else:raise AssertionError("static dependency mutation accepted "+n)
 return dict(schema="r47.f32-view.complete-gate-dependency-static-proof.v1",status="PASS_EXACT_STATIC_DEPENDENCIES_ONLY",all_complete_inputs=expected,parent_flow=a,original_context_mutation_fields=keys,parent_consumed_fields=["counts","ssa","declarations","cfg"],unused_internal_fields=["units","summary","unit_comparisons"],complete_original_return_retained=True,original5_core_and_query_callables_retained=True,original_cleanup_and_wait4_retained=True,static_negative_controls=negatives,HIA_model_executed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False)
