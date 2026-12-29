"""Exact V4b/V5 scheduling and terminal collection controls; no new SOURCE or HIA execution."""
import ast,collections,copy,hashlib,json,os,types
from pathlib import Path
EXPECTED_V4B_MANIFEST={"bytes":71414,"sha256":"aad4a3271f05e53b93172011eeb9920c1411e9ce3fea7eaee287848b3b14b8e5"}
EXPECTED={"SOURCE.py":{"bytes":46957,"sha256":"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"},"FULL_SEMANTIC_CORE.py":{"bytes":50756,"sha256":"648915ea7217d1ca42a07a9c1d54a958622c00f9d5ea050a6628dd659629c36a"},"QUERY_GROUP_TASK.py":{"bytes":12537,"sha256":"da8406cec21fb5b7f50213cd2bf32d1cdf6cd4629e2641ec0282df290f809901"},"GRAPH_GROUP_CHILD.py":{"bytes":4731,"sha256":"6a14105609547be009a0081053af45ecd769501f061abae322329afc17ce120a"},"CORE_GROUP_TASK.py":{"bytes":31594,"sha256":"8103347103c6e6fc004f5204e112629cdcf5e98128f3eed65c702e26ed8fcd60"},"RUN_SOURCE.py":{"bytes":25465,"sha256":"f3d67e1a09bc88c1f3f6274d1850bcdecf9965aefa5c20d4257cd3d0a3259611"},"RUN_SOURCE_INPUTS.json":{"bytes":1658,"sha256":"278c602c191f4917773fedfd05872f65ab4bfd141cf183897bdcc1d511899a5e"}}
EXPECTED_HELPER={"bytes":3707,"sha256":"f5d416360eae24c1be6d9f53381b7d7d46842e35ff2698c1a1fa28e637b796a4"}
EXPECTED_METHODS={"bytes":1762,"sha256":"e1676e3bb1d55e924c320a8eedb0d59057c5d06fc0212f8518f1c3e93f4671f8"}
ORIGINAL_ROOT={"bytes":25905,"sha256":"7cdf94fdf019cb06039f8bec2f7dc089218bb9b6f9786cec85de4f8d66b09748"}
D=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1")
NAMES=tuple(EXPECTED)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def dump(n):return ast.dump(n,include_attributes=False)
def functions(raw):return {n.name:n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def calls(raw):return collections.Counter(dump(n)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need")
def method_nodes(raw):
 cls=[n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name=="CoreGroupTask"]
 need(len(cls)==1,"one whole original Core controller")
 return {n.name:n for n in cls[0].body if isinstance(n,ast.FunctionDef)}
def shape(before,after,old_core,new_core,root):
 need(pin(after)==EXPECTED["SOURCE.py"]and pin(new_core)==EXPECTED["CORE_GROUP_TASK.py"],"whole reviewed current scheduling and collection controllers")
 a=functions(before);z=functions(after)
 need(set(a)==set(z)and all(dump(a[n])==dump(z[n])for n in a if n!="main"),"every original source helper/read/final587 function unchanged")
 need(not(calls(before)-calls(after))and not(calls(old_core)-calls(new_core)),"all original source and collector predicates retained")
 old_methods=method_nodes(old_core);new_methods=method_nodes(new_core)
 need(set(new_methods)==set(old_methods)|{"collection_plan","_complete_original"},"only original collector rename and bounded wrapper/plan methods")
 renamed=copy.deepcopy(new_methods["_complete_original"]);renamed.name="complete"
 need(dump(renamed)==dump(old_methods["complete"]),"entire original Core collector body unchanged")
 for n,node in old_methods.items():
  if n!="complete":need(dump(node)==dump(new_methods[n]),"all original process gate/wait/cleanup method bodies unchanged "+n)
 text=new_core.decode();start=text.index("def collection_key(");end=text.index("class CoreGroupTask:",start)
 need(pin(text[start:end].encode())==EXPECTED_HELPER,"complete four-pending collection reader")
 start=text.index(" def collection_plan(");end=text.index(" def cleanup(",start)
 need(pin(text[start:end].encode())==EXPECTED_METHODS,"complete original-collector wrapper and77-call planner")
 text=after.decode()
 order=["query_result=query_task.complete()","root_inverse=RC.inverse(C,root_joint,index)","core_result,projection_pin=core_task.complete()",'R.update(full_original_semantic_core_reexecuted=True','index.update(dict(schema="r47.e09.complete-source-index.v1"','root_inverse_pin=packed(out/"COMPLETE_ROOT110_INVERSE.json.zlib"',"final_jobs=final_readback_plan(**final_values)","final_readback(final_reads.read,**final_values)",'index_pin=put(out/"STATIC_SOURCE_INDEX.json",index)']
 need(all(text.count(s)==1 for s in order)and [text.index(s)for s in order]==sorted(text.index(s)for s in order),"one original collection each; final587 after all models and comparisons; final admission after complete readback")
 for expression in("C.full_inverse(context,physical_parent_index)",'JI.inverse(joint,root_joint["parent_index"])',"RC.inverse(C,root_joint,index)"):
  need(text.count(expression)==before.decode().count(expression)==1,"each original whole inverse called exactly once")
 oldmain=a["main"];newmain=z["main"]
 old_assign=[n for n in ast.walk(oldmain)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="index"for t in n.targets)]
 new_update=[n for n in ast.walk(newmain)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=="index"and n.func.attr=="update"and n.args]
 need(len(old_assign)==len(new_update)==1 and len(new_update[0].args)==1 and dump(old_assign[0].value)==dump(new_update[0].args[0]),"entire original model-qualified final index construction retained")
 new_initial=[n for n in ast.walk(newmain)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="index"for t in n.targets)]
 expected_initial=ast.parse("index={g:after_rows[g]for g,_,_ in GROUPS}").body[0]
 need(len(new_initial)==1 and dump(new_initial[0])==dump(expected_initial),"early inverse index contains only actual physical110 rows")
 def proof_nodes(main):
  nodes=[n.value for n in ast.walk(main)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="proof_rows"for t in n.targets)]
  need(len(nodes)==1 and isinstance(nodes[0],ast.Dict),"one complete original proof map")
  return {k.value:v for k,v in zip(nodes[0].keys,nodes[0].values)}
 oldproof=proof_nodes(oldmain);newproof=proof_nodes(newmain);need(set(oldproof)==set(newproof),"complete original proof membership")
 moved={"COMPLETE_110_COMPOSITION.json":"composition_pin","COMPLETE_QUERY110_INVERSE.json.zlib":"query_inverse_pin","COMPLETE_110_INVERSE.json.zlib":"inverse_pin","PROJECTION_NEGATIVE_CONTROLS.json":"projection_negative_pin"}
 for k,n in moved.items():
  assigned=[v.value for v in ast.walk(newmain)if isinstance(v,ast.Assign)and any(isinstance(t,ast.Name)and t.id==n for t in v.targets)]
  need(len(assigned)==1 and isinstance(newproof[k],ast.Name)and newproof[k].id==n and dump(assigned[0])==dump(oldproof[k]),"same complete durable proof expression moved into Owner wait "+k)
 for k in set(oldproof)-set(moved):need(dump(oldproof[k])==dump(newproof[k]),"original unmoved complete proof "+k)
 need(pin(root)==ORIGINAL_ROOT,"entire original root inverse implementation")
 root_functions=functions(root);inv=root_functions["inverse"]
 used=[n for n in ast.walk(inv)if isinstance(n,ast.Name)and n.id=="index"and isinstance(n.ctx,ast.Load)]
 need(len(used)==2,"original inverse only checks physical rows and retains its index object")
 need(any(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="groups_equal_pins"and any(isinstance(x,ast.Name)and x.id=="index"for x in n.args)for n in ast.walk(inv)),"original physical row comparison retained")
 need(any(isinstance(n,ast.keyword)and n.arg=="after_index"and isinstance(n.value,ast.Name)and n.value.id=="index"for n in ast.walk(inv)),"same final index object retained inside complete root inverse")
 return dict(all_original_need_calls_retained=True,all_original_helpers_unchanged=True,original_collector_method_AST_identical=True,original_wait_authorize_cleanup_AST_identical=True,original_query_collector_called_once=True,original_core_collector_called_once=True,all587_reads_after_complete_models_and_comparisons=True,all_original_proof_expressions_and_final_index_fields_retained=True,root_inverse_early_metadata_has_no_qualification=True)
def protocol(S,T,out):
 root=out/"collection77-control-fixtures";root.mkdir(exist_ok=False);fixtures=[]
 for i in range(4):
  p=root/("part"+str(i)+".bin");b=bytes([i,255-i,0,128])*9
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(S.read(p)==b,"whole actual immutable collection fixture");fixtures.append((p,b))
 jobs=[(fixtures[i%4][0],)if i%3==0 else(fixtures[i%4][0],dict(path=str(fixtures[i%4][0]),**pin(fixtures[i%4][1])))for i in range(77)]
 with T.OrderedCollectionReads(S.read,jobs)as reader:
  for i,args in enumerate(jobs):need(reader.read(*args)==fixtures[i%4][1],"all77 whole original-reader fixture results")
 positive=reader.report();negative=[]
 def reject(name,work):
  try:work()
  except(AssertionError,KeyError)as e:negative.append(dict(name=name,rejected=True,error=str(e)));return
  raise AssertionError("unrejected collection boundary "+name)
 def mismatch(mode):
  with T.OrderedCollectionReads(S.read,jobs)as r:
   if mode=="path":r.read(fixtures[1][0])
   elif mode=="arity":r.read(jobs[0][0],pin(fixtures[0][1]))
   elif mode=="expected":
    r.read(*jobs[0]);r.read(jobs[1][0],dict(jobs[1][1],sha256="f"*64))
   elif mode=="early_exit":r.read(*jobs[0])
   elif mode=="premature_report":r.report()
   elif mode=="unconsumed_last":
    for args in jobs[:-1]:r.read(*args)
   elif mode=="double_enter":r.__enter__()
   else:raise AssertionError("unknown protocol case")
 for mode in("path","arity","expected","early_exit","premature_report","unconsumed_last","double_enter"):reject(mode,lambda mode=mode:mismatch(mode))
 reject("short_population",lambda:T.OrderedCollectionReads(S.read,jobs[:-1]))
 reject("read_after_join",lambda:reader.read(*jobs[0]))
 def bad_hash():
  changed=copy.deepcopy(jobs);changed[1]=(changed[1][0],dict(changed[1][1],sha256="f"*64))
  with T.OrderedCollectionReads(S.read,changed)as r:
   r.read(*changed[0]);r.read(*changed[1])
 reject("original_full_identity_failure",bad_hash)
 def changed_arguments():
  changed=copy.deepcopy(jobs);r=T.OrderedCollectionReads(S.read,changed);changed[1][1]["sha256"]="f"*64
  with r:r.read(*changed[0]);r.read(*changed[1])
 reject("changed_scheduled_arguments",changed_arguments)
 failed=None
 def callback_failure():
  nonlocal failed
  def fail(*args):raise AssertionError("explicit original reader failure")
  with T.OrderedCollectionReads(fail,jobs)as r:
   failed=r;r.read(*jobs[0])
 reject("original_callback_failure",callback_failure)
 need(failed.closed and not failed.completed and all(f.done()for f in failed.pending.values()),"all workers joined after original reader exception")
 need(len(negative)==12,"all twelve original read and scope rejections")
 return dict(positive=positive,negative=negative,all_exception_workers_joined=True,scope="Only77 actual reads of independent immutable fixtures; no SOURCE/HIA qualification")
def captured_collectors(S,Old,New,out):
 root=D/"proposal-v4b/core-group-child"
 a_raw=S.read(root/"ACTUAL.json",dict(bytes=6242,sha256="a3f69dd7fb7c166bf31eb529c55a4c69d149b3853722fd3050fc618ced52da81"));a=S.parse(a_raw)
 q_raw=S.read(a["input"]["path"],a["input"]);q=S.parse(q_raw);wait_raw=S.read(root/"WAIT4.json",dict(bytes=2576,sha256="7815ec161ac756bf04100aec8668d1e63e9894e3f25098051418d5637d7453bf"))
 fixed={n:S.read(r["path"],r)for n,r in q["all35_original_inputs"].items()}
 observed={"old":[],"new":[]};saved={}
 def construct(cls,role):
  t=object.__new__(cls);t.root=root;t.fixed=fixed;t.fixed_root=D/"controls-v4b/semantic_core";t.receipt=None
  for n,r in q["all35_original_inputs"].items():need(str(t.fixed_root/n)==r["path"],"exact captured original model input path")
  def observed_read(*args):
   b=S.read(*args);observed[role].append(dict(call=New.collection_key(args),result=pin(b)));return b
  t.read=observed_read;t.cg=q["parent_cgroup"];t.parent_pid=a["ppid"];t.pid=a["pid"];t.input_pin=a["input"];t.launch_pin=a["launch"]
  t.controller_path=Path(q["controller"]["path"]);t.controller_raw=S.read(t.controller_path,q["controller"])
  t.core_path=Path(q["core"]["path"]);t.core_raw=S.read(t.core_path,q["core"])
  t.source_path=Path(q["source"]["path"]);t.source_raw=S.read(t.source_path,q["source"]);t.qraw=q_raw
  t.expected_semantic=q["expected_semantic_runtime"];t.expected_core_physical=q["core_physical_runtime"]
  t.grant=a["gate"];t.grant_raw=S.read(t.grant["path"],t.grant);t.authorized=True;t.collected=True
  t.wait_result=S.parse(wait_raw);t.wait_pin=dict(path=str(root/"WAIT4.json"),**pin(wait_raw))
  t.wait=lambda cancel=False:t.wait_result
  def captured_put(path,value):
   need(role=="new"and Path(path)==root/"COLLECTION_READBACK.json","only new isolated readback proof redirected; old artifacts remain untouched")
   body=enc(value);p=out/"CAPTURED_V4B_COLLECTION_READBACK.json"
   with p.open("xb")as f:f.write(body);f.flush();os.fsync(f.fileno())
   need(S.read(p)==body,"complete isolated captured proof")
   saved["proof"]=value;saved["descriptor"]=dict(path=str(p),**pin(body));return saved["descriptor"]
  t.put=captured_put;return t
 old=construct(Old.CoreGroupTask,"old");new=construct(New.CoreGroupTask,"new")
 old_result=old.complete();new_result=new.complete()
 need(enc(old_result)==enc(new_result),"entire original/current captured collector return")
 extra=new.receipt.pop("ordered_collection_readback");need(extra==saved["descriptor"]and enc(old.receipt)==enc(new.receipt),"all original captured receipt fields and ordered complete artifacts unchanged")
 rows=saved["proof"]["rows"]
 need(len(observed["old"])==77 and observed["old"]==[dict(call=r["call"],result=r["result"])for r in rows],"all77 original logical reads and complete result identities preserved")
 need(len(observed["new"])==80,"three read-only planning inputs plus all77 fresh original reads")
 return dict(scope="Captured V4b terminal artifacts only; wait4/process identity is frozen historical test data, no new model or collector execution receipt.",original_return=pin(enc(old_result)),new_return=pin(enc(new_result)),original_receipt=pin(enc(old.receipt)),new_receipt_without_new_readback=pin(enc(new.receipt)),all_original_fields_equal=True,logical_reads=77,extra_fresh_planning_reads=3,readback=extra,original_dynamic_wait_replayed=False,SOURCE_executed=False,HIA_executed=False)
def ordered_dependency(EC,original_checker,source,core,task):
 node,raw=EC.function(original_checker,"dependency");current=copy.deepcopy(node)
 assigns=[n for n in current.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="markers"]
 need(len(assigns)==1 and isinstance(assigns[0].value,ast.List),"one complete original dependency action list")
 values=assigns[0].value.elts
 need(len(values)==9 and all(isinstance(n,ast.Constant)and isinstance(n.value,str)for n in values),"entire original nine dependency markers")
 need(values[5].value=="core_result,projection_pin=core_task.complete()"and values[6].value=="query_result=query_task.complete()","only original adjacent terminal collector markers move")
 values[5],values[6]=values[6],values[5]
 position=current.body.index(assigns[0]);expected=copy.deepcopy(current);expected.body[position]=copy.deepcopy(node.body[position])
 need(dump(expected)==dump(node),"all dependency statements except the one complete marker order retained")
 newraw=ast.unparse(current).encode()
 need(calls(raw)==calls(newraw),"every original dependency predicate AST unchanged")
 env=dict(EC.__dict__);exec(compile(ast.fix_missing_locations(ast.Module(body=[current],type_ignores=[])),"exact-v5-terminal-collection-order","exec"),env)
 result=env["dependency"](source,core,task)
 return dict(original_predicates=result,original_dependency=pin(raw),current_dependency_AST=dump(current),original_dependency_AST=dump(node),only_two_completed_collection_markers_swapped=True,all_original_gate_authority_wait_cleanup_and_final_readback_predicates_retained=True)
def final_accounting(files,virtual):
 raw=(D/"proposal-v4b/COMPLETE_INITIAL_READBACK.json").read_bytes()
 need(pin(raw)==dict(bytes=440598,sha256="60c388ca6b595710bc3e9fd6b86168d3a474a3c000132455c0bc4a087748eca0"),"whole frozen actual566 read record")
 initial=json.loads(raw);need(initial["controller"]==pin(virtual["SOURCE.py"])and initial["logical_reads"]==566 and initial["status"]=="PASS_ALL566_ORIGINAL_INITIAL_READS","exact captured current original566 input record")
 populations={"semantic35":35,"query163":163,"root12":12,"component26":26,"donor_source82":82,"donor_client14":14,"donor_canonical_client14":14,"physical_source82":82,"physical_client14":14,"physical_canonical_client14":14,"candidate110":110}
 need([b["scope"]for b in initial["batches"]]==list(populations),"all eleven complete original input roles")
 rows=[]
 def add(role,before,after=None):
  rows.append(dict(role=role,before=before,after=before if after is None else after))
 for batch in initial["batches"]:
  need(batch["logical_reads"]==populations[batch["scope"]]and len(batch["rows"])==populations[batch["scope"]],"complete original read population")
  for i,row in enumerate(batch["rows"]):
   need(row["index"]==i and row["call"]["arity"]==2 and row["result"]=={k:row["call"]["expected"][k]for k in("bytes","sha256")},"whole original fixed read identity")
   add(batch["scope"],row["result"])
 for n in("ROOT_INTEGRATION.py","ROOT_INPUTS.json","FULL_SEMANTIC_CORE.py","FULL_SEMANTIC_INPUTS.json","FULL_SEMANTIC_CONTRACT.json","CORE_GROUP_TASK.py","FP8_QUERY_INTEGRATION.py","QUERY_PHYSICAL_GATE.py","QUERY_GROUP_TASK.py","QUERY_FIXED_INPUTS.json"):
  add(n,pin(virtual[n]),pin(files[n]))
 add("physical_parent_index",dict(bytes=43784,sha256="ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"))
 add("base_index",dict(bytes=38888,sha256="ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"))
 for n in("MODEL_BINDING_CHECK.py","MODEL_SOURCE_INPUTS.json","SEMANTIC_OBLIGATIONS.json"):
  need(files[n]==virtual[n],"unchanged original final control")
  add(n,pin(files[n]))
 model=json.loads(files["MODEL_SOURCE_INPUTS.json"])
 for n in("modeled_index_fixed","modeled_index_original"):add(n,{k:model["physical_index"][k]for k in("bytes","sha256")})
 obligation=json.loads(files["SEMANTIC_OBLIGATIONS.json"])
 for n,r in obligation["historical_source_evidence"].items():add("history_"+n,{k:r[k]for k in("bytes","sha256")})
 for n in("component/LOCK.json","component/MANIFEST.json"):
  need(files[n]==virtual[n],"whole original component closure")
  add(n,pin(files[n]))
 need(len(rows)==587 and sum(r["before"]["bytes"]for r in rows)==111441150,"complete original V4b587 actual byte sum")
 changed=[r for r in rows if r["before"]!=r["after"]]
 need([r["role"]for r in changed]==["FULL_SEMANTIC_CORE.py","CORE_GROUP_TASK.py","QUERY_GROUP_TASK.py"],"only three current controller identities changed in complete587 population")
 return dict(logical_reads=587,all_original_roles_retained=True,original_V3_literal=111441146,exact_V4b_total_bytes=111441150,V4b_metadata_correction_bytes=4,current_total_bytes=sum(r["after"]["bytes"]for r in rows),changed_control_rows=changed,whole_rows=rows)
def verify(files,prior,EC,FC,IC,out):
 old_manifest=files["wait_overlap_v5/CONTROL_MANIFEST.v4b.original.json"];need(pin(old_manifest)==EXPECTED_V4B_MANIFEST,"whole exact V4b control manifest")
 index=json.loads(old_manifest);virtual={n:files[n]for n in index["files"]};virtual["CONTROL_MANIFEST.json"]=old_manifest;inverses={}
 for name in NAMES:
  old,current,report=EC.inverse(files["wait_overlap_v5/"+name+".WHOLE_INVERSE.json"])
  need(current==files[name]and pin(current)==EXPECTED[name],"whole reviewed V5 endpoint "+name);virtual[name]=old;inverses[name]=report
 need(len(virtual)==437 and all(pin(virtual[n])==r for n,r in index["files"].items()),"all437 exact V4b controls restored")
 oldq=json.loads(virtual["RUN_SOURCE_INPUTS.json"]);newq=json.loads(files["RUN_SOURCE_INPUTS.json"]);oldu=oldq["stage"]["unit"];newu=newq["stage"]["unit"]
 invocation=IC.invocation_protocol(files,newq,out,oldq)
 for name in("QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py"):need(files[name].replace(newu.encode(),oldu.encode())==virtual[name],"entire original model child controller except new invocation "+name)
 core=files["FULL_SEMANTIC_CORE.py"].replace(newu.encode(),oldu.encode())
 newpin=json.dumps(pin(files["GRAPH_GROUP_CHILD.py"]),separators=(",",":")).encode();oldpin=json.dumps(pin(virtual["GRAPH_GROUP_CHILD.py"]),separators=(",",":")).encode()
 need(core.count(newpin)==1 and core.replace(newpin,oldpin)==virtual["FULL_SEMANTIC_CORE.py"],"all original model/factory code unchanged")
 current_shape=shape(virtual["SOURCE.py"],files["SOURCE.py"],virtual["CORE_GROUP_TASK.py"],files["CORE_GROUP_TASK.py"],files["ROOT_INTEGRATION.py"])
 accounting=final_accounting(files,virtual)
 oldtotal=b"==111441146 and r[";newtotal=("=="+str(accounting["current_total_bytes"])+" and r[").encode()
 need(virtual["RUN_SOURCE.py"].count(oldtotal)==1 and files["RUN_SOURCE.py"].count(newtotal)==1,"exact full587 byte sum follows current controller byte identities")
 normalized_runner=files["RUN_SOURCE.py"].replace(newtotal,oldtotal,1)
 need(not(calls(virtual["RUN_SOURCE.py"])-calls(normalized_runner)),"every original outer predicate retained after exact reversible byte-count metadata normalization")
 S=module("_wait_overlap_current_source",files["SOURCE.py"],out/"SOURCE.py")
 T=module("_wait_overlap_current_core",files["CORE_GROUP_TASK.py"],out/"CORE_GROUP_TASK.py")
 Old=module("_wait_overlap_prior_core",virtual["CORE_GROUP_TASK.py"],out/"CORE_GROUP_TASK.v4b.py")
 need(S.FULL_CORE==pin(files["FULL_SEMANTIC_CORE.py"])and S.CORE_TASK==pin(files["CORE_GROUP_TASK.py"])and S.QUERY_TASK==pin(files["QUERY_GROUP_TASK.py"]),"all actual source dependencies")
 dependency=ordered_dependency(EC,files["EARLY_CORE_CONTROL_CHECK.py"],files["SOURCE.py"],files["FULL_SEMANTIC_CORE.py"],files["CORE_GROUP_TASK.py"])
 proto=protocol(S,T,out);captured=captured_collectors(S,Old,T,out);negative=[]
 mutations=[("remove_original_final_tail",files["SOURCE.py"].replace(b"final_readback(final_reads.read,**final_values)",b"pass",1),files["CORE_GROUP_TASK.py"]),("reassign_final_index_breaks_original_inverse_binding",files["SOURCE.py"].replace(b"index.update(dict(schema=",b"index = dict(schema=",1),files["CORE_GROUP_TASK.py"]),("remove_original_query_collection",files["SOURCE.py"].replace(b"query_result=query_task.complete()",b"query_result={}",1),files["CORE_GROUP_TASK.py"]),("remove_original_reader_NOFOLLOW",files["SOURCE.py"].replace(b"os.O_RDONLY|os.O_NOFOLLOW",b"os.O_RDONLY",1),files["CORE_GROUP_TASK.py"]),("remove_original_collector_predicate",files["SOURCE.py"],files["CORE_GROUP_TASK.py"].replace(b'need(self.authorized and waited["exit_code"]==0',b'need(True or self.authorized and waited["exit_code"]==0',1)),("increase_pending_read_limit",files["SOURCE.py"],files["CORE_GROUP_TASK.py"].replace(b"self.maximum_pending<=4",b"self.maximum_pending<=5",1)),("remove_worker_join",files["SOURCE.py"],files["CORE_GROUP_TASK.py"].replace(b"self.pool.shutdown(wait=True,cancel_futures=True)",b"self.pool.shutdown(wait=False,cancel_futures=True)",1)),("change_original_collector_read_order",files["SOURCE.py"],files["CORE_GROUP_TASK.py"].replace(b"self._complete_original()",b"self._complete_original();self._complete_original()",1))]
 for name,source,task in mutations:
  need(source!=files["SOURCE.py"]or task!=files["CORE_GROUP_TASK.py"],"effective complete mutation "+name)
  try:shape(virtual["SOURCE.py"],source,virtual["CORE_GROUP_TASK.py"],task,files["ROOT_INTEGRATION.py"])
  except(AssertionError,ValueError,SyntaxError)as e:negative.append(dict(name=name,rejected=True,error=str(e),source=pin(source),core_task=pin(task)));continue
  raise AssertionError("unrejected complete scheduling mutation "+name)
 need(len(negative)==8,"all eight scheduling and original collector safety mutations")
 legacy=IC.verify(virtual,prior,EC,FC,out)
 return dict(schema="r47.e09.owner-wait-overlap-and-core-collection-controls.v5",status="PASS_EXACT_ORIGINAL_PROOFS_AND77_COLLECTION_READS",whole_v4b_manifest=EXPECTED_V4B_MANIFEST,prior_virtual437_all_byte_identical=True,inverses=inverses,current_shape=current_shape,current_dependency=dependency,final587_byte_accounting=accounting,invocation_protocol=invocation,collection_protocol=proto,captured_original_current_collector=captured,mutations=negative,original_v4b=legacy,all_original_models_and_populations_unchanged=True,original180_seconds_and2GiB_unchanged=True,final587_after_models_unchanged=True,actual_HIA=False,actual_SOURCE=False,actual_native=False)
