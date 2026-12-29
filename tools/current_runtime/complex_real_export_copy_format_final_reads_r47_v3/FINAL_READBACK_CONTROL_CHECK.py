"""Verify the exact V2->V3 read-scheduling layer and replay the unchanged early-Core control checks."""
import ast,copy,hashlib,json,os,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def function(raw,name):
 rows=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(rows)==1,"one whole controller function "+name);return rows[0]
def dump(body):return[ast.dump(n,include_attributes=False)for n in body]
def current_tail_shape(before,after):
 old=before.decode();a=old.index('  phase="final complete input/output readback"');z=old.index('  index_pin=put(out/"STATIC_SOURCE_INDEX.json"',a)
 tail=old[a:z].encode();need(pin(tail)==dict(bytes=2662,sha256="2dc132dcaa820add2b962097047119646443e5e220797413531fc5c7c6e2f26e"),"entire exact original tail")
 old_ast=ast.parse("\n".join(l[2:]if l else l for l in tail.decode().splitlines())+"\n")
 moved=function(after,"final_readback");need(dump(moved.body)==dump(old_ast.body[1:]),"all original final-read statements and comparisons unchanged")
 need(moved.args.args[0].arg=="read"and not moved.args.defaults and moved.args.vararg is None and moved.args.kwarg is None,"only explicit original-read callback parameter")
 need(ast.dump(function(before,"read"),include_attributes=False)==ast.dump(function(after,"read"),include_attributes=False),"entire original stable-byte reader unchanged")
 main=function(after,"main");tree=ast.parse(after)
 invocations=[n for n in ast.walk(main)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="final_readback"]
 need(len(invocations)==1 and len(invocations[0].args)==1 and ast.dump(invocations[0].args[0],include_attributes=False)=="Attribute(value=Name(id='final_reads', ctx=Load()), attr='read', ctx=Load())"and len(invocations[0].keywords)==1 and invocations[0].keywords[0].arg is None and isinstance(invocations[0].keywords[0].value,ast.Name)and invocations[0].keywords[0].value.id=="final_values","one complete original-tail invocation with ordered original reader")
 scopes=[n for n in ast.walk(main)if isinstance(n,ast.With)and any(isinstance(i.context_expr,ast.Call)and isinstance(i.context_expr.func,ast.Attribute)and i.context_expr.func.attr=="OrderedFinalReads"for i in n.items)]
 need(len(scopes)==1 and invocations[0]in list(ast.walk(scopes[0])),"complete original tail inside joined four-read scope")
 c=scopes[0].items[0].context_expr
 need(ast.dump(c,include_attributes=False)=="Call(func=Attribute(value=Name(id='FINAL_READS', ctx=Load()), attr='OrderedFinalReads', ctx=Load()), args=[Name(id='read', ctx=Load()), Name(id='final_jobs', ctx=Load())], keywords=[])","actual unchanged original reader enters scheduler")
 vals=[n.value for n in ast.walk(main)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="final_values"for t in n.targets)]
 need(len(vals)==1 and isinstance(vals[0],ast.Call)and isinstance(vals[0].func,ast.Name)and vals[0].func.id=="dict"and not vals[0].args,"one explicit current expected-value mapping")
 names=[x.arg for x in moved.args.args[1:]]
 need([k.arg for k in vals[0].keywords]==names and all(isinstance(k.value,ast.Name)and k.value.id==k.arg for k in vals[0].keywords),"all original live expected values passed without projection")
 need([x.arg for x in function(after,"final_readback_plan").args.args]==names,"read plan receives the same complete live values")
 s=after.decode()
 markers=['mark("all_original_query_models_and_complete_child_collected")','phase="final complete input/output readback"','with FINAL_READS.OrderedFinalReads(read,final_jobs)as final_reads:',"final_readback(final_reads.read,**final_values)","final_readback_record=final_reads.report()", 'index_pin=put(out/"STATIC_SOURCE_INDEX.json",index)']
 need(all(s.count(x)==1 for x in markers)and [s.index(x)for x in markers]==sorted(s.index(x)for x in markers),"all model children collected before final reads; all reads/comparisons joined before index")
 need(sum(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="read"for n in ast.walk(moved))==24 and sum(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"for n in ast.walk(moved))==16,"all24 read sites and16 original comparison expressions")
 return dict(original_tail=pin(tail),original_stable_reader_unchanged=True,original_comparison_AST_unchanged=True,read_sites=24,comparison_sites=16,explicit_live_names=names,no_original_model_changed=True)
def synthetic_plan(S,H):
 value=b"explicit-synthetic-read-plan";p=pin(value);here=Path("/synthetic-e09-read-plan")
 q=types.SimpleNamespace(base_index=here/"base_index.json",physical_parent_index=here/"physical_parent_index.json")
 env=dict(q=q,here=here,root_dir=here/"root",core_root=here/"core",query_root=here/"query",package=here/"package")
 for n in("root_program","root_input_raw","core_program","core_input_raw","core_contract_raw","core_task_program","query_program","query_gate_program","query_task_program","query_input_raw","physical_parent_raw","ix","model_code","model_input_raw","model_inputs","fixed_model_index","obligation_raw"):env[n]=value
 for field,count,prefix,config in(("root_fixed",12,"r","root_input"),("core_fixed",35,"c","core_config"),("query_fixed",163,"q","query_input")):
  env[field]={prefix+str(i):value for i in range(count)};env[config]={"files":{n:dict(p)for n in env[field]}}
 env["seen"]={str(here/"parent"/str(i)):dict(p)for i in range(220)}
 env["model_inputs"]={"physical_index":dict(path=str(here/"original_modeled_index.json"),**p)}
 env["obligation"]={"historical_source_evidence":{n:dict(file=n+".py",**p)for n in("ef9b","getter32")}}
 env["historical"]={n:value for n in("ef9b","getter32")}
 env["blobs"]={"blob"+str(i):value for i in range(28)}
 env["after_rows"]={};env["root_joint"]={"after":{}}
 for g,d,count in S.GROUPS:
  env["after_rows"][g]={str(i):dict(path=str(here/d/str(i)),**p)for i in range(count)}
  env["root_joint"]["after"][g]={n:value for n in env["after_rows"][g]}
 actual=[]
 def record(*args):actual.append(H.key(args));return value
 S.final_readback(record,**env)
 jobs=S.final_readback_plan(**env);planned=[H.key(tuple(x))for x in jobs]
 need(len(actual)==len(planned)==587 and actual==planned,"all587 complete original call shapes, arities, expected arguments and order")
 return dict(scope="Synthetic bytes exercise exact control flow and call-plan correspondence only; no actual file or model validation is inferred.",logical_reads=587,original_need_comparisons_executed=16,actual_calls=actual,planned_calls=planned),env
def reader_protocol(S,H,out):
 directory=out/"final-read-control-fixtures";directory.mkdir(exist_ok=False)
 values=[]
 for i in range(4):
  path=directory/("original"+str(i)+".bin");raw=bytes([i,255-i,0,128])*8
  with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(S.read(path)==raw,"complete synthetic fixture bytes");values.append((path,raw))
 jobs=[]
 for i in range(587):
  path,raw=values[i%4];jobs.append((path,pin(raw))if i%2==0 else(path,))
 with H.OrderedFinalReads(S.read,jobs)as reader:
  for i,args in enumerate(jobs):need(reader.read(*args)==values[i%4][1],"every complete original-read return")
 positive=reader.report();need(positive["logical_reads"]==587 and positive["maximum_pending"]==4 and positive["all_workers_joined"]is True,"all fixture workers consumed and joined")
 negative=[]
 def reject(name,run):
  try:run()
  except AssertionError as e:negative.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)));return
  raise AssertionError("missing reader rejection "+name)
 def mismatch(mode):
  with H.OrderedFinalReads(S.read,jobs)as r:
   if mode=="arity":r.read(jobs[0][0])
   elif mode=="path":r.read(values[1][0],jobs[0][1])
   elif mode=="expected":r.read(jobs[0][0],dict(jobs[0][1],sha256="0"*64))
   elif mode=="early_exit":r.read(*jobs[0])
   elif mode=="premature_report":r.report()
   else:raise AssertionError("unknown test")
 for name in("arity","path","expected","early_exit","premature_report"):reject(name,lambda name=name:mismatch(name))
 reject("short_population",lambda:H.OrderedFinalReads(S.read,jobs[:-1]))
 def read_failure():
  broken=list(jobs);broken[0]=(jobs[0][0],dict(jobs[0][1],sha256="f"*64))
  with H.OrderedFinalReads(S.read,broken)as r:r.read(*broken[0])
 reject("original_complete_byte_identity_failure",read_failure)
 reject("read_after_join",lambda:reader.read(*jobs[0]))
 need(len(negative)==8,"all eight reader lifecycle/identity rejections")
 return dict(scope="Original stable SOURCE.read on four independent immutable fixtures; each repeated logical call executes afresh.",positive=positive,negative=negative)
def verify(files,prior,EC,out):
 names=("SOURCE.py","FULL_SEMANTIC_CORE.py","QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py","RUN_SOURCE.py","RUN_SOURCE_INPUTS.json","CORE_GROUP_TASK.py")
 old={};direct={};virtual=dict(files);projection=[]
 for name in names:
  before,after,report=EC.inverse(files["final_read_v3/"+name+".WHOLE_INVERSE.json"])
  need(after==files[name],"whole V3 current endpoint "+name);old[name]=before;direct[name]=report
 for name in names[:-1]:
  first=json.loads(files["early_core_v2/"+name+".WHOLE_INVERSE.json"]);second=json.loads(files["final_read_v3/"+name+".WHOLE_INVERSE.json"])
  need(first["after"]==second["before"]and first["before"]["whole_utf8"].encode()==prior[name],"complete V1/V2/V3 chain "+name)
  composed=dict(schema="r47.e09.explicit-two-layer-control-inverse.v3",scope="Only original inverse metadata is composed for the unchanged original verifier; every executable current byte remains unchanged.",before=first["before"],after=second["after"],edits=first["edits"]+second["edits"])
  raw=enc(composed);a,b,r=EC.inverse(raw);need(a==prior[name]and b==files[name],"composed whole inverse byte endpoints "+name)
  virtual["early_core_v2/"+name+".WHOLE_INVERSE.json"]=raw
  projection.append(dict(file=name,original_inverse=pin(files["early_core_v2/"+name+".WHOLE_INVERSE.json"]),current_layer_inverse=pin(files["final_read_v3/"+name+".WHOLE_INVERSE.json"]),composed_inverse=raw.decode(),composed_inverse_pin=pin(raw),all_executable_current_bytes_unchanged=True))
 early=EC.verify(virtual,prior)
 need(all(virtual[n]==files[n]for n in files if not n.startswith("early_core_v2/")),"only explicit whole-inverse metadata projected")
 need(dump(function(old["FULL_SEMANTIC_CORE.py"],"_verify").body)==dump(function(files["FULL_SEMANTIC_CORE.py"],"_verify").body)and dump(function(old["FULL_SEMANTIC_CORE.py"],"three_original_groups").body)==dump(function(files["FULL_SEMANTIC_CORE.py"],"three_original_groups").body),"all original five-group callable/factory statements unchanged since V2")
 shape=current_tail_shape(old["SOURCE.py"],files["SOURCE.py"])
 S=module("_final_read_current_source",files["SOURCE.py"],out/"SOURCE.py")
 H=module("_final_read_current_pool",files["FINAL_READBACK_POOL.py"],out/"FINAL_READBACK_POOL.py")
 need(S.FINAL_READBACK_POOL==pin(files["FINAL_READBACK_POOL.py"]),"exact current original-read scheduler identity")
 plan,env=synthetic_plan(S,H)
 negative=[]
 mutations=[
 ("remove_root_byte_comparison",b"==root_program and read(",b"!=root_program and read("),
 ("omit_original_core_roles",b"for n,b in core_fixed.items():need(read(",b"for n,b in {}.items():need(read("),
 ("omit_original_target_roles",b"for n,r in after_rows[g].items():need(read(",b"for n,r in {}.items():need(read("),
 ("bypass_ordered_reader",b"final_readback(final_reads.read,**final_values)",b"final_readback(final_reads.original_read,**final_values)"),
 ("change_final_stage_boundary",b'phase="final complete input/output readback"',b'phase="unverified final read"'),
 ("reverse_logical_plan",b" return jobs\n",b" return jobs[::-1]\n"),
 ("drop_repeated_role",b" return jobs\n",b" return jobs[:-1]\n"),
 ("remove_original_no_follow",b"os.O_RDONLY|os.O_NOFOLLOW",b"os.O_RDONLY")]
 for name,a,z in mutations:
  need(files["SOURCE.py"].count(a)==1,"one exact reader mutation "+name);changed=files["SOURCE.py"].replace(a,z,1)
  try:
   current_tail_shape(old["SOURCE.py"],changed)
   M=module("_mutated_final_read_source",changed,out/("mutated-"+name+".py"));synthetic_plan(M,H)
  except(AssertionError,ValueError)as e:
   negative.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e),before=pin(files["SOURCE.py"]),after=pin(changed),offset=files["SOURCE.py"].index(a),before_utf8=a.decode(),after_utf8=z.decode()));continue
  raise AssertionError("unrejected complete-tail mutation "+name)
 need(len(negative)==8,"all eight exact tail/read-plan rejections")
 protocol=reader_protocol(S,H,out)
 return dict(schema="r47.e09.final-read-scheduling-control-preflight.v3",status="PASS_COMPLETE_ORIGINAL_EARLY_CORE_AND_FINAL_READ_CONTROLS",original_early_core=early,complete_current_layer_inverses=direct,explicit_inverse_metadata_projection=projection,whole_original_tail_shape=shape,whole587_call_plan=plan,tail_mutations=negative,reader_protocol=protocol,all_original_models_and_populations_unchanged=True,actual_HIA=False,actual_SOURCE=False,actual_native=False)
