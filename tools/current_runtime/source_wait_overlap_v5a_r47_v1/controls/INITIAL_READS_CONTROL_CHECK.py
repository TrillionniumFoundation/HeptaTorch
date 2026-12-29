"""Complete V3/V4 whole inverses and all566 original initial-read plan/protocol checks; no HIA."""
import ast,collections,copy,hashlib,json,os,types
from pathlib import Path
EXPECTED_HELPER={"bytes":4247,"sha256":"cbafa5419503df0eb504f01e417055b7fb99729d61d56efb0203140d41f434fd"}
EXPECTED_V3_MANIFEST={"bytes":69693,"sha256":"a1bad84227f81ba71cff3eb65dab52a92302cb199c57c34e91ed940adaabdb45"}
EXPECTED_SITES={"bytes":3982,"sha256":"47d70881cb88b925c399536cfdbd605da345d16247e0c3bacfce0cbb4b32523d"}
POPULATIONS={"semantic35":35,"query163":163,"root12":12,"component26":26,"donor_source82":82,"donor_client14":14,"donor_canonical_client14":14,"physical_source82":82,"physical_client14":14,"physical_canonical_client14":14,"candidate110":110}
NAMES=("SOURCE.py","FULL_SEMANTIC_CORE.py","QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py","CORE_GROUP_TASK.py","RUN_SOURCE.py","RUN_SOURCE_INPUTS.json")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def functions(raw):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def calls(raw):return collections.Counter(ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need")
def shape(before,after,sites):
 a=functions(before);z=functions(after)
 need(set(z)==set(a)|{"initial_read_key"}and all(a[n]==z[n]for n in a if n!="main"),"all original helper/reader/final-tail functions unchanged")
 need(not(calls(before)-calls(after)),"every complete original SOURCE predicate retained")
 text=after.decode();start=text.index("INITIAL_READ_POPULATIONS=");end=text.index("def relative(n):",start)
 need(pin(text[start:end].encode())==EXPECTED_HELPER,"entire fixed four-pending initial-read implementation")
 tree=ast.parse(after);wrappers=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=="initial_values"]
 expected=ast.parse('def initial_values(scope,jobs):\n with OrderedInitialReads(read,jobs,scope)as batch:\n  values=[batch.read(*args)for args in jobs]\n initial_read_records.append(batch.report())\n return values\n').body[0]
 need(len(wrappers)==1 and ast.dump(wrappers[0],include_attributes=False)==ast.dump(expected,include_attributes=False),"only original reader and fully consumed ordered scope")
 for s in sites["spans"]:
  depth=3 if s["name"]in("donor","physical")else 2
  old="\n".join(" "*depth+x for x in s["before_utf8"].splitlines())
  new="\n".join(" "*depth+x for x in s["after_utf8"].splitlines())
  need(before.count(old.encode())==1 and after.count(new.encode())==1,"whole unique original/current read site "+s["name"])
 need(text.index('R["initial_readback"]=put(')<text.index("query_task=QTASK.QueryGroupTask(")<text.index("shape=PG.physical_gate("),"every initial reader joins before forks and original physical gate")
 return dict(original_reader_unchanged=True,all_original_helper_functions_unchanged=True,all_original_need_calls_retained=True,whole_initial_helper=EXPECTED_HELPER,all_initial_batches_joined_before_model_forks=True)
def plans(S,sites):
 outputs=[];total=0
 for span in sites["spans"]:
  scopes=span["scope"]if isinstance(span["scope"],list)else[span["scope"]]
  for scope in scopes:
   count=POPULATIONS[scope];root=Path("/synthetic-initial-read-plan")/scope;g=scope.split("_",1)[1]if "_"in scope else"source82"
   data={};rows={}
   for i in range(count):
    name="input"+str(i);raw=(scope+":"+str(i)).encode();p=root/name;data[str(p)]=raw;rows[name]=dict(path=str(root/"original"/name),**pin(raw))
   env=dict(Path=Path,relative=S.relative,pin=pin,core_root=root,query_root=root,root_dir=root,package=root,base=root,physical_base=root,directory="",g=g,core_config=dict(files=rows),query_input=dict(files=rows),root_input=dict(files=rows),rows=rows,lkraw=b"lock",mr=b"manifest",I={g:rows},physical_parent_index={g:rows},groups={g:{}},locators={g:{}},seen={},physical_parent={g:{}},physical_parent_rows={g:{}},physical_parent_locators={g:{}},after_rows={g:{}},actual_groups={g:{}})
   env["written"]=[(g,n,dict(path=str(root/n),**pin(data[str(root/n)])))for n in rows]
   if scope=="candidate110":
    data={};env["written"]=[];env["after_rows"]={h:{}for h,_,_ in S.GROUPS};env["actual_groups"]={h:{}for h,_,_ in S.GROUPS}
    for h,directory,population in S.GROUPS:
     for i in range(population):
      name="input"+str(i);path=root/directory/name;raw=(scope+":"+h+":"+str(i)).encode();data[str(path)]=raw
      env["written"].append((h,name,dict(path=str(path),**pin(raw))))
   oldenv=copy.deepcopy(env);newenv=copy.deepcopy(env);oldcalls=[];freshcalls=[];batches=[]
   def original(*args):
    oldcalls.append(S.initial_read_key(args));value=data[str(args[0])];need(pin(value)=={k:args[1][k]for k in("bytes","sha256")},"synthetic original complete pin");return value
   def fresh(*args):
    freshcalls.append(S.initial_read_key(args));value=data[str(args[0])];need(pin(value)=={k:args[1][k]for k in("bytes","sha256")},"synthetic current complete pin");return value
   def initial_values(actual_scope,jobs):
    need(actual_scope==scope,"unchanged declared source population")
    with S.OrderedInitialReads(fresh,jobs,actual_scope)as batch:values=[batch.read(*a)for a in jobs]
    batches.append(batch.report());return values
   oldenv["read"]=original;newenv["read"]=fresh;newenv["initial_values"]=initial_values
   exec(compile(span["before_utf8"],"original-initial-site","exec"),oldenv)
   exec(compile(span["after_utf8"],"current-initial-site","exec"),newenv)
   keys={"core_fixed":["core_fixed"],"query_fixed":["query_fixed"],"root_fixed":["root_fixed"],"blobs":["blobs"],"donor":["groups","locators","seen"],"physical":["physical_parent","physical_parent_rows","physical_parent_locators","seen"],"candidate":["after_rows","actual_groups"]}[span["name"]]
   need(all(oldenv[k]==newenv[k]for k in keys),"every original complete constructed output "+scope)
   need(len(batches)==1 and len(oldcalls)==count and oldcalls==[r["call"]for r in batches[0]["rows"]],"all original call order, arity, path and full expected arguments "+scope)
   need(collections.Counter(json.dumps(x,sort_keys=True)for x in oldcalls)==collections.Counter(json.dumps(x,sort_keys=True)for x in freshcalls),"every original reader executed afresh exactly once "+scope)
   outputs.append(dict(scope=scope,original_calls=oldcalls,current=batches[0],complete_outputs_equal=keys));total+=count
 need(total==566 and [r["scope"]for r in outputs]==list(POPULATIONS),"all eleven original read populations")
 return dict(scope="Exact original/current source spans with synthetic complete bytes; no real input/model qualification.",logical_reads=total,populations=outputs)
def protocol(S,out):
 d=out/"initial-read-control-fixtures";d.mkdir(exist_ok=False);values=[]
 for i in range(4):
  p=d/("original"+str(i)+".bin");b=bytes([i,255-i,0,128])*8
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(S.read(p)==b,"complete actual immutable reader fixture");values.append((p,b))
 positives=[]
 for scope,count in POPULATIONS.items():
  jobs=[(values[i%4][0],pin(values[i%4][1]))for i in range(count)]
  with S.OrderedInitialReads(S.read,jobs,scope)as reader:
   for i,args in enumerate(jobs):need(reader.read(*args)==values[i%4][1],"every actual stable fixture read")
  positives.append(reader.report())
 jobs=[(values[i%4][0],pin(values[i%4][1]))for i in range(12)];negatives=[]
 def reject(name,work):
  try:work()
  except AssertionError as e:negatives.append(dict(name=name,rejected=True,error=str(e)));return
  raise AssertionError("unrejected initial reader boundary "+name)
 def mismatch(mode):
  with S.OrderedInitialReads(S.read,jobs,"root12")as r:
   if mode=="arity":r.read(jobs[0][0])
   elif mode=="path":r.read(values[1][0],jobs[0][1])
   elif mode=="expected":r.read(jobs[0][0],dict(jobs[0][1],sha256="0"*64))
   elif mode=="early_exit":r.read(*jobs[0])
   elif mode=="premature_report":r.report()
   elif mode=="unconsumed_last":
    for args in jobs[:-1]:r.read(*args)
   elif mode=="double_enter":r.__enter__()
   else:raise AssertionError("bad mode")
 for mode in("arity","path","expected","early_exit","premature_report","unconsumed_last","double_enter"):reject(mode,lambda mode=mode:mismatch(mode))
 reject("short_population",lambda:S.OrderedInitialReads(S.read,jobs[:-1],"root12"))
 reject("unknown_population",lambda:S.OrderedInitialReads(S.read,jobs,"root11"))
 def failed_read():
  broken=copy.deepcopy(jobs);broken[0]=(broken[0][0],dict(broken[0][1],sha256="f"*64))
  with S.OrderedInitialReads(S.read,broken,"root12")as r:r.read(*broken[0])
 reject("original_full_byte_identity_failure",failed_read)
 reject("read_after_join",lambda:reader.read(*jobs[0]))
 def changed_arguments():
  copied=copy.deepcopy(jobs);r=S.OrderedInitialReads(S.read,copied,"root12");copied[0][1]["sha256"]="f"*64
  with r:r.read(*copied[0])
 reject("changed_scheduled_arguments",changed_arguments)
 exception_reader=None
 def raised_callback():
  nonlocal exception_reader
  def fail(*a):raise AssertionError("explicit original callback failure")
  with S.OrderedInitialReads(fail,jobs,"root12")as r:
   exception_reader=r;r.read(*jobs[0])
 reject("original_callback_exception",raised_callback)
 need(exception_reader.closed and not exception_reader.completed and all(f.done()for f in exception_reader.pending.values()),"all pending workers joined after callback exception")
 need(len(negatives)==13 and len(positives)==11 and sum(r["logical_reads"]for r in positives)==566,"all actual protocol populations and thirteen rejections")
 return dict(scope="Original stable SOURCE.read on four independent immutable fixture files; each logical call executes afresh.",positive=positives,negative=negatives,exception_workers_joined=True)
def invocation_protocol(files,q,out,prior):
 raw=files["ORIGINAL_SOURCE_SUPERVISOR.py"]
 need(pin(raw)==dict(bytes=18375,sha256="ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31"),"entire unchanged original SOURCE supervisor")
 O=module("_original_supervisor_guard_only",raw,out/"ORIGINAL_SOURCE_SUPERVISOR.py")
 node=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="run_bounded"]
 need(len(node)==1,"one entire original supervisor entry")
 guards=[n for n in node[0].body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"][:3]
 need(len(guards)==3 and [n.value.args[-1].value for n in guards]==["explicit new local unit","fixed new source resource declaration","exact CLI prefix"],"the three actual original supervisor admission predicates")
 program=compile(ast.fix_missing_locations(ast.Module(body=guards,type_ignores=[])),"exact-original-supervisor-admission","exec")
 def run(candidate):
  stage=candidate["stage"];env=dict(O.__dict__,stage=stage,repo=Path(stage["command"][4]).parent,name=stage["name"],unit=stage["unit"],command=stage["command"])
  exec(program,env)
  oldcmd=prior["stage"]["command"];cmd=stage["command"]
  need(len(oldcmd)==len(cmd)==17 and all(cmd[i]==oldcmd[i]for i in range(17)if i not in(4,6,16)),"every original immutable SOURCE argument including both physical parent paths")
  need(cmd[6]==str(Path(cmd[4]).parent/"component")and cmd[16]==candidate["proposal_output"]and stage["script"]==prior["stage"]["script"]=="SOURCE.py","complete new code/package/output locator binding")
  need(candidate["proposal_output"]!=prior["proposal_output"]and candidate["actual_output"]!=prior["actual_output"]and candidate["actual_output"]!=candidate["proposal_output"],"fresh distinct actual and proposed output locators")
 run(q);negative=[]
 for name in("wrong_unit_suffix","unsafe_stage_name","changed_original_budget","changed_CLI_prefix","changed_frozen_physical_parent","wrong_output_locator"):
  bad=copy.deepcopy(q)
  if name=="wrong_unit_suffix":bad["stage"]["unit"]=bad["stage"]["unit"].replace("-followupv2.service","-initial4.service")
  elif name=="unsafe_stage_name":bad["stage"]["name"]="unsafe/Name";bad["stage"]["unit"]="heptatorch-r47-c188-"+bad["stage"]["name"]+"-followupv2.service"
  elif name=="changed_original_budget":bad["stage"]["timeout_seconds"]=181
  elif name=="changed_CLI_prefix":bad["stage"]["command"][4]=str(Path(bad["stage"]["command"][4]).parent/"OTHER.py")
  elif name=="changed_frozen_physical_parent":bad["stage"]["command"][12]=bad["stage"]["command"][12]+"-changed"
  elif name=="wrong_output_locator":bad["stage"]["command"][16]=bad["stage"]["command"][16]+"-changed"
  try:run(bad)
  except(ValueError,AssertionError)as e:negative.append(dict(name=name,rejected=True,error=str(e)));continue
  raise AssertionError("unrejected actual original admission predicate "+name)
 need(len(negative)==6,"all original supervisor admission and frozen endpoint rejections")
 return dict(original_supervisor=pin(raw),exact_original_AST_guards=[ast.dump(n,include_attributes=False)for n in guards],all_immutable_original_arguments_unchanged=True,current_invocation=dict(stage=q["stage"]["name"],unit=q["stage"]["unit"],command=q["stage"]["command"],timeout_seconds=180,memory_max_bytes=2147483648),negative=negative,source_models_or_subprocesses_executed=False)
def verify(files,prior,EC,FC,out):
 original_manifest=files["initial_reads_v4/CONTROL_MANIFEST.v3.original.json"];need(pin(original_manifest)==EXPECTED_V3_MANIFEST,"complete fixed V3 manifest")
 old_index=json.loads(original_manifest);virtual={n:files[n]for n in old_index["files"]};virtual["CONTROL_MANIFEST.json"]=original_manifest;inverses={}
 for name in NAMES:
  old,new,report=EC.inverse(files["initial_reads_v4/"+name+".WHOLE_INVERSE.json"])
  need(new==files[name],"whole V4 executable endpoint "+name);virtual[name]=old;inverses[name]=report
 need(len(virtual)==427 and all(pin(virtual[n])==r for n,r in old_index["files"].items()),"whole exact prior427 controls before original checks")
 oldq=json.loads(virtual["RUN_SOURCE_INPUTS.json"]);newq=json.loads(files["RUN_SOURCE_INPUTS.json"]);oldunit=oldq["stage"]["unit"];newunit=newq["stage"]["unit"]
 invocation=invocation_protocol(files,newq,out,oldq)
 need(oldunit!=newunit and newq["stage"]["timeout_seconds"]==180 and newq["stage"]["memory_max_bytes"]==2147483648,"fresh exact original180s/2GiB stage")
 for name in("QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py","CORE_GROUP_TASK.py"):
  need(files[name].replace(newunit.encode(),oldunit.encode())==virtual[name],"entire original controller differs only by fresh unit "+name)
 core=files["FULL_SEMANTIC_CORE.py"].replace(newunit.encode(),oldunit.encode())
 newpin=json.dumps(pin(files["GRAPH_GROUP_CHILD.py"]),separators=(",",":")).encode();oldpin=json.dumps(pin(virtual["GRAPH_GROUP_CHILD.py"]),separators=(",",":")).encode()
 need(core.count(newpin)==1 and core.replace(newpin,oldpin)==virtual["FULL_SEMANTIC_CORE.py"],"all five original model/factory statements untouched")
 need(not(calls(virtual["RUN_SOURCE.py"])-calls(files["RUN_SOURCE.py"])),"every original outer runner predicate retained")
 for key in("QUERY_PHYSICAL_GATE.py","ROOT_INTEGRATION.py","FP8_QUERY_INTEGRATION.py","MODEL_BINDING_CHECK.py","FULL_SEMANTIC_INPUTS.json","QUERY_FIXED_INPUTS.json","FULL_SEMANTIC_CONTRACT.json","FINAL_READBACK_POOL.py"):
  need(files[key]==virtual[key],"whole original HIA/model/callable/readback controller "+key)
 sitesraw=files["initial_reads_v4/READ_SITE_EQUIVALENCES.json"];need(pin(sitesraw)==EXPECTED_SITES,"whole original/current read site declarations");sites=json.loads(sitesraw)
 shape_result=shape(virtual["SOURCE.py"],files["SOURCE.py"],sites)
 S=module("_initial_read_current_source",files["SOURCE.py"],out/"SOURCE.py")
 need(S.INITIAL_READ_POPULATIONS==POPULATIONS and S.FULL_CORE==pin(files["FULL_SEMANTIC_CORE.py"])and S.QUERY_TASK==pin(files["QUERY_GROUP_TASK.py"])and S.CORE_TASK==pin(files["CORE_GROUP_TASK.py"]),"all actual current source dependencies")
 actual_dependency=EC.dependency(files["SOURCE.py"],files["FULL_SEMANTIC_CORE.py"],files["CORE_GROUP_TASK.py"])
 plan=plans(S,sites);proto=protocol(S,out);mutations=[]
 for name,a,z in(("remove_no_follow",b"os.O_RDONLY|os.O_NOFOLLOW",b"os.O_RDONLY"),("bypass_initial_reader",b"with OrderedInitialReads(read,jobs,scope)",b"with OrderedInitialReads(lambda *a:b'',jobs,scope)"),("drop_query_population",b'initial_values("query163",',b'initial_values("root12",'),("remove_original_expected_pin",b"if expected is not None:need(pin(b)==ident(expected)",b"if False:need(pin(b)==ident(expected)"),("increase_pending_limit",b"self.maximum_pending<=4",b"self.maximum_pending<=5"),("remove_worker_join",b"self.pool.shutdown(wait=True,cancel_futures=True)",b"self.pool.shutdown(wait=False,cancel_futures=True)")):
  need(files["SOURCE.py"].count(a)>=1,"existing exact initial mutation "+name);bad=files["SOURCE.py"].replace(a,z,1)
  try:shape(virtual["SOURCE.py"],bad,sites)
  except(AssertionError,ValueError)as e:mutations.append(dict(name=name,rejected=True,error=str(e),before=pin(files["SOURCE.py"]),after=pin(bad)));continue
  raise AssertionError("unrejected whole initial-source mutation "+name)
 need(len(mutations)==6,"all six whole-source safety mutations")
 legacy=FC.verify(virtual,prior,EC,out)
 return dict(schema="r47.e09.initial-read-scheduling-control-preflight.v4",status="PASS_ALL566_ORIGINAL_INITIAL_READS_AND_ORIGINAL_V3_CONTROLS",whole_v3_control_manifest=EXPECTED_V3_MANIFEST,prior_virtual427_all_byte_identical=True,complete_current_layer_inverses=inverses,current_shape=shape_result,current_actual_dependency=actual_dependency,invocation_protocol=invocation,whole566_call_plan=plan,reader_protocol=proto,source_mutations=mutations,original_v3=legacy,all_original_models_and_populations_unchanged=True,actual_HIA=False,actual_SOURCE=False,actual_native=False)
