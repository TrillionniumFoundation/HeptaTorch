"""Static dependency/whole-inverse and isolated pipe/gate-protocol checks, never HIA."""
import ast,collections,copy,hashlib,json,os,types
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def function(raw,name):
 t=ast.parse(raw);rows=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(rows)==1,"one complete Python function "+name);n=rows[0]
 return n,b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def calls(raw,name="need"):
 return collections.Counter(ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id==name)
def inverse(raw):
 r=json.loads(raw);a=r["before"]["whole_utf8"].encode();b=r["after"]["whole_utf8"].encode()
 need(pin(a)=={k:r["before"][k]for k in("bytes","sha256")}and pin(b)=={k:r["after"][k]for k in("bytes","sha256")},"whole control endpoint identities")
 v=a
 for e in r["edits"]:
  x=e["before_utf8"].encode();z=e["after_utf8"].encode();at=e["offset"]
  need(pin(v)==e["whole_before"]and v[at:at+len(x)]==x,"sequential full original edit")
  v=v[:at]+z+v[at+len(x):];need(pin(v)==e["whole_after"],"whole intermediate edit")
 need(v==b,"complete control forward")
 for e in reversed(r["edits"]):
  x=e["before_utf8"].encode();z=e["after_utf8"].encode();at=e["offset"];need(v[at:at+len(z)]==z,"exact nonambiguous inverse offset");v=v[:at]+x+v[at+len(z):]
 need(v==a,"complete control reverse")
 return a,b,dict(before=pin(a),after=pin(b),edits=len(r["edits"]),all_complete_intermediate_and_endpoint_bytes=True)
def dependency(source,core,task):
 s=source.decode();c=core.decode();t=task.decode()
 markers=["core_task=CTASK.CoreGroupTask(","shape=PG.physical_gate(","core_gate=core_task.authorize(","negative=RC.negatives(","model_binding=V.verify(","core_result,projection_pin=core_task.complete()","query_result=query_task.complete()", 'phase="final complete input/output readback"', 'index_pin=put(out/"STATIC_SOURCE_INDEX.json",index)']
 need(all(s.count(x)==1 for x in markers),"one exact occurrence of every dependency action")
 need([s.index(x)for x in markers]==sorted(s.index(x)for x in markers),"physical barrier and complete final collection order")
 _,work=function(source,"main")
 need(b"current_semantic,projection=RC.project("in work and b'core_context["counts"]=dict(counts)'in work and b"counts=barrier()"in work,"unchanged full projection and gate-supplied counts")
 n,body=function(core,"_verify")
 barrier=[i for i,x in enumerate(n.body)if isinstance(x,ast.Expr)and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id=="before_models"]
 graph=[i for i,x in enumerate(n.body)if isinstance(x,ast.Assign)and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id=="GraphTask"]
 need(len(barrier)==len(graph)==1 and graph[0]==barrier[0]+1,"one true authorization immediately before original GraphTask")
 for x in n.body[:barrier[0]]:
  for call in ast.walk(x):
   if isinstance(call,ast.Call):
    f=call.func
    need(not(isinstance(f,ast.Name)and f.id in("GraphTask","ThreeGroupTask","three_original_groups"))and not(isinstance(f,ast.Attribute)and isinstance(f.value,ast.Name)and f.value.id=="OM"and f.attr=="verify"),"no original semantic group before real gate")
 need("os.waitid(os.P_PID,self.pid,os.WEXITED|os.WNOWAIT)"in t and t.index("terminal=os.waitid(")<t.index("members=self.group_members()")<t.index("pid,status,usage=os.wait4(self.pid,0)"),"hold own PID during full process-group cleanup")
 need("os.killpg(self.pid,signal.SIGTERM)"in t and "os.killpg(self.pid,signal.SIGKILL)"in t and "for task in(core_task,query_task):"in s and "except BaseException as e:cleanup_errors.append("in s,"all task cleanup attempted on every Python exit")
 need('for n,b in query_fixed.items():need(read('in s and 'for n,b in core_fixed.items():need(read('in s and 'for n,r in after_rows[g].items():need(read('in s,"all original final35/163/110 readback retained")
 return dict(one_true_physical_gate_barrier=True,both_original_tasks_collected=True,full_final_input_readback=True,no_model_predicate_changed=True)
def protocol(task):
 H=types.ModuleType("_early_core_protocol_only");H.__file__="CORE_GROUP_TASK.py";exec(compile(task,H.__file__,"exec"),H.__dict__)
 counts=dict(functions=4460,blocks=44257,instructions=211191,external_calls=25246,unit_count=64)
 limits={str(i):i for i in range(14)};comparisons=[dict(synthetic_row=i)for i in range(64)];summary=dict(synthetic=True)
 ssa=dict(status="PASS_ORIGINAL_NATIVE_SSA_CAPACITY",maximum_highest_slot=2047,aggregate_functions=4460,unit_function_instances=4488)
 cfg=dict(status="PASS_ALL_NATIVE_CFG_REACHABILITY",aggregate_functions=4460,unit_function_instances=4488)
 context=dict(units=list(range(64)),summary=summary,unit_comparisons=comparisons,ssa=ssa,declarations=dict(status="PASS_COMPLETE_DECLARATION_UNIQUENESS"),cfg=cfg,counts=counts)
 shape=dict(counts=counts,original_limits=limits,all64_original14=True,original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,physical_source_not_projected=True,summary=summary,unit_comparisons=comparisons)
 positive=H.gate_values(shape,context,counts,limits)
 need(set(positive)=={"physical","original_SSA","full_declarations","full_CFG"}and positive["physical"]is shape,"complete gate-contract output without deleting input fields")
 negatives=[]
 def reject(name,work):
  try:work()
  except(AssertionError,KeyError)as e:negatives.append(dict(name=name,rejected=True,error=dict(type=type(e).__name__,message=str(e))));return
  raise AssertionError("missing necessary rejection "+name)
 for field in H.GATE_FIELDS:
  bad=copy.deepcopy(context);del bad[field]
  reject("missing_gate_field_"+field,lambda bad=bad:H.gate_values(shape,bad,counts,limits))
 for field in("all64_original14","all_declared_names_unique","all_CFGs_reachable","physical_source_not_projected"):
  bad=copy.deepcopy(shape);bad[field]=False
  reject("failed_original_predicate_"+field,lambda bad=bad:H.gate_values(bad,context,counts,limits))
 bad=copy.deepcopy(context);bad["ssa"]["maximum_highest_slot"]=2048
 reject("over_original_ssa2047",lambda:H.gate_values(shape,bad,counts,limits))
 bad2=copy.deepcopy(context);bad2["units"]=bad2["units"][:-1]
 reject("missing_physical_unit",lambda:H.gate_values(shape,bad2,counts,limits))
 bad3=copy.deepcopy(context);bad3["counts"]["external_calls"]=25249
 reject("old_incorrect_imported_count",lambda:H.gate_values(shape,bad3,counts,limits))
 pipe_rows=[]
 for data in(b"{}",bytes(range(256)),b"x"*4096):
  r,w=os.pipe()
  try:
   cut=len(data)//2;H.write_pipe(w,data[:cut]);H.write_pipe(w,data[cut:]);os.close(w);w=None
   back=H.read_pipe(r);need(back==data,"full original barrier bytes after separate writes and EOF");pipe_rows.append(dict(input=pin(data),output=pin(back)))
  finally:
   os.close(r)
   if w is not None:os.close(w)
 for name,data in(("parent_closed_without_grant",b""),("oversized_grant_descriptor",b"x"*4097)):
  r,w=os.pipe()
  try:
   H.write_pipe(w,data);os.close(w);w=None;reject(name,lambda:H.read_pipe(r))
  finally:
   os.close(r)
   if w is not None:os.close(w)
 reject("duplicate_json_grant_key",lambda:H.parse(b'{"pid":1,"pid":2}'))
 need(len(negatives)==17 and len(pipe_rows)==3,"all declared new protocol cases")
 return dict(schema="r47.e09.early-core-protocol-boundaries.v2",scope="Isolated helper gate-contract and real anonymous-pipe boundaries; synthetic gate values do not execute or qualify HIA, SOURCE or cgroup authority.",gate_positive=positive,pipe_positive=pipe_rows,negative_controls=negatives,helper=pin(task),complete_class_constructor_or_models_executed=False)
def verify(files,prior):
 names=("SOURCE.py","FULL_SEMANTIC_CORE.py","QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py","RUN_SOURCE.py","RUN_SOURCE_INPUTS.json")
 inverses={};old={}
 for name in names:
  before,after,report=inverse(files["early_core_v2/"+name+".WHOLE_INVERSE.json"])
  need(after==files[name]and before==prior[name],"entire inverse reaches the exact frozen previous control "+name);inverses[name]=report;old[name]=before
 oldunit=json.loads(prior["RUN_SOURCE_INPUTS.json"])["stage"]["unit"];newq=json.loads(files["RUN_SOURCE_INPUTS.json"]);newunit=newq["stage"]["unit"]
 predicate=[]
 for name in names[:-1]:
  before=old[name].replace(oldunit.encode(),newunit.encode());after=files[name]
  missing=calls(before)-calls(after);need(not missing,"no original need predicate omitted or weakened in "+name)
  predicate.append(dict(file=name,original_need_calls=sum(calls(before).values()),current_need_calls=sum(calls(after).values()),all_original_need_calls_retained=True))
 need(newq["stage"]["timeout_seconds"]==180 and newq["stage"]["memory_max_bytes"]==2147483648 and newq["stage"]["command"][:4]==["/usr/bin/python3","-I","-S","-B"],"unchanged original total resource and Python flags")
 for name in("QUERY_PHYSICAL_GATE.py","ROOT_INTEGRATION.py","FP8_QUERY_INTEGRATION.py","MODEL_BINDING_CHECK.py","FULL_SEMANTIC_INPUTS.json","QUERY_FIXED_INPUTS.json","ORIGINAL_SOURCE_SUPERVISOR.py","FULL_SEMANTIC_CONTRACT.json"):
  need(files[name]==prior[name],"unchanged entire original gate/input/callable controller "+name)
 need(function(old["FULL_SEMANTIC_CORE.py"],"three_original_groups")[1]==function(files["FULL_SEMANTIC_CORE.py"],"three_original_groups")[1],"whole original three-group function remains byte-identical")
 before,_=function(old["FULL_SEMANTIC_CORE.py"],"_verify");after,_=function(files["FULL_SEMANTIC_CORE.py"],"_verify")
 body=list(after.body);barriers=[i for i,n in enumerate(body)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="before_models"]
 need(len(barriers)==1,"one added pre-model barrier");del body[barriers[0]]
 need([ast.dump(n,include_attributes=False)for n in body]==[ast.dump(n,include_attributes=False)for n in before.body],"all original full Core factory and five model statements unchanged")
 tree=ast.parse(files["FULL_SEMANTIC_CORE.py"]);finals=[n.value for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="final"for t in n.targets)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="dict"]
 H=types.ModuleType("_core_control_shape");H.__file__="CORE_GROUP_TASK.py";exec(compile(files["CORE_GROUP_TASK.py"],H.__file__,"exec"),H.__dict__)
 need(len(finals)==1 and {k.arg for k in finals[0].keywords}==set(H.RESULT_KEYS),"all actual original Core result keys bound")
 positive=dependency(files["SOURCE.py"],files["FULL_SEMANTIC_CORE.py"],files["CORE_GROUP_TASK.py"]);negative=[]
 mutations=[
 ("remove_real_parent_gate","SOURCE.py",b"shape=PG.physical_gate(",b"shape=PG.unexecuted_gate("),
 ("remove_grant","SOURCE.py",b"core_gate=core_task.authorize(",b"core_gate=core_task.unsafe_authorize("),
 ("remove_original_record_binding","SOURCE.py",b"model_binding=V.verify(",b"model_binding=V.unexecuted_verify("),
 ("remove_original_query_collect","SOURCE.py",b"query_result=query_task.complete()",b"query_result=query_task.unexecuted_complete()"),
 ("remove_model_barrier","FULL_SEMANTIC_CORE.py",b" before_models()\n",b" pass\n"),
 ("remove_pid_retention","CORE_GROUP_TASK.py",b"os.WEXITED|os.WNOWAIT",b"os.WEXITED"),
 ("drop_query_cleanup","SOURCE.py",b"for task in(core_task,query_task):",b"for task in(core_task,):"),
 ("drop_final_core_inputs","SOURCE.py",b"for n,b in core_fixed.items():need(read(",b"for n,b in {}.items():need(read(")]
 for name,file,a,z in mutations:
  need(files[file].count(a)==1,"unique controlled AST mutation "+name);changed=dict(files);changed[file]=files[file].replace(a,z,1)
  try:dependency(changed["SOURCE.py"],changed["FULL_SEMANTIC_CORE.py"],changed["CORE_GROUP_TASK.py"])
  except AssertionError as e:negative.append(dict(name=name,rejected=True,message=str(e),before=pin(files[file]),after=pin(changed[file])));continue
  raise AssertionError("missing dependency rejection "+name)
 need(len(negative)==8,"all eight dependency rejection controls")
 proto=protocol(files["CORE_GROUP_TASK.py"])
 return dict(schema="r47.e09.early-core-control-preflight.v2",status="PASS_FULL_CONTROL_INVERSES_DEPENDENCIES_AND_ISOLATED_PROTOCOL",whole_inverses=inverses,original_predicates=predicate,positive_dependency=positive,dependency_negatives=negative,protocol=proto,all_original_model_files_unchanged=True,actual_HIA=False,actual_SOURCE=False,actual_native=False)
