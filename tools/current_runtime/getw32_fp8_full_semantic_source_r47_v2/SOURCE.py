"""Full physical SOURCE and all five original semantic populations on the current exact HIA/client endpoint."""
import argparse,ast,concurrent.futures,hashlib,json,os,resource,stat,sys,time,traceback,types,zlib
from pathlib import Path
COMPOSE={"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"}
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
MODEL_CHECK={"bytes":9067,"sha256":"940ab7c98d63b2adf1356c849bdea3a9af4fa372f2d8a1f144f8bc887b328a76"}
MODEL_INPUTS={"bytes":1977,"sha256":"e570ffac0b852f6577f0aac2378274d4c8c53c508fba82a85bfad19cf8a743d7"}
OBLIGATIONS={"bytes":8624,"sha256":"9cc5d2c5f84dcbcd1d8216a1ea99e4310babf437c16cb5389a942ca834c9a3e2"}
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
FULL_CORE={"bytes":37362,"sha256":"b2283cca52c880beec86af6f724cb7a41d1163cef8b4d6519625cc322a4c3f9c"}
FULL_INPUTS={"bytes":5535,"sha256":"e91f9f045204dafe70792b91396183de8844971ad25f291a38723659c25766f0"}
FULL_CONTRACT={"bytes":2986,"sha256":"efe7b2ebc4aeb92e21652018cf2de6ffead64abc64c84b94c45fc558d4552ca0"}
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
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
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
def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,6);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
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
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True);a.add_argument("--base-assembly",type=Path,required=True);a.add_argument("--base-index",type=Path,required=True);a.add_argument("--output",type=Path,required=True);q=a.parse_args()
 package=q.package.absolute();base=q.base_assembly.absolute();out=q.output.absolute()
 need(base.is_dir()and package.is_dir()and not out.exists()and base not in out.parents and out not in base.parents,"fresh isolated structural candidate")
 out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic();cpu=time.process_time_ns();monotonic_start=time.monotonic_ns();phases=[]
 def mark(name):
  r=dict(name=name,elapsed_ns=time.monotonic_ns()-monotonic_start,cpu_ns=time.process_time_ns()-cpu);phases.append(r)
  print(json.dumps(dict(structure_phase=r),sort_keys=True),flush=True)
 R=dict(schema="r47.getw32-fp8.complete-source.v1",status="STARTING",started_ns=started,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),source_gate_qualification=None,model_qualification=None,cold_qualification=None,native_qualification=None,source_gate_executed=True,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 R.update(scope="PHYSICAL_SOURCE_WITH_BOUND_GETTER7_FP8_AND_ALL_FIVE_ORIGINAL_SEMANTIC_GROUPS",full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING))
 phase="fixed inputs"
 try:
  self_pin=put(out/"SOURCE.py",read(Path(__file__).absolute()));put(out/"INPUTS.json",dict(package=str(package),base_assembly=str(base),base_index=str(q.base_index.absolute()),output=str(out),controller=self_pin))
  here=Path(__file__).absolute().parent
  core_program=read(here/"FULL_SEMANTIC_CORE.py",FULL_CORE);core_input_raw=read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS);core_contract_raw=read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)
  core_config=parse(core_input_raw);core_contract=parse(core_contract_raw);core_root=here/"semantic_core"
  need(core_config["original_outer_resource"]==R["resource"]==core_contract["outer_resource"],"all original semantic populations share unchanged180s/2GiB")
  need({p.relative_to(core_root).as_posix()for p in core_root.rglob("*")if p.is_file()}==set(core_config["files"])and len(core_config["files"])==35,"closed complete original semantic input set")
  core_fixed={n:read(core_root/relative(n),r)for n,r in core_config["files"].items()}
  for n,b in core_fixed.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  ast.parse(core_program,"FULL_SEMANTIC_CORE.py");compile(core_program,"FULL_SEMANTIC_CORE.py","exec")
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
  put(out/"PARENT_SOURCE_INDEX.original.json",ix);put(out/"INPUT_LOCATOR_PROJECTION.json",dict(parent_index=PARENT,raw_parent_index_unchanged=True,complete110=locators,only_file_locations_selected=True))
  mark("all110_and28component_inputs_complete")
  phase="both complete110 composition orders"
  context=C.assemble(groups,fixed,base);mark("both110_orders_and_inverses")
  phase="physical candidate durable writes"
  todo=[(g,directory,n,b)for g,directory,_ in GROUPS for n,b in context["after"][g].items()]
  need(len(todo)==110 and len({str(out/"candidate"/d/relative(n))for _,d,n,_ in todo})==110,"one independent path per output")
  def one(row):
   g,d,n,b=row;p=out/"candidate"/d/relative(n);return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(one,r)for r in todo]
   written=[future.result()for future in futures]
  after_rows={g:{}for g,_,_ in GROUPS};actual_groups={g:{}for g,_,_ in GROUPS}
  for g,n,row in written:after_rows[g][n]=row;actual_groups[g][n]=read(row["path"],row)
  need(actual_groups==context["after"],"complete durable physical110 bytes")
  context["after"]=actual_groups;mark("complete110_fsync_readback")
  phase="original64_14_SSA_CFG"
  shape=C.physical_gate(context,fixed,out/"candidate");mark("all64_original14_SSA_CFG")
  phase="exact P8 relation and negative boundaries"
  semantic,projection=C.model_view(context,fixed,actual_groups["source82"][C.RP]);negative=C.projection_negative_controls(context,fixed)
  need(len(negative["negative_controls"])==4 and all(r["rejected"]for r in negative["negative_controls"]),"four actual exact-input rejection controls")
  mark("exact32_projection_and_four_rejections")
  scope_proof=scope_relations(obligation,context)
  obligation_pin=put(out/"SEMANTIC_OBLIGATIONS.json",obligation_raw);scope_pin=put(out/"SEMANTIC_OBLIGATION_RELATIONS.json",scope_proof)
  phase="complete original model records and identical physical110"
  V=types.ModuleType("_getw32_fp8_complete_source_model_binding");V.__file__=str(here/"MODEL_BINDING_CHECK.py");exec(compile(model_code,V.__file__,"exec"),V.__dict__)
  model_binding=V.verify(model_inputs,here/"model_records",actual_groups,context,out,read,put,parse,enc)
  need(model_binding["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and model_binding["original_models_replayed"]is False,"actual original models bound without replay")
  model_binding_pin=put(out/"COMPLETED_ORIGINAL_MODEL_BINDING.json",model_binding)
  mark("original_model_records_reverified_no_model_replay")
  phase="all five complete original semantic populations"
  R.update(HIA_interpreter_executed=True,model_replayed=True)
  Core=types.ModuleType("_joint_complete_original_semantic_core");Core.__file__=str(here/"FULL_SEMANTIC_CORE.py");exec(compile(core_program,Core.__file__,"exec"),Core.__dict__)
  core_result=Core.verify(context,semantic,after_rows,core_fixed,core_root,out/"full-semantic-core",read,put,packed,mark)
  need(core_result["status"]=="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and core_result["all_original_populations_retained"]is True and core_result["all_verifier_callables_original"]is True,"all five complete original populations actually executed")
  core_result_pin=put(out/"COMPLETE_ORIGINAL_SEMANTIC_CORE.json",core_result);core_input_pin=put(out/"FULL_SEMANTIC_INPUTS.json",core_input_raw);core_contract_pin=put(out/"FULL_SEMANTIC_CONTRACT.json",core_contract_raw)
  R.update(full_original_semantic_core_reexecuted=True,pending_historical_semantic_groups=[],historical_semantic_core=core_result_pin,full_semantic_contract=core_contract_pin,full_semantic_inputs=core_input_pin)
  index=dict(schema="r47.getw32-fp8.complete-source-index.v1",status="PASS_COMPLETE_PHYSICAL_SOURCE_AND_ORIGINAL_SEMANTIC_CORE",**context["counts"],limits=dict(context["M"].LIMITS),source82=after_rows["source82"],client14=after_rows["client14"],canonical_client14=after_rows["canonical_client14"],parent_index=dict(path=str(q.base_index.absolute()),**pin(ix)),modeled_physical_index=model_inputs["physical_index"],model_binding=model_binding_pin,actual_structure=True,actual_source=True,actual_model=dict(scope=model_binding["model_semantic_scope"],binding=model_binding_pin,original_models_replayed=False,historical_semantic_core=core_result_pin,historical_groups_reexecuted=True),actual_cold=None,actual_native=None)
  index.update(scope=R["scope"],semantic_obligations=obligation_pin,semantic_obligation_relations=scope_pin,full_semantic_contract=core_contract_pin,full_semantic_inputs=core_input_pin,historical_semantic_core=core_result_pin,full_original_semantic_core_reexecuted=True,full_SOURCE_admission="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",pending_historical_semantic_groups=[])
  inverse=C.full_inverse(context,index)
  proof_rows={
   "COMPLETE_110_COMPOSITION.json":put(out/"COMPLETE_110_COMPOSITION.json",context["composition"]),
   "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":packed(out/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",dict(physical=shape,original_SSA=context["ssa"],full_declarations=context["declarations"],full_CFG=context["cfg"])),
   "COMPLETE_110_INVERSE.json.zlib":packed(out/"COMPLETE_110_INVERSE.json.zlib",inverse),
   "EXACT32_P8_MODEL_VIEW.json.zlib":packed(out/"EXACT32_P8_MODEL_VIEW.json.zlib",projection),
   "PROJECTION_NEGATIVE_CONTROLS.json":put(out/"PROJECTION_NEGATIVE_CONTROLS.json",negative),
   "COMPLETED_ORIGINAL_MODEL_BINDING.json":model_binding_pin,
   "SEMANTIC_OBLIGATIONS.json":obligation_pin,
   "SEMANTIC_OBLIGATION_RELATIONS.json":scope_pin,
   "COMPLETE_ORIGINAL_SEMANTIC_CORE.json":core_result_pin,
   "FULL_SEMANTIC_INPUTS.json":core_input_pin,
   "FULL_SEMANTIC_CONTRACT.json":core_contract_pin}
  phase="final complete input/output readback"
  need(read(here/"FULL_SEMANTIC_CORE.py",FULL_CORE)==core_program and read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS)==core_input_raw and read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)==core_contract_raw,"complete new semantic controls unchanged")
  for n,b in core_fixed.items():need(read(core_root/relative(n),core_config["files"][n])==b,"all complete original model and population bytes unchanged")
  for path,p in seen.items():read(path,p)
  need(read(q.base_index.absolute(),PARENT)==ix,"final original whole parent index")
  need(read(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK)==model_code and read(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS)==model_input_raw,"new complete binding controls unchanged")
  need(read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])==fixed_model_index==read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"original modeled index remains unchanged")
  need(read(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS)==obligation_raw,"whole source obligation declaration unchanged")
  for name,row in obligation["historical_source_evidence"].items():need(read(here/relative(row["file"]),row)==historical[name],"complete original semantic SOURCE evidence unchanged")
  for n,b in blobs.items():need(read(package/relative(n))==b,"all28 original component files unchanged")
  for g,_,count in GROUPS:
   need(len(after_rows[g])==count,"all110 final membership")
   for n,r in after_rows[g].items():need(read(r["path"],r)==context["after"][g][n],"complete110 final readback")
  index_pin=put(out/"STATIC_SOURCE_INDEX.json",index);mark("complete_proofs_and_final110_readback")
  R.update(status="PASS_COMPLETE_PHYSICAL_SOURCE_AND_ORIGINAL_SEMANTIC_CORE",controller=self_pin,source_index=index_pin,source_gate_qualification="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",model_qualification=model_binding_pin,modeled_physical_index=model_inputs["physical_index"],model_scope=model_binding["model_semantic_scope"],model_records_reverified=True,semantic_obligations=obligation_pin,semantic_obligation_relations=scope_pin,parent_index=PARENT,getter32_source_corner=pin(fixed["GETW32_ACTUAL_SOURCE_INDEX.original.json"]),component=COMPOSE,counts=context["counts"],changed_old_functions=39,new_functions=1,other4420_original_functions_unchanged=True,all_original_ABI_preserved=True,changed_source_files=37,changed_client_files=2,other26_client_files_unchanged=True,all110_both_orders_equal=True,all110_both_inverses_equal_parent=True,all64_original14_structural_checks=True,all_SSA2047_and_declarations_unique=True,all_CFGs_reachable=True,exact32_original_P8_table_unchanged=True,all4428_ordinary_model_functions_and_calls_unchanged=True,projection_negative_controls=4,all_inputs_unchanged=True,proofs=proof_rows,full_SOURCE_admission="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS")
 except BaseException as e:
  R.update(status="FAIL_COMPLETE_PHYSICAL_SOURCE_AND_ORIGINAL_SEMANTIC_CORE",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
  rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema="r47.getw32-fp8.complete-source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),proofs=R.get("proofs"),actual_source=R.get("source_gate_qualification"),actual_model=R.get("model_qualification"),scope=R["scope"],full_original_semantic_core_reexecuted=R["full_original_semantic_core_reexecuted"],full_SOURCE_admission=R["full_SOURCE_admission"],pending_historical_semantic_groups=R["pending_historical_semantic_groups"],historical_semantic_core=R.get("historical_semantic_core"),full_semantic_contract=R.get("full_semantic_contract"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE_PHYSICAL_SOURCE_AND_ORIGINAL_SEMANTIC_CORE"else 1
if __name__=="__main__":raise SystemExit(main())
