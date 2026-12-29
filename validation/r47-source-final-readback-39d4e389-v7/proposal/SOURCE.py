"""Physical ordinary-F32 view fix on actual c6d8, five complete semantic groups, all query populations, and exact recorded view-model binding."""
import argparse,ast,concurrent.futures,hashlib,io,json,os,resource,stat,sys,time,traceback,types,zlib
from pathlib import Path
FINAL_PROOF_WRITES={"bytes":5952,"sha256":"1dc642ee7b2ea1bd4db99294d49b395a5acc42f0a6ca9e730dfebe6f28952301"}
COMPOSE={"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"}
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
MODEL_CHECK={"bytes":9067,"sha256":"940ab7c98d63b2adf1356c849bdea3a9af4fa372f2d8a1f144f8bc887b328a76"}
MODEL_INPUTS={"bytes":1977,"sha256":"e570ffac0b852f6577f0aac2378274d4c8c53c508fba82a85bfad19cf8a743d7"}
OBLIGATIONS={"bytes":8624,"sha256":"9cc5d2c5f84dcbcd1d8216a1ea99e4310babf437c16cb5389a942ca834c9a3e2"}
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
FULL_CORE={"bytes":53112,"sha256":"2c4e04b352180ba2621ba3262681af4c0d48d7ee33f42921b3c3527447889cff"}
FULL_INPUTS={"bytes":5535,"sha256":"e91f9f045204dafe70792b91396183de8844971ad25f291a38723659c25766f0"}
FULL_CONTRACT={"bytes":2986,"sha256":"efe7b2ebc4aeb92e21652018cf2de6ffead64abc64c84b94c45fc558d4552ca0"}

QUERY_INTEGRATION={"bytes":19794,"sha256":"4f30de6f22ade8332971087b60a05122ad728cf8c1f8d069df6a7c12c43f00bb"}
QUERY_PHYSICAL_GATE={"bytes":5099,"sha256":"d2f58e5f92ec2fa248e6eb27b08d8decd7422ac515f78f6d321ead5d1874d75f"}
QUERY_TASK={"bytes":13007,"sha256":"b5c400c1be4b25448301cda8774db318e82ccea775e02467751b555b55076b0a"}
QUERY_FIXED_INPUTS={"bytes":25014,"sha256":"354f7bc75043849d5e28565879e8b1ffe6d0807883ec8ce2b1449cdacfaf78f6"}
PHYSICAL_PARENT={"bytes":43784,"sha256":"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"}
CURRENT_PARENT={"bytes":44162,"sha256":"c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f"}
VIEW_COMPONENT={"bytes":13089,"sha256":"022a3f2e02d38aecbf6ebe264dad2ad5d10dba9dc3817cc6cce80cf39ee4050a"}
VIEW_FIXED_INPUTS={"bytes":1517,"sha256":"6c50f186a75c1e335a8249f591cff05e7770b4699ab14640cd4caf0b38753746"}
RECORDED_PRELUDE={"bytes":10461,"sha256":"53e2c7be3c6a7647576ec2b24325338b01cd626115d00c2cd981285f679c16c8"}
PHYSICAL_GATE_CHILD={"bytes":13047,"sha256":"619fef34d4e11b0caf116fc9913ce7cb6357da2bfe2562010bb2e1ba6ff6cb2d"}
ORIGINAL_CONTROL_MANIFEST={"bytes":60441,"sha256":"1a4d49620cedfdd56dc07fe89152aebd1d4f6afe7c8c71e8ac7bd0a3b4a0f0f3"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):
 with io.StringIO()as stream:
  stream.writelines(json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(v))
  stream.write("\n")
  return stream.getvalue().encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized relative name");return p
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))
def put_pair(first,second):
 rows=(first,second)
 need(len({str(Path(p))for p,_ in rows})==2,"two distinct independent record outputs")
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  futures=[pool.submit(put,p,v)for p,v in rows]
  return tuple(f.result()for f in futures)
def parallel_record_calls(*calls):
 need(2<=len(calls)<=3,"two or three independent complete records")
 with concurrent.futures.ThreadPoolExecutor(max_workers=len(calls))as pool:
  futures=[pool.submit(call)for call in calls]
  return tuple(future.result()for future in futures)
def parallel_final_readback(function,rows):
 with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
  for result in pool.map(function,rows):
   need(result is None,"final readback tasks retain no complete byte buffers")
def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,1);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,"complete compressed inverse")
 return dict(compressed=put(p,data),decoded=pin(raw))
def scope_relations(document,context):
 need(document["schema"]=="r47.getw32-fp8.source-obligations.v1"and document["gate_scope"]=="PHYSICAL_SOURCE_WITH_BOUND_EXISTING_GETTER7_AND_FP8_MODELS","explicit scoped SOURCE obligations")
 need(document["full_original_semantic_core_reexecuted"]is False and document["full_SOURCE_admission"]is None and document["historical_qualification_transferred"]is False,"historical semantic qualifications remain pending")
 need(tuple(r["id"]for r in document["historical_semantic_groups"])==PENDING,"all five original semantic obligations retained")
 need(all(r["reexecuted_here"]is False and r["current_joint_semantic_qualification"]is None and r["required_for_full_original_semantic_core_reexecution"]is True for r in document["historical_semantic_groups"]),"no historical semantic group discharged by local identity")
 old=context["getw"]["donor_parsed"];new=context["physical_parsed"]
 changed={n for n,b in old["definitions"].items()if new["definitions"][n]!=b}
 need(changed==context["getter_names"]|set(context["fp8_names"])and len(changed)==39,"all39 complete changed bodies")
 need(len(old["definitions"])==4459 and len(new["definitions"])==4460 and len(old["definitions"])-len(changed)==4420,"complete original and new function populations")
 target="gradient_get_public"
 need(target not in changed and new["definitions"][target]==old["definitions"][target]and new["signatures"][target]==old["signatures"][target],"unchanged complete integer getter and ABI")
 def method(raw):
  tree=ast.parse(raw);classes=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"]
  need(len(classes)==1,"one complete graph session class")
  rows=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"]
  need(len(rows)==1,"one complete graph request method")
  n=rows[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 methods={}
 for group in("client14","canonical_client14"):
  before=method(context["parent"][group]["heptatorch/_tensor.py"]);after=method(context["after"][group]["heptatorch/_tensor.py"])
  need(before==after,"complete original graph request method unchanged")
  methods[group]=dict(before=pin(before),after=pin(after),full_method_identity=True,lifecycle_reexecuted=False)
 return dict(schema="r47.getw32-fp8.scoped-source-obligation-relations.v1",obligations=OBLIGATIONS,
  scope=document["gate_scope"],changed_functions=sorted(changed),new_helper=context["S"]["new_functions"][0]["name"],
  unchanged_old_function_count=4420,ordinary_model_functions_physical=4428,
  integer_getter=dict(name=target,before=pin(old["definitions"][target]),after=pin(new["definitions"][target]),full_body_identity=True,complete4640_model_reexecuted=False),
  graph_request_methods=methods,exact32_projection_restores_entire_ef9b_runtime=False,
  pending_historical_semantic_groups=list(PENDING),full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,
  local_identity_is_not_complete_call_closure_proof=True,model_replayed=False,HIA_interpreter_executed=False,native_executed=False)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated strict flags")
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True);a.add_argument("--base-assembly",type=Path,required=True);a.add_argument("--base-index",type=Path,required=True);a.add_argument("--physical-parent-assembly",type=Path,required=True);a.add_argument("--physical-parent-index",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--original-controls",type=Path,required=True);a.add_argument("--current-parent-assembly",type=Path,required=True);a.add_argument("--current-parent-index",type=Path,required=True);q=a.parse_args()
 package=q.package.absolute();base=q.base_assembly.absolute();physical_base=q.physical_parent_assembly.absolute();out=q.output.absolute()
 need(base.is_dir()and physical_base.is_dir()and package.is_dir()and not out.exists()and all(p not in out.parents and out not in p.parents for p in(base,physical_base)),"fresh isolated structural candidate")
 out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic();cpu=time.process_time_ns();monotonic_start=time.monotonic_ns();phases=[]
 def mark(name):
  r=dict(name=name,elapsed_ns=time.monotonic_ns()-monotonic_start,cpu_ns=time.process_time_ns()-cpu);phases.append(r)
  print(json.dumps(dict(structure_phase=r),sort_keys=True),flush=True)
 R=dict(schema="r47.f32-view-c6d8.complete-source.v1",status="STARTING",started_ns=started,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),source_gate_qualification=None,model_qualification=None,cold_qualification=None,native_qualification=None,source_gate_executed=True,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 R.update(scope="PHYSICAL_C6D8_VIEW_WITH_COMPLETE_FIVE_GROUPS_QUERY_AND_RECORDED_VIEW_MODELS",full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING))
 phase="fixed inputs";query_task=None;gate_channel=None
 try:
  self_pin=put(out/"SOURCE.py",read(Path(__file__).absolute()));put(out/"INPUTS.json",dict(package=str(package),base_assembly=str(base),base_index=str(q.base_index.absolute()),output=str(out),controller=self_pin,physical_parent_assembly=str(physical_base),physical_parent_index=str(q.physical_parent_index.absolute())))
  own=Path(__file__).absolute().parent;here=q.original_controls.absolute()
  original_manifest_raw=read(here/"CONTROL_MANIFEST.json",ORIGINAL_CONTROL_MANIFEST);original_manifest=parse(original_manifest_raw)
  need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(original_manifest["files"])|{"CONTROL_MANIFEST.json"},"exact371 original source control closure")
  gate_child_program=read(own/"PHYSICAL_GATE_CHILD.py",PHYSICAL_GATE_CHILD)
  ast.parse(gate_child_program,"PHYSICAL_GATE_CHILD.py");compile(gate_child_program,"PHYSICAL_GATE_CHILD.py","exec")
  prelude_program=read(own/"RECORDED_BINDING_PRELUDE.py",RECORDED_PRELUDE)
  ast.parse(prelude_program,"RECORDED_BINDING_PRELUDE.py");compile(prelude_program,"RECORDED_BINDING_PRELUDE.py","exec")
  view_program=read(own/"VIEW_COMPONENT.py",VIEW_COMPONENT)
  view_input_raw=read(own/"VIEW_FIXED_INPUTS.json",VIEW_FIXED_INPUTS);view_input=parse(view_input_raw);view_root=own/"view"
  need({p.relative_to(view_root).as_posix()for p in view_root.rglob("*")if p.is_file()}==set(view_input["files"]),"complete fixed view component/model input closure")
  view_fixed={n:read(view_root/relative(n),r)for n,r in view_input["files"].items()}
  for n,bb in view_fixed.items():
   if n.endswith(".py"):ast.parse(bb,n);compile(bb,n,"exec")
  core_program=read(own/"FULL_SEMANTIC_CORE.py",FULL_CORE);core_input_raw=read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS);core_contract_raw=read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)
  core_config=parse(core_input_raw);core_contract=parse(core_contract_raw);core_root=here/"semantic_core"
  need(core_config["original_outer_resource"]==R["resource"]==core_contract["outer_resource"],"all original semantic populations share unchanged180s/2GiB")
  need({p.relative_to(core_root).as_posix()for p in core_root.rglob("*")if p.is_file()}==set(core_config["files"])and len(core_config["files"])==35,"closed complete original semantic input set")
  core_fixed={n:read(core_root/relative(n),r)for n,r in core_config["files"].items()}
  for n,b in core_fixed.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  ast.parse(core_program,"FULL_SEMANTIC_CORE.py");compile(core_program,"FULL_SEMANTIC_CORE.py","exec")
  query_program=read(own/"FP8_QUERY_INTEGRATION.py",QUERY_INTEGRATION)
  query_gate_program=read(own/"QUERY_PHYSICAL_GATE.py",QUERY_PHYSICAL_GATE)
  query_task_program=read(own/"QUERY_GROUP_TASK.py",QUERY_TASK)
  query_input_raw=read(here/"QUERY_FIXED_INPUTS.json",QUERY_FIXED_INPUTS);query_input=parse(query_input_raw);query_root=here/"query_core"
  need(len(query_input["files"])==163 and {p.relative_to(query_root).as_posix()for p in query_root.rglob("*")if p.is_file()}==set(query_input["files"]),"complete closed original163 query controls")
  query_fixed={n:read(query_root/relative(n),r)for n,r in query_input["files"].items()}
  def new_module(name,b,path):
   m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
  JI=new_module("_fp8_query_exact_integration",query_program,own/"FP8_QUERY_INTEGRATION.py")
  PG=new_module("_fp8_query_physical_gate",query_gate_program,own/"QUERY_PHYSICAL_GATE.py")
  QTASK=new_module("_fp8_query_same_cgroup",query_task_program,own/"QUERY_GROUP_TASK.py")
  VC=new_module("_view_current_component",view_program,own/"VIEW_COMPONENT.py")
  PB=new_module("_recorded_bindings_existing_query_child",prelude_program,own/"RECORDED_BINDING_PRELUDE.py")
  GC=new_module("_physical_gate_existing_query_child",gate_child_program,own/"PHYSICAL_GATE_CHILD.py")
  obligation_raw=read(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS);obligation=parse(obligation_raw)
  need(obligation["fixed_parent_index"]==PARENT and obligation["original_resources"]==R["resource"],"unchanged source identity and original budget")
  historical={}
  for name,row in obligation["historical_source_evidence"].items():historical[name]=read(here/relative(row["file"]),row)
  need(set(historical)=={"ef9b","getter32"},"both complete historical SOURCE programs")
  for row in obligation["historical_semantic_groups"]:
   for anchor in row["original_source_anchors"]:need(historical["ef9b"].count(anchor.encode())==1,"unique complete original semantic invocation")
  model_code=read(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK);model_input_raw=read(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS);model_inputs=parse(model_input_raw)
  fixed_model_index=read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])
  need(fixed_model_index==read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"frozen original modeled physical index")
  lkraw=read(package/"LOCK.json");lk=parse(lkraw);mr=read(package/"MANIFEST.json",lk["manifest"]);manifest=parse(mr);rows=manifest["files"]
  need(type(rows)is dict,"original component manifest maps relative names to complete pins")
  expected=set(rows)|{"LOCK.json","MANIFEST.json"}
  need(expected==set(lk["members"])and len(expected)==28,"closed original component")
  observed=set()
  for p in package.rglob("*"):
   need(not p.is_symlink()and(stat.S_ISREG(p.lstat().st_mode)or stat.S_ISDIR(p.lstat().st_mode)),"ordinary component members")
   if p.is_file():observed.add(p.relative_to(package).as_posix())
  need(observed==expected,"exact component physical membership")
  blobs={n:read(package/relative(n),r)for n,r in rows.items()};blobs["LOCK.json"]=lkraw;blobs["MANIFEST.json"]=mr
  need(pin(blobs["COMPOSE.py"])==COMPOSE,"frozen original composition entry")
  C=types.ModuleType("_getw32_fp8_structure_component");C.__file__=str(package/"COMPOSE.py");exec(compile(blobs["COMPOSE.py"],C.__file__,"exec"),C.__dict__)
  fixed={n[len("controls/"):]:b for n,b in blobs.items()if n.startswith("controls/")}
  ix=read(q.base_index.absolute(),PARENT);need(ix==fixed["GETW32_EF9B_INDEX.original.json"],"original whole parent index unchanged");I=parse(ix)
  groups={};locators={};seen={}
  for g,directory,count in GROUPS:
   need(len(I[g])==count,"complete parent membership");groups[g]={};locators[g]={}
   for n,r in I[g].items():
    p=base/directory/relative(n);b=read(p,r);groups[g][n]=b;seen[str(p)]=pin(b)
    locators[g][n]=dict(original_path=r["path"],physical_path=str(p),bytes=len(b),sha256=pin(b)["sha256"])
  put_pair((out/"PARENT_SOURCE_INDEX.original.json",ix),(out/"INPUT_LOCATOR_PROJECTION.json",dict(parent_index=PARENT,raw_parent_index_unchanged=True,complete110=locators,only_file_locations_selected=True)))
  physical_parent_raw=read(q.physical_parent_index.absolute(),PHYSICAL_PARENT);physical_parent_index=parse(physical_parent_raw)
  physical_parent={};physical_parent_rows={};physical_parent_locators={}
  for g,directory,count in GROUPS:
   need(len(physical_parent_index[g])==count,"complete actual FP8 parent membership");physical_parent[g]={};physical_parent_rows[g]={};physical_parent_locators[g]={}
   actual_members={p.relative_to(physical_base/directory).as_posix()for p in(physical_base/directory).rglob("*")if p.is_file()}
   need(actual_members==set(physical_parent_index[g]),"exact physical parent file membership")
   for n,r in physical_parent_index[g].items():
    p=physical_base/directory/relative(n);b=read(p,r);physical_parent[g][n]=b;seen[str(p)]=pin(b)
    physical_parent_rows[g][n]=dict(path=str(p),**pin(b))
    physical_parent_locators[g][n]=dict(original_path=r["path"],physical_path=str(p),**pin(b))
  put_pair((out/"ACTUAL_FP8_PARENT_INDEX.original.json",physical_parent_raw),(out/"ACTUAL_FP8_PARENT_LOCATORS.json",dict(parent=PHYSICAL_PARENT,whole110=physical_parent_locators,only_locator_changes=True)))
  mark("all220_and28component_and163query_inputs_complete")
  phase="both complete110 composition orders"
  context=C.assemble(groups,fixed,base)
  need(context["after"]==physical_parent,"complete reconstructed original FP8 parent equals all actual110 files")
  original_joint=JI.prepare(C,context,query_fixed,query_input_raw,physical_parent_raw)
  original_joint["query_apply"]=lambda body:JI.query_body_apply(original_joint,body)
  original_joint["physical_parent_rows"]=physical_parent_rows
  current_parent_raw=read(q.current_parent_index.absolute(),CURRENT_PARENT);current_parent_index=parse(current_parent_raw)
  current_parent={g:{}for g,_,_ in GROUPS};current_locators={}
  for g,directory,count in GROUPS:
   need(len(current_parent_index[g])==count,"all current110 input members")
   current_base=q.current_parent_assembly.absolute()/directory
   need({p.relative_to(current_base).as_posix()for p in current_base.rglob("*")if p.is_file()}==set(current_parent_index[g]),"exact current source membership")
   current_locators[g]={}
   for n,r in current_parent_index[g].items():
    path=current_base/relative(n);bb=read(path,r);current_parent[g][n]=bb;seen[str(path)]=pin(bb)
    current_locators[g][n]=dict(original_path=r["path"],physical_path=str(path),**pin(bb))
  put_pair((out/"ACTUAL_VIEW_PARENT_INDEX.original.json",current_parent_raw),(out/"ACTUAL_VIEW_PARENT_LOCATORS.json",dict(parent=CURRENT_PARENT,all110=current_locators,only_locator_changes=True)))
  view=VC.prepare(C,context,original_joint,view_fixed,current_parent_raw,current_parent,fixed["SSA_CHECK.original.py"])
  joint=dict(original_joint);joint.update(after=view["after"],parsed=view["parsed"],view_component=view)
  view_model_binding=None
  mark("all110_current_c6d8_view_orders_and_inverses_recorded_binding_pending")
  phase="physical candidate durable writes"
  todo=[(g,directory,n,b)for g,directory,_ in GROUPS for n,b in joint["after"][g].items()]
  need(len(todo)==110 and len({str(out/"candidate"/d/relative(n))for _,d,n,_ in todo})==110,"one independent path per output")
  def one(row):
   g,d,n,b=row;p=out/"candidate"/d/relative(n);return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
   futures=[pool.submit(one,r)for r in todo]
   written=[future.result()for future in futures]
  after_rows={g:{}for g,_,_ in GROUPS};actual_groups={g:{}for g,_,_ in GROUPS}
  for g,n,row in written:after_rows[g][n]=row;actual_groups[g][n]=read(row["path"],row)
  need(actual_groups==joint["after"],"complete durable physical110 bytes")
  joint["after"]=actual_groups;mark("complete110_fsync_readback")
  physical_context=dict(context);physical_context.update(after=actual_groups,physical_parsed=joint["parsed"])
  binding_declaration=PB.declaration(self_pin,model_code,model_input_raw,view_program,view_fixed,context,view,out)
  gate_declaration=GC.declaration(self_pin,query_gate_program,physical_context,fixed,out/"candidate",VC.COUNTS,out)
  gate_channel=GC.Channel(out,monotonic_start+180_000_000_000,read,put,parse,QTASK.source_cgroup)
  child_context=dict(parent=physical_parent,counts=dict(VC.COUNTS),recorded_binding_prelude=binding_declaration,physical_gate_prelude=gate_declaration)
  def query_with_recorded_bindings(child_mark):
   gate_channel.child_gate(gate_declaration,PG,query_gate_program,physical_context,fixed,out/"candidate",VC.COUNTS,out)
   PB.run(binding_declaration,model_code,model_input_raw,here/"model_records",context,VC,view_program,view_fixed,view,original_joint["parsed"],out,read,put,parse,enc,QTASK.source_cgroup)
   return JI.replay_query_groups(C,context,joint,query_fixed,query_root,out/"query-models",read,put,packed,child_mark)
  query_task=QTASK.QueryGroupTask(query_with_recorded_bindings,
    child_context,actual_groups["source82"][C.RP],after_rows,query_fixed,query_root,out,read,put,mark)
  gate_channel.parent_started(query_task)
  phase="exact P8 relation and negative boundaries"
  original_semantic,original_projection=JI.project(C,context,original_joint,fixed,current_parent["source82"][C.RP])
  negative=JI.negatives(C,context,original_joint,fixed)
  core_context,semantic,core_rows,projection=VC.semantic_context(C,context,original_joint,view,original_semantic,original_projection,fixed,out,put,read)
  need(negative["actual_negative_controls"]==8 and all(r["rejected"]for r in negative["query_negative_controls"]),"all four new and four original exact-input rejection controls")
  mark("exact_query_then32_projection_and_eight_rejections")
  phase="complete original64_14_SSA_CFG collection before five original groups"
  shape,gate_collection=gate_channel.collect_before_models(gate_declaration,query_task,physical_context)
  need(physical_context["counts"]==VC.COUNTS,"complete current physical aggregate and external counts")
  mark("all64_original14_SSA_CFG")
  # Preserve the exact original complete proof before semantic-model forks.
  physical_gate_proof=packed(out/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",dict(physical=shape,original_SSA=physical_context["ssa"],full_declarations=physical_context["declarations"],full_CFG=physical_context["cfg"]))
  for name in ("ssa","declarations","cfg"):del physical_context[name]
  need(not any(name in physical_context for name in ("ssa","declarations","cfg"))and physical_context["counts"]==VC.COUNTS,"complete physical proof durable before releasing unused parent working fields")
  scope_proof=scope_relations(obligation,context)
  obligation_pin,scope_pin=parallel_record_calls(lambda:put(out/"SEMANTIC_OBLIGATIONS.json",obligation_raw),lambda:put(out/"SEMANTIC_OBLIGATION_RELATIONS.json",scope_proof))
  phase="both original recorded bindings scheduled in existing query child"
  mark("both_original_record_bindings_pending_in_existing_query_child")
  phase="all five complete original semantic populations"
  R.update(HIA_interpreter_executed=True,model_replayed=True)
  Core=types.ModuleType("_joint_complete_original_semantic_core");Core.__file__=str(own/"FULL_SEMANTIC_CORE.py");exec(compile(core_program,Core.__file__,"exec"),Core.__dict__)
  core_result=Core.verify(core_context,semantic,core_rows,core_fixed,core_root,out/"full-semantic-core",read,put,packed,mark)
  need(core_result["status"]=="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and core_result["all_original_populations_retained"]is True and core_result["all_verifier_callables_original"]is True,"all five complete original populations actually executed")
  core_result_pin,core_input_pin,core_contract_pin=parallel_record_calls(lambda:put(out/"COMPLETE_ORIGINAL_SEMANTIC_CORE.json",core_result),lambda:put(out/"FULL_SEMANTIC_INPUTS.json",core_input_raw),lambda:put(out/"FULL_SEMANTIC_CONTRACT.json",core_contract_raw))
  R.update(full_original_semantic_core_reexecuted=True,pending_historical_semantic_groups=[],historical_semantic_core=core_result_pin,full_semantic_contract=core_contract_pin,full_semantic_inputs=core_input_pin)
  phase="all original query populations and same-cgroup child completion"
  query_result=query_task.complete()
  gate_terminal=gate_channel.bind_final_query_terminal(query_task,read)
  gate_execution=put(out/"COMPLETE_PHYSICAL_GATE_EXECUTION.json",dict(schema="r47.f32-view.physical-gate-existing-query-child-execution.v1",declaration=gate_declaration,parent_collection=gate_collection,final_query_relation=gate_terminal,complete_original_gate_callable_unchanged=True,parent_original_projection_completed=True,all_five_groups_started_after_complete_gate_collection=True,source_shared_resource=R["resource"],new_fork=False))
  R["physical_gate_execution"]=gate_execution
  need(query_result["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS","all query original models and complete child terminal")
  model_binding,model_binding_pin,view_model_binding,binding_schedule_pin=PB.collect(binding_declaration,query_task,model_input_raw,out,read,put,parse)
  R["recorded_binding_schedule"]=binding_schedule_pin
  mark("both_complete_recorded_bindings_collected_from_existing_query_child")
  query_result_pin,query_actual_pin=parallel_record_calls(lambda:put(out/"COMPLETE_ORIGINAL_QUERY_MODELS.json",query_result),lambda:put(out/"QUERY_GROUP_RECEIPT.json",query_task.receipt))
  projection_scope=put(out/"COMPLETE_MODEL_CORNERS.json",dict(
   physical_runtime=pin(actual_groups["source82"][C.RP]),physical_index_parent=CURRENT_PARENT,
   exact_query_inverse_runtime=pin(core_context["after"]["source82"][C.RP]),query_inverse_parent110=JI.describe(core_context["after"]),
   recorded_FP8_binding_corner_runtime=pin(context["after"]["source82"][C.RP]),recorded_FP8_binding_corner110=JI.describe(physical_parent),
   current_view_model_binding=view_model_binding,view_specification=pin(view_fixed["PATCH_SPEC.json"]),both_view_postimages_retained_in_semantic_corner=True,
   original32_inverse_semantic_runtime=pin(semantic),five_original_populations_reexecuted_on_complete_declared_projection=True,
   original_model_binding110_is_exact_query_and_view_inverse_corner=True,original_model_binding=model_binding_pin,
   query_component_models=query_result_pin,physical_all110_never_projected_for_gate=True,query_group_actual=query_actual_pin,
   historical_native_qualification_transferred=False))
  mark("all_original_query_models_and_complete_child_collected")
  index=dict(schema="r47.f32-view-c6d8.complete-source-index.v1",status="PASS_C6D8_VIEW_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS",**physical_context["counts"],limits=dict(context["M"].LIMITS),source82=after_rows["source82"],client14=after_rows["client14"],canonical_client14=after_rows["canonical_client14"],parent_index=dict(path=str(q.current_parent_index.absolute()),**pin(current_parent_raw)),original_FP8_parent_index=dict(path=str(q.physical_parent_index.absolute()),**pin(physical_parent_raw)),current_view_model_binding=view_model_binding,construction_donor_index=dict(path=str(q.base_index.absolute()),**pin(ix)),query_models=query_result_pin,complete_model_corners=projection_scope,modeled_physical_index=model_inputs["physical_index"],model_binding=model_binding_pin,actual_structure=True,actual_source=True,actual_model=dict(scope=model_binding["model_semantic_scope"],binding=model_binding_pin,original_models_replayed=False,historical_semantic_core=core_result_pin,historical_groups_reexecuted=True),actual_cold=None,actual_native=None)
  index.update(scope=R["scope"],semantic_obligations=obligation_pin,semantic_obligation_relations=scope_pin,full_semantic_contract=core_contract_pin,full_semantic_inputs=core_input_pin,historical_semantic_core=core_result_pin,full_original_semantic_core_reexecuted=True,full_SOURCE_admission="PASS_ORIGINAL64_14_FIVE_GROUPS_QUERY_AND_RECORDED_VIEW_MODEL",pending_historical_semantic_groups=[])
  inverse=C.full_inverse(context,physical_parent_index)
  query_inverse=JI.inverse(original_joint,current_parent_index)
  view_inverse=VC.inverse(view,index)
  pipeline_path=own/"FINAL_PROOF_WRITES.py"
  pipeline_program=read(pipeline_path,FINAL_PROOF_WRITES)
  Pipeline=types.ModuleType("_complete_final_proof_io_overlap");Pipeline.__file__=str(pipeline_path)
  exec(compile(pipeline_program,Pipeline.__file__,"exec"),Pipeline.__dict__)
  proof_writer=Pipeline.FinalProofWrites(globals(),enc)
  with proof_writer:
   proof_rows={
    "COMPLETE_PHYSICAL_GATE_EXECUTION.json":gate_execution,
    "COMPLETE_RECORDED_BINDING_SCHEDULE.json":binding_schedule_pin,
    "COMPLETE_110_COMPOSITION.json":put(out/"COMPLETE_110_COMPOSITION.json",dict(original_FP8=context["composition"],query8106=original_joint["composition"],view=view["relation"])),
    "COMPLETE_VIEW110_INVERSE.json.zlib":packed(out/"COMPLETE_VIEW110_INVERSE.json.zlib",view_inverse),
    "COMPLETE_CURRENT_VIEW_MODEL_BINDING.json":view_model_binding,
    "COMPLETE_QUERY110_INVERSE.json.zlib":packed(out/"COMPLETE_QUERY110_INVERSE.json.zlib",query_inverse),
    "COMPLETE_ORIGINAL_QUERY_MODELS.json":query_result_pin,
    "QUERY_GROUP_RECEIPT.json":query_actual_pin,
    "COMPLETE_MODEL_CORNERS.json":projection_scope,
    "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":physical_gate_proof,
    "COMPLETE_110_INVERSE.json.zlib":packed(out/"COMPLETE_110_INVERSE.json.zlib",inverse),
    "EXACT32_P8_MODEL_VIEW.json.zlib":packed(out/"EXACT32_P8_MODEL_VIEW.json.zlib",projection),
    "PROJECTION_NEGATIVE_CONTROLS.json":put(out/"PROJECTION_NEGATIVE_CONTROLS.json",negative),
    "COMPLETED_ORIGINAL_MODEL_BINDING.json":model_binding_pin,
    "SEMANTIC_OBLIGATIONS.json":obligation_pin,
    "SEMANTIC_OBLIGATION_RELATIONS.json":scope_pin,
    "COMPLETE_ORIGINAL_SEMANTIC_CORE.json":core_result_pin,
    "FULL_SEMANTIC_INPUTS.json":core_input_pin,
    "FULL_SEMANTIC_CONTRACT.json":core_contract_pin}
  proof_rows=proof_writer.resolve(proof_rows)
  pipeline_info=proof_writer.info()
  need(pipeline_info["all_writes_joined"]is True and pipeline_info["original_put_binding_restored"]is True and pipeline_info["distinct_outputs"]==6 and pipeline_info["maximum_observed_pending_payload_bytes"]<=16777216,"all six original final proof writes joined within payload bound")
  need(read(pipeline_path,FINAL_PROOF_WRITES)==pipeline_program,"entire final proof I/O overlap control unchanged")
  R["final_proof_io_overlap"]=dict(program=FINAL_PROOF_WRITES,actual=pipeline_info)
  mark("all_complete_final_proof_writes_joined")
  phase="final complete input/output readback"
  need(read(own/"PHYSICAL_GATE_CHILD.py",PHYSICAL_GATE_CHILD)==gate_child_program,"entire original gate scheduling control unchanged")
  need(read(own/"RECORDED_BINDING_PRELUDE.py",RECORDED_PRELUDE)==prelude_program,"entire record-binding scheduling control unchanged")
  need(read(own/"FULL_SEMANTIC_CORE.py",FULL_CORE)==core_program and read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS)==core_input_raw and read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)==core_contract_raw,"complete new semantic controls unchanged")
  def _final_read_core(item):
   n,b=item;need(read(core_root/relative(n),core_config["files"][n])==b,"all complete original model and population bytes unchanged")
  parallel_final_readback(_final_read_core,core_fixed.items())
  def _final_read_query(item):
   n,b=item;need(read(query_root/relative(n),query_input["files"][n])==b,"all163 complete original query inputs unchanged")
  parallel_final_readback(_final_read_query,query_fixed.items())
  need(read(own/"FP8_QUERY_INTEGRATION.py",QUERY_INTEGRATION)==query_program and read(own/"QUERY_PHYSICAL_GATE.py",QUERY_PHYSICAL_GATE)==query_gate_program and read(own/"QUERY_GROUP_TASK.py",QUERY_TASK)==query_task_program and read(here/"QUERY_FIXED_INPUTS.json",QUERY_FIXED_INPUTS)==query_input_raw,"all complete query controls unchanged")
  need(read(q.physical_parent_index.absolute(),PHYSICAL_PARENT)==physical_parent_raw,"complete actual FP8 parent index unchanged")
  need(read(q.current_parent_index.absolute(),CURRENT_PARENT)==current_parent_raw,"complete actual current c6d8 parent unchanged")
  need(read(own/"VIEW_COMPONENT.py",VIEW_COMPONENT)==view_program and read(own/"VIEW_FIXED_INPUTS.json",VIEW_FIXED_INPUTS)==view_input_raw,"complete new view controls unchanged")
  def _final_read_view(item):
   n,bb=item;need(read(view_root/relative(n),view_input["files"][n])==bb,"all complete view inputs unchanged")
  parallel_final_readback(_final_read_view,view_fixed.items())
  need(read(here/"CONTROL_MANIFEST.json",ORIGINAL_CONTROL_MANIFEST)==original_manifest_raw,"complete original371 control manifest unchanged")
  def _final_read_seen(item):
   path,p=item;read(path,p)
  parallel_final_readback(_final_read_seen,seen.items())
  need(read(q.base_index.absolute(),PARENT)==ix,"final original whole parent index")
  need(read(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK)==model_code and read(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS)==model_input_raw,"new complete binding controls unchanged")
  need(read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])==fixed_model_index==read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"original modeled index remains unchanged")
  need(read(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS)==obligation_raw,"whole source obligation declaration unchanged")
  def _final_read_historical(item):
   name,row=item;need(read(here/relative(row["file"]),row)==historical[name],"complete original semantic SOURCE evidence unchanged")
  parallel_final_readback(_final_read_historical,obligation["historical_source_evidence"].items())
  def _final_read_component(item):
   n,b=item;need(read(package/relative(n))==b,"all28 original component files unchanged")
  parallel_final_readback(_final_read_component,blobs.items())
  for g,_,count in GROUPS:
   need(len(after_rows[g])==count,"all110 final membership")
   def _final_read_output(item):
    n,r=item;need(read(r["path"],r)==joint["after"][g][n],"complete110 final readback")
   parallel_final_readback(_final_read_output,after_rows[g].items())
  R["final_readback_schedule"]=dict(workers=8,retained_result_byte_buffers=False,original_read_and_assertion_calls_unchanged=True,metadata_write_groups=[2,3,2],new_processes=0)
  mark("all_complete_final_input_output_readbacks_done")
  index_pin=put(out/"STATIC_SOURCE_INDEX.json",index);mark("complete_proofs_and_final110_readback")
  R.update(status="PASS_C6D8_VIEW_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS",controller=self_pin,source_index=index_pin,source_gate_qualification="PASS_ORIGINAL64_14_FIVE_GROUPS_QUERY_AND_RECORDED_VIEW_MODEL",model_qualification=model_binding_pin,modeled_physical_index=model_inputs["physical_index"],model_scope=model_binding["model_semantic_scope"],model_records_reverified=True,semantic_obligations=obligation_pin,semantic_obligation_relations=scope_pin,parent_index=CURRENT_PARENT,original_FP8_parent_index=PHYSICAL_PARENT,current_view_model_binding=view_model_binding,view_specification=pin(view_fixed["PATCH_SPEC.json"]),full_source_inverse=proof_rows["COMPLETE_VIEW110_INVERSE.json.zlib"],changed_functions_from_current_c6d8_parent=2,changed_source_files_from_current_c6d8_parent=3,all28_clients_unchanged_from_current_c6d8=True,other4458_c6d8_functions_unchanged=True,construction_donor_index=PARENT,query_models=query_result_pin,query_group_actual=query_actual_pin,complete_model_corners=projection_scope,getter32_source_corner=pin(fixed["GETW32_ACTUAL_SOURCE_INDEX.original.json"]),component=COMPOSE,counts=physical_context["counts"],changed_old_functions_from_ef9b=42,changed_functions_from_actual_FP8_parent=4,new_functions_from_ef9b=1,new_functions_from_actual_FP8_parent=0,other4417_ef9b_functions_unchanged=True,other4456_FP8_parent_functions_unchanged=True,all_original_ABI_preserved=True,changed_source_files=37,changed_client_files_from_ef9b=2,all28_clients_unchanged_from_actual_FP8_parent=True,other26_client_files_unchanged_from_ef9b=True,all110_both_orders_equal=True,all110_both_inverses_equal_parent=True,all64_original14_structural_checks=True,all_SSA2047_and_declarations_unique=True,all_CFGs_reachable=True,exact32_original_P8_table_unchanged=True,all4427_nonquery_nongetter_model_bodies_and_calls_unchanged=True,complete_query_whole_body_projection_explicit=True,all_query_original_populations_reexecuted=True,projection_negative_controls=8,original32_projection_negatives=4,query_projection_negatives=4,all_inputs_unchanged=True,proofs=proof_rows,full_SOURCE_admission="PASS_ORIGINAL64_14_FIVE_GROUPS_QUERY_AND_RECORDED_VIEW_MODEL")
 except BaseException as e:
  R.update(status="FAIL_C6D8_VIEW_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  if gate_channel is not None:gate_channel.close()
  if query_task is not None:query_task.cleanup()
  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
  rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema="r47.f32-view-c6d8.complete-source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),proofs=R.get("proofs"),actual_source=R.get("source_gate_qualification"),actual_model=R.get("model_qualification"),scope=R["scope"],full_original_semantic_core_reexecuted=R["full_original_semantic_core_reexecuted"],full_SOURCE_admission=R["full_SOURCE_admission"],pending_historical_semantic_groups=R["pending_historical_semantic_groups"],historical_semantic_core=R.get("historical_semantic_core"),full_semantic_contract=R.get("full_semantic_contract"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_C6D8_VIEW_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS"else 1
if __name__=="__main__":raise SystemExit(main())
