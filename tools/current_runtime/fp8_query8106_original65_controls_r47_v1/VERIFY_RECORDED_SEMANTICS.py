"""Strictly recheck complete actual model records; no HIA/model/native invocation."""
import ast,copy,hashlib,json,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(b,a,z):
 need(b.count(a)==1,"one entire exact record-adapter span")
 r=b.replace(a,z,1);need(r.count(z)==1 and r.replace(z,a,1)==b,"entire span reverse");return r
def verify_models(read,SC,I,H,context,fixed,actual_source,registry,module,packed_read):
 C=Path(SC["source_controls"]);P=Path(SC["proposal"]);root=C/"semantic_core";out=P/"full-semantic-core"
 def add(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    p=v["path"];e=dict(path=p,**ident(v))
    need(p not in registry or registry[p]==e,"same full physical record path")
    registry[p]=e
   for x in v.values():add(x)
  elif type(v)is list:
   for x in v:add(x)
 core_raw=read(SC["semantic_report"]);core=json.loads(core_raw);add(core)
 def ro(p,expected=None):
  p=str(p)
  if expected is None:need(p in registry,"fixed original record descriptor "+p);expected=registry[p]
  e=dict(path=p,**ident(expected));add(e);return read(e)
 def same_put(p,value):
  b=value if type(value)is bytes else enc(value);e=dict(path=str(p),**pin(b))
  need(Path(p).is_relative_to(P),"existing current SOURCE product only")
  need(read(e)==b,"full original output equals recomputation "+str(p));add(e);return e
 packed_index={}
 def entries(v):
  if type(v)is dict:
   if set(v)=={"compressed","decoded"}:
    p=v["compressed"]["path"];need(p not in packed_index or packed_index[p]==v,"one compressed proof identity");packed_index[p]=v
   for x in v.values():entries(x)
  elif type(v)is list:
   for x in v:entries(x)
 entries(H);entries(core)
 def same_packed(p,value):
  p=str(p);need(p in packed_index,"fixed full compressed proof")
  entry=packed_index[p];raw,_=packed_read(entry,False)
  need(raw==enc(value),"entire original canonical proof bytes "+p);return entry
 def result(entry):return packed_read(entry,True)[1]
 core_config=json.loads(fixed["FULL_SEMANTIC_INPUTS.json"])
 sf={n:fixed["semantic_core/"+n]for n in core_config["files"]}
 need(len(sf)==35,"all original semantic files")
 original_core=fixed["FULL_SEMANTIC_CORE.py"];adapter=read(SC["record_core"]);inverse=json.loads(read(SC["record_core_inverse"]))
 need(original_core==inverse["whole_before_utf8"].encode()and adapter==inverse["whole_after_utf8"].encode(),"entire original and record-only core endpoints")
 need(pin(original_core)==inverse["before"]and pin(adapter)==inverse["after"]and len(inverse["edits"])==8,"eight explicit record-only control edits")
 replay=original_core
 for e in inverse["edits"]:
  need(pin(replay)==e["input"],"record adapter intermediate preimage")
  replay=once(replay,e["before"].encode(),e["after"].encode());need(pin(replay)==e["output"],"record adapter intermediate postimage")
 need(replay==adapter,"complete record-only core construction")
 for e in reversed(inverse["edits"]):replay=once(replay,e["after"].encode(),e["before"].encode())
 need(replay==original_core,"complete original semantic core inverse")
 Core=module(read,SC["record_core"],"_fp8_actual_semantic_record_core",SC["record_core"])
 model_calls={("OM","verify"),("AM","verify"),("Get","verify"),("Client","verify")}
 functions=[n for n in ast.parse(adapter).body if isinstance(n,ast.FunctionDef)and n.name in("_verify","three_original_groups")]
 need(len(functions)==2,"both full semantic predicate functions")
 for f in functions:
  need(not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and(n.func.value.id,n.func.attr)in model_calls for n in ast.walk(f)),"record-only adapter does not invoke HIA models")
 Core.RECORDED_SOURCE_PID=actual_source["pid"]
 def recorded_child(which):
  entry=core["graph_lifecycle"]["child"]if which=="graph"else core["three_group_execution"]
  ar=ro(entry["actual"]["path"],entry["actual"]);a=json.loads(ar)
  wr=ro(entry["wait4"]["path"],entry["wait4"]);w=json.loads(wr)
  l=json.loads(ro(entry["launch"]["path"],entry["launch"]))
  need(a["exit_code"]==w["exit_code"]==w["status"]==0 and a["pid"]==w["pid"]and a["ppid"]==actual_source["pid"],"actual source parent and successful child")
  need(w["both_streams_EOF"]is True and w["cancelled_due_to_parent_failure"]is False and w["terminated_by_parent"]is False,"all original child terminal flags")
  cg=a["initial_cgroup"]
  need(cg==a["final_cgroup"]==w["source_cgroup_at_launch"],"unchanged actual child resource group")
  need(cg["path"].endswith("/"+SC["source_expected"]["unit"])and cg["memory_max"].strip()=="2147483648"and cg["cpu_max"].split()[0]=="max","original SOURCE child resource group")
  need(a["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"actual unchanged total SOURCE resource")
  need(a["uid"]==a["gid"]==1000 and type(a["started_ns"])is int and type(a["finished_ns"])is int and a["finished_ns"]>=a["started_ns"],"complete raw child account and integer clocks")
  so=ro(w["stdout"]["path"],w["stdout"]);se=ro(w["stderr"]["path"],w["stderr"]);need(se==b"","complete original child stderr")
  if which=="three":
   need(a["status"]=="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP","all three original groups passed")
   need(a["input"]==entry["input"]and a["launch"]==entry["launch"]and a["controller"]==SC["source_core"],"exact three-group declaration and controller")
   inp=json.loads(ro(entry["input"]["path"],entry["input"]))
   need(a["callable"]==inp["callable"]and a["all_original_populations_retained"]is True and a["full_original_results_written"]is True,"entire unchanged original callable")
   definitions=[n for n in ast.parse(original_core).body if isinstance(n,ast.FunctionDef)and n.name==a["callable"]["name"]]
   need(len(definitions)==1,"one original complete three-group function")
   f=definitions[0];body=b"".join(original_core.splitlines(keepends=True)[f.lineno-1:f.end_lineno])
   need(pin(body)==a["callable"]["source"],"entire actually executed three-group function")
   relocation=json.loads(fixed["THREE_ORIGINAL_GROUPS_RELOCATION.json"])
   span=a["callable"]["entire_original_span"];need(span==ident(relocation["original_span"])and pin(relocation["original_span"]["whole_utf8"].encode())==span and body.count(relocation["original_span"]["whole_utf8"].encode())==1,"entire original contiguous semantic block")
   printed=[json.loads(line)for line in so.splitlines()]
   need(len(printed)==4 and [r["three_group_phase"]for r in printed[:-1]]==a["phases"],"complete three-group phase stream")
   need([r["name"]for r in a["phases"]]==["full_original_adjoint1115_legacy745_executed","full_original_integer_getter4640_and3_executed","full_original_client160_480_each_and_all_negatives_executed"],"all original group populations reached")
   need(printed[-1]["status"]==a["status"]and ro(printed[-1]["actual"]["path"],printed[-1]["actual"])==ar,"complete child final summary")
   for r in(a["initial_memory"],a["final_memory"],w["memory_at_launch"],w["memory_at_collection"]):
    need(type(r["peak_bytes"])is int and r["peak_bytes"]<=2147483648 and r["events"]["oom_kill"]==0,"recorded original memory peak and oom-kill check")
   need(a["result"]==entry["result"],"entire child result descriptor")
   for r in entry["complete_result_artifacts"]:ro(r["path"],r)
  else:
   need(a["status"]=="PASS_ORIGINAL_GRAPH40_AND4_SAME_SOURCE_CGROUP","complete original graph group")
   need(a["original_model"]==dict(path=str(out/"graph-model/model-controls-v1/MODEL.py"),**pin(sf["GRAPH_MODEL.original.py"]))and a["original_argv"]==l["original_model_argv"],"complete original graph program and CLI")
  return a,w,l
 graph_a,graph_w,graph_l=recorded_child("graph")
 three_a,three_w,three_l=recorded_child("three")
 owner_result=result(core["owner"]["result"])
 def record_owner(base,spec,vm,snapshot,wire,named):
  need(pin(base)==owner_result["runtime"]and pin(spec)==owner_result["spec"],"actual full Owner baseline and effective specification")
  need(vm==sf["SOURCE_MODEL.original.py"]and snapshot==sf["ACTUAL_CASE991_SNAPSHOT.json"]and wire==sf["ACTUAL_CASE991_WIRE.json"]and named==sf["ACTUAL_NAMED_CASES.json"],"unchanged complete original Owner input population")
  v=copy.deepcopy(owner_result)
  for order in range(2):
   for event in range(2):
    row=v["lifecycles"][order]["events"][event]["descriptors84"]
    need(set(row)=={"3","4"}and all(type(row[n])is list and len(row[n])==84 for n in row),"only four known integer-key serialization locations")
    v["lifecycles"][order]["events"][event]["descriptors84"]={int(n):row[n]for n in row}
  need(enc(v)==enc(owner_result),"lossless exact integer-key representation for original postconditions")
  return v
 def record_adjoint(base,spec,vm):
  v=result(core["adjoint"]["result"])["current"]
  need(pin(base)==v["runtime"]and pin(spec)==v["spec"]and vm==sf["READ_MODEL.multi.py"],"actual original adjoint complete inputs")
  return v
 def record_getter(spec,vm):
  need(spec.encode()==sf["component/HIA_PATCH_SPEC.json"]and vm.encode()==sf["component/FROZEN_HIA_VM.py"],"actual original getter complete inputs")
  return result(core["integer_getter"]["result"])
 def record_client(spec,fields,selected,output):
  need(spec.encode()==ro(core["client_diagnostics"]["effective_spec"]["path"],core["client_diagnostics"]["effective_spec"]),"complete actual client specification")
  prep=json.loads(sf["component/inputs/diagnostics160/REPORT.json"])
  original_fields=Core.unpack(sf["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
  original_selected=Core.unpack(sf["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
  need(fields.encode()==original_fields and ro(selected["path"],selected)==original_selected and Path(output)==out/"client-diagnostics-model","all original client references and output identity")
  v=result(core["client_diagnostics"]["result"]);return enc(v["current"]),v["counts"],v["current_module_changes"]
 Core.record_owner=record_owner;Core.record_adjoint=record_adjoint;Core.record_getter=record_getter;Core.record_client=record_client
 class RecordedGraphTask(Core.GraphTask):
  def __init__(self,ctx,after_rows,ff,rr,oo,read_arg,put_arg,packed_arg,mark):
   self.read=ro;self.put=same_put;self.packed=same_packed;self.root=Path(oo)/"graph-model";self.after_rows=after_rows;self.collected=True
   self.child_source_path=C/"GRAPH_GROUP_CHILD.py";self.child_raw=fixed["GRAPH_GROUP_CHILD.py"]
   self.observation_path=C/"GRAPH_ISOLATED_ORIGINAL_PROOF.json";self.observation_raw=fixed["GRAPH_ISOLATED_ORIGINAL_PROOF.json"]
   self.original_model=ff["GRAPH_MODEL.original.py"];self.graph_spec=ff["GRAPH_SPEC.json"]
   self.graph_program=same_put(self.root/"model-controls-v1/MODEL.py",self.original_model)
   self.cg=graph_a["initial_cgroup"];self.launch=graph_l;self.wait_pin=core["graph_lifecycle"]["child"]["wait4"];self.receipt=None
   GS=json.loads(self.graph_spec);ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
   need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed original request method")
   self.baseline_rows={g:{}for g,_,_ in Core.GROUPS};self.baseline_rows["source82"]=copy.deepcopy(after_rows["source82"]);self.graph_relations=[]
   for g,directory,_ in Core.GROUPS:
    if g=="source82":continue
    for n,b in ctx["after"][g].items():
     a=once(b,ga,gb)if n=="heptatorch/_tensor.py"else b
     if n=="heptatorch/_tensor.py":
      need(once(a,gb,ga)==b,"whole current graph method inverse")
      self.graph_relations.append(dict(role=g,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),only_graph_request_243_to638_changed=True,all_current_FP8_and_diagnostic_methods_retained=True))
     self.baseline_rows[g][n]=same_put(self.root/"baseline"/directory/n,a)
   support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**ctx["counts"],limits=dict(ctx["M"].LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
   self.support_raw=enc(support);same_put(self.root/"CURRENT_PHYSICAL_SUPPORT_INDEX.json",self.support_raw)
  def wait(self,cancel=False):
   need(not cancel,"record verifier never terminates source children");return graph_w
  def cleanup(self):pass
 class RecordedThreeGroupTask:
  def __init__(self,call,*args):
   self.call=call;self.receipt=core["three_group_execution"];self.collected=False
  def complete(self):
   value=self.call(lambda name:None)
   need(enc(value)==ro(three_a["result"]["path"],three_a["result"]),"complete eight three-group products recomputed from original records")
   self.collected=True;return value
  def cleanup(self):pass
 Core.RecordedGraphTask=RecordedGraphTask;Core.RecordedThreeGroupTask=RecordedThreeGroupTask
 semantic=context["fp8"]["source82"]["tools/current_runtime/source/runtime.hepta"]
 recomputed=Core.verify(context,semantic,{g:I[g]for g,_,_ in Core.GROUPS},sf,root,out,ro,same_put,same_packed,lambda name:None)
 need(enc(recomputed)==core_raw,"entire recorded five-group aggregate and all original postconditions")
 for n,b in sf.items():need(ro(root/n,pin(b))==b,"all35 original semantic inputs unchanged")
 return dict(status="PASS_COMPLETE_ACTUAL_FIVE_GROUP_RECORDS_AND_ORIGINAL_POSTCONDITIONS",source_actual=SC["source_authority"],full_source_report=SC["semantic_report"],complete_source_qualification_comes_from_original_actual=True,all_original_populations_fully_read=True,all_source_spec_inverses_recomputed=True,all_original_complete_result_postconditions_recomputed=True,record_adapter=SC["record_core"],record_adapter_inverse=SC["record_core_inverse"],HIA_executed=False,models_reexecuted=False,compiler_executed=False,native_executed=False)
