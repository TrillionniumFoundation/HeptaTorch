"""Bind complete c6d8e813 FP8/query physical SOURCE and all actual model records to the original fresh65 builder."""
import ast,copy,hashlib,json,stat,struct,sys,types,zlib
from pathlib import Path
SC_PIN={"bytes":88101,"sha256":"9ac09bcad4e03729ae46352bf582f37c7fd527b24330b55c90cf7190eafd3086"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
OPERATOR={"bytes":17730,"sha256":"78583a7b3e1002dfb5aaea21d083fd55814fab0b93a2e258109053f27ee29206"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
ADMISSION="PASS_ORIGINAL64_14_FIVE_GROUPS_AND_ALL_QUERY_COMPONENT_MODELS"
SOURCE_STATUS="PASS_FP8_QUERY8106_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key "+str(k));d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized exact relative member");return p
def module(read,e,name,expected=None):
 b=read(e)
 if expected is not None:need(pin(b)==ident(expected),"entire fixed module "+name)
 ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(b,e["path"],"exec"),m.__dict__);return m
def closed(root,names):
 p=Path(root);seen=set()
 for child in p.rglob("*"):
  need(not child.is_symlink()and(stat.S_ISREG(child.lstat().st_mode)or stat.S_ISDIR(child.lstat().st_mode)),"ordinary closed member")
  if child.is_file():seen.add(child.relative_to(p).as_posix())
 need(seen==set(names),"exact complete physical directory membership "+str(root))
def completed_models(read,SC,I,H,context,fixed,registry):
 here=Path(SC["source_controls"]);out=Path(SC["proposal"]);contract=parse(fixed["MODEL_SOURCE_INPUTS.json"])
 B=parse(read(I["model_binding"]));need(B["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110","actual original getter7/FP8 model binding")
 archive=here/"model_records";lock=parse(fixed["model_records/LOCK.json"]);mf=parse(fixed["model_records/MANIFEST.json"])
 need(pin(fixed["model_records/MANIFEST.json"])==lock["manifest"]and len(mf["files"])+2==70,"complete original model archive")
 closed(archive,set(mf["files"])|{"MANIFEST.json","LOCK.json"})
 rows={n:fixed["model_records/"+n]for n in mf["files"]}
 for n,e in mf["files"].items():need(pin(rows[n])==ident(e),"complete original model archive member")
 need(pin(rows["VERIFY.py"])==contract["archive_verifier"],"fixed strict original metadata reader")
 V=module(read,dict(path=str(archive/"VERIFY.py"),**pin(rows["VERIFY.py"])),"_fp8_model_archive_reader",contract["archive_verifier"])
 need(V.main()==0,"complete original actual model archive verification")
 modeled=parse(read(contract["physical_index"]));need(pin(fixed["MODELED_PHYSICAL_INDEX.original.json"])==ident(contract["physical_index"]),"fixed actually modeled physical endpoint")
 need(B["fixed_modeled_index"]==contract["physical_index"]and B["counts"]==context["counts"],"complete actual model endpoint linkage")
 for group,_,count in GROUPS:
  need(len(modeled[group])==count and set(modeled[group])==set(I[group])==set(B["all110"][group]),"complete modeled110 population")
  for name,e in modeled[group].items():
   b=read(e);need(b==context["after"][group][name]and B["all110"][group][name]==dict(modeled=e,source_candidate=pin(b)),"all modeled and current physical bytes identical")
 for key in("all_actual_model_results_equal_completed_record","all_original_4_8_130_4_32_6_and1302_8","all32_complete_body_projection","all4428_ordinary_HIA_bodies_and_calls_unchanged","original_P8_full36_table_unchanged","physical_source_not_projected"):
  need(B[key]is True,"entire model binding predicate "+key)
 for key in("original_models_replayed","HIA_interpreter_executed","compiler_executed","native_executed"):need(B[key]is False,"record-binding execution scope")
 original=rows["records/model-validation-v1/CHECK_MODELS.py"];oqraw=rows["records/model-validation-v1/INPUTS.json"];oq=parse(oqraw)
 previous_raw=rows["records/model-validation-v1/REPORT.json"];previous=parse(previous_raw)
 need(pin(original)==contract["original_postcheck"]and pin(oqraw)==contract["original_postcheck_inputs"]and pin(previous_raw)==ident(contract["completed_postcheck"]),"whole original model postcheck programs and inputs")
 need(B["unchanged_readonly_postcheck"]==contract["original_postcheck"]and B["completed_postcheck"]==contract["completed_postcheck"],"original postcheck identity")
 inverse=parse(read(B["output_locator_inverse"]));current_q=inverse["whole_after_utf8"].encode()
 need(inverse["whole_before_utf8"].encode()==oqraw and pin(oqraw)==inverse["before"]and pin(current_q)==inverse["after"]and inverse["field"]=="output","whole one-field output locator inverse")
 old=inverse["before_token"].encode();new=inverse["after_token"].encode()
 need(oqraw.count(old)==1 and current_q.count(new)==1 and oqraw.replace(old,new,1)==current_q and current_q.replace(new,old,1)==oqraw,"entire original postcheck declaration inverse")
 cq=parse(current_q);need(cq==dict(oq,output=str(out/"original-model-record-recheck")),"only declared current output locator")
 receipt=parse(read(B["readonly_recheck_receipt"]));request=parse(read(receipt["request"]))
 need(request["argv"]==["/usr/bin/python3","-I","-S","-B","-c",original.decode(),current_q.decode()]and request["cwd"]=="/home/qian-qi/HeptaTorch-work"and request["env"]=={}and request["stdin"]is None,"complete actual original postcheck launch")
 need(request["timeout_seconds"]==90 and request["child_code_enforced_cpu_seconds"]==30 and request["child_code_enforced_address_space_bytes"]==2147483648 and request["child_code_enforced_alarm_seconds"]==90 and request["source_cgroup_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"original read-only child budgets")
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"]is True and receipt["stderr_EOF"]is True and receipt["HIA_executed"]is False and receipt["models_replayed"]is False,"complete actual original postcheck terminal")
 stdout=read(receipt["stdout"]);need(read(receipt["stderr"])==b"","entire postcheck stderr")
 after_raw=read(B["readonly_recheck_report"]);after=parse(after_raw)
 need(set(after)==set(previous),"complete original model result fields")
 clocks={"started_ns","finished_ns"};need(all(type(after[k])is int and type(previous[k])is int for k in clocks),"exact original integer clock fields")
 need(enc({k:v for k,v in after.items()if k not in clocks})==enc({k:v for k,v in previous.items()if k not in clocks}),"all complete original model results except declared two clocks")
 summary=parse(stdout.splitlines()[-1]);need(summary["status"]==after["status"]and summary["report"]==B["readonly_recheck_report"]and summary["counts"]==after["FP8_original_counts"]and summary["execution"]==after["execution"],"whole original postcheck summary")
 for n,b in(("CHECK_MODELS.py",original),("INPUTS.json",current_q)):need(read(dict(path=str(Path(cq["output"])/n),**pin(b)))==b,"actual postcheck complete source and input bytes")
 need(read(oq["binding"])==read(contract["completed_binding"]),"entire original physical model binding")
 return dict(status="PASS_ORIGINAL_GETTER7_AND_FP8_ACTUAL_RECORDS",complete_binding=I["model_binding"],all110_same_bytes=True,models_reexecuted=False,all_original_population_and_negative_records_retained=True)
def source(read,q):
 need(q["schema"]=="r47.fp8-query8106.complete-source-original65-binding.v1"and q.get("ready")is True,"one ready complete FP8 physical endpoint")
 scraw=read(q["source_contract"]);need(pin(scraw)==SC_PIN,"whole fixed current SOURCE contract");SC=parse(scraw)
 need(SC["schema"]=="r47.fp8-query8106.complete-source-original65-contract.v1"and SC["ready"]is True,"one explicit current contract")
 for k in("source_index","static_handoff","source_counts","changed_source_owners","limits","static_authority","source_schema"):
  need(q[k]==SC[k],"exact whole cold/source field "+k)
 need(q["builder"]==SC["original_builder"]==BUILDER and q["machine_measurement_only"]is True and SC["old_native_qualification_inherited"]is False,"original builder and separate new cold qualification")
 registry={}
 def register(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    e=dict(path=v["path"],**ident(v));need(e["path"]not in registry or registry[e["path"]]==e,"one immutable file identity");registry[e["path"]]=e
   for x in v.values():register(x)
  elif type(v)is list:
   for x in v:register(x)
 register(SC)
 def packed_read(e,decode=True):
  need(set(e)=={"compressed","decoded"}and type(e["decoded"]["bytes"])is int and 0<e["decoded"]["bytes"]<200000000,"bounded entire recorded zlib proof")
  register(e);data=read(e["compressed"]);z=zlib.decompressobj();raw=z.decompress(data,e["decoded"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail,"one complete recorded compressed stream")
  raw+=z.flush();need(pin(raw)==ident(e["decoded"]),"complete original decoded proof identity")
  return raw,parse(raw)if decode else None
 def packed_equal(e,value):
  raw,_=packed_read(e,False);need(raw==enc(value),"entire computed canonical proof equals original bytes")
 I=parse(read(q["source_index"]));H=parse(read(q["static_handoff"]));R=parse(read(SC["source_report"]));register(I);register(H);register(R)
 need(I["schema"]==q["source_schema"]=="r47.fp8-query8106.complete-source-index.v1"and I["status"]==H["status"]==R["status"]==SOURCE_STATUS,"actual complete current source endpoint")
 for v in(I,H,R):
  need(v["full_SOURCE_admission"]==ADMISSION and v["full_original_semantic_core_reexecuted"]is True and v["pending_historical_semantic_groups"]==[],"five complete original semantic groups admitted")
 need(I["actual_source"]is True and I["actual_structure"]is True and I["actual_cold"]is None and I["actual_native"]is None and H["actual_cold"]is None and H["actual_native"]is None,"no prior native or cold qualification transferred")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==SC["source_report"]and H["proofs"]==R["proofs"],"complete SOURCE report/index/proof linkage")
 need({k:I[k]for k in COUNT_KEYS}==R["counts"]==q["source_counts"]and I["limits"]==q["limits"]and len(I["limits"])==14,"all physical counts and original limits")
 for k in("all110_both_inverses_equal_parent","all110_both_orders_equal","all4427_nonquery_nongetter_model_bodies_and_calls_unchanged","all64_original14_structural_checks","all_CFGs_reachable","all_SSA2047_and_declarations_unique","all_inputs_unchanged","all_original_ABI_preserved","exact32_original_P8_table_unchanged","model_records_reverified","model_replayed","HIA_interpreter_executed","source_gate_executed"):
  need(R[k]is True,"full original successful SOURCE predicate "+k)
 need((R["changed_client_files_from_ef9b"],R["changed_old_functions_from_ef9b"],R["changed_source_files"],R["new_functions_from_ef9b"],R["other26_client_files_unchanged_from_ef9b"],R["other4419_ef9b_functions_unchanged"],R["projection_negative_controls"])==(2,40,37,1,True,True,8),"exact physical change populations")
 need(R["changed_functions_from_actual_FP8_parent"]==2 and R["new_functions_from_actual_FP8_parent"]==0 and R["other4458_FP8_parent_functions_unchanged"]is True and R["all28_clients_unchanged_from_actual_FP8_parent"]is True and R["all_query_original_populations_reexecuted"]is True and R["complete_query_whole_body_projection_explicit"]is True and R["original32_projection_negatives"]==R["query_projection_negatives"]==4,"complete FP8/query extension and original negative populations")
 for k in("compiler_executed","linker_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(R[k]is False,"SOURCE scope "+k)
 for p,e in SC["all59_actual_files"].items():read(dict(path=p,**e))
 need(len(SC["all59_actual_files"])==59,"all original small source/child records")
 OR=module(read,q["operator_records"],"_fp8_source_actual_operator_records",OPERATOR)
 need(q["static_authority"]=={"source":SC["source_authority"]["receipt"]},"one actual completed SOURCE receipt")
 actual=OR.verify(read,SC["source_authority"],SC["source_expected"])
 need(actual["task_kind"]=="source"and actual["original_task_passed"]is True,"complete original180s/2GiB source actual")
 outer=parse(read(SC["actual_source_report"]));outer_h=parse(read(SC["actual_source_handoff"]));outer_index=parse(read(SC["actual_source_artifacts"]))
 need(outer["status"]=="PASS_ACTUAL_FP8_QUERY8106_COMPLETE_SOURCE_AND_ALL_ORIGINAL_MODELS"and outer["actual_receipt"]==SC["source_authority"]["receipt"],"actual full SOURCE supervisor terminal")
 need(outer["candidate_handoff"]==q["static_handoff"]and outer["report"]==SC["source_report"]and outer["source_index"]==q["source_index"]and outer["counts"]==q["source_counts"],"actual complete SOURCE output identities")
 need(outer["full_SOURCE_admission"]==ADMISSION and outer["full_original_semantic_core_reexecuted"]is True and outer["historical_semantic_core"]==SC["semantic_report"]and outer["pending_historical_semantic_groups"]==[],"original complete semantic execution")
 need(outer_h["report"]==SC["actual_source_report"]and outer_h["status"]==outer["status"],"actual outer H/report linkage")
 need(outer_index["count"]==len(outer_index["files"])==9 and sum(e["bytes"]for e in outer_index["files"].values())==outer_index["bytes"],"complete original nine stage artifacts")
 for e in outer_index["files"].values():read(e)
 here=Path(SC["source_controls"]);manifest_raw=read(SC["source_control_manifest"]);manifest=parse(manifest_raw)
 need(len(manifest["files"])==370 and len(SC["source_files"])==371 and set(manifest["files"])|{"CONTROL_MANIFEST.json"}==set(SC["source_files"]),"full closed371 source controls")
 closed(here,SC["source_files"]);fixed={}
 for n,e in SC["source_files"].items():
  fixed[n]=read(dict(path=str(here/relative(n)),**ident(e)))
  if n!="CONTROL_MANIFEST.json":need(ident(manifest["files"][n])==ident(e),"entire manifest/member identity")
 need(fixed["SOURCE.py"]==read(SC["source_controller"])and fixed["FULL_SEMANTIC_CORE.py"]==read(SC["source_core"]),"complete actually executed source controls")
 for n,b in fixed.items():
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
 component=here/"component";lock=parse(fixed["component/LOCK.json"]);cm=parse(fixed["component/MANIFEST.json"])
 need(pin(fixed["component/MANIFEST.json"])==lock["manifest"]and set(cm["files"])|{"LOCK.json","MANIFEST.json"}==set(lock["members"])and len(lock["members"])==28,"original complete component")
 closed(component,lock["members"])
 for n,e in cm["files"].items():need(pin(fixed["component/"+n])==ident(e),"original component full bytes")
 C=module(read,dict(path=str(component/"COMPOSE.py"),**pin(fixed["component/COMPOSE.py"])),"_fp8_complete_physical_composition",pin(fixed["component/COMPOSE.py"]))
 control={n[len("component/controls/"):]:b for n,b in fixed.items()if n.startswith("component/controls/")}
 need(len(control)==21,"all21 original composition control files")
 parent_raw=read(SC["parent_index"]);need(parent_raw==control["GETW32_EF9B_INDEX.original.json"],"whole original ef9b parent index")
 parent_index=parse(parent_raw);parent={};groups={}
 for g,directory,count in GROUPS:
  need(len(I[g])==len(parent_index[g])==count and set(I[g])==set(parent_index[g]),"all original110 names")
  parent[g]={};groups[g]={}
  for name,e in parent_index[g].items():
   parent[g][name]=read(dict(path=str(Path(SC["parent_assembly"])/directory/relative(name)),**ident(e)))
   row=I[g][name];need(row["path"]==str(Path(SC["assembly"])/directory/relative(name)),"exact new physical compiler path")
   groups[g][name]=read(row)
 context=C.assemble(parent,control,Path(SC["parent_assembly"]))
 physical_parent_raw=read(SC["physical_parent_index"]);physical_parent_index=parse(physical_parent_raw)
 need(I["parent_index"]==SC["physical_parent_index"]and I["construction_donor_index"]==SC["parent_index"],"full current physical parent and construction donor identity")
 physical_parent={};physical_parent_rows={}
 for g,directory,count in GROUPS:
  need(len(physical_parent_index[g])==count and set(physical_parent_index[g])==set(I[g]),"all actual FP8 parent members")
  physical_parent[g]={};physical_parent_rows[g]={}
  for name,e in physical_parent_index[g].items():
   p=str(Path(SC["physical_parent_assembly"])/directory/relative(name));row=dict(path=p,**ident(e))
   physical_parent[g][name]=read(row);physical_parent_rows[g][name]=row
 need(context["after"]==physical_parent,"complete reconstructed FP8 parent equals all actual110 bytes")
 JI=module(read,SC["query_integration"],"_fp8_cold_complete_query_integration",SC["query_integration"])
 PG=module(read,SC["query_physical_gate"],"_fp8_cold_complete_query_physical_gate",SC["query_physical_gate"])
 query_fixed={n[len("query_core/"):]:b for n,b in fixed.items()if n.startswith("query_core/")}
 need(len(query_fixed)==163,"complete unchanged original query control population")
 J=JI.prepare(C,context,query_fixed,fixed["QUERY_FIXED_INPUTS.json"],physical_parent_raw)
 need(J["after"]==groups,"both complete FP8/query composition orders equal all current physical110 inputs")
 physical_context=dict(context);physical_context.update(after=groups,physical_parsed=J["parsed"])
 shape=PG.physical_gate(physical_context,control,Path(SC["assembly"]))
 need(physical_context["counts"]==q["source_counts"]==JI.COUNTS and context["M"].LIMITS==q["limits"],"original current physical64/14/SSA/CFG")
 proofs=H["proofs"]
 need(read(proofs["COMPLETE_110_COMPOSITION.json"])==enc(dict(original_FP8=context["composition"],query8106=J["composition"])),"entire combined composition relationship")
 packed_equal(proofs["PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib"],dict(physical=shape,original_SSA=physical_context["ssa"],full_declarations=physical_context["declarations"],full_CFG=physical_context["cfg"]))
 packed_equal(proofs["COMPLETE_110_INVERSE.json.zlib"],C.full_inverse(context,physical_parent_index))
 packed_equal(proofs["COMPLETE_QUERY110_INVERSE.json.zlib"],JI.inverse(J,I))
 semantic,projection=JI.project(C,context,J,control,groups["source82"][RP])
 packed_equal(proofs["EXACT32_P8_MODEL_VIEW.json.zlib"],projection)
 negative=JI.negatives(C,context,J,control);need(read(proofs["PROJECTION_NEGATIVE_CONTROLS.json"])==enc(negative)and negative["actual_negative_controls"]==8,"all original four and new four exact negative controls")
 source_module=module(read,SC["source_controller"],"_fp8_recorded_source_structure_helpers",SC["source_controller"])
 obligation=parse(fixed["SEMANTIC_OBLIGATIONS.json"])
 need(read(proofs["SEMANTIC_OBLIGATION_RELATIONS.json"])==enc(source_module.scope_relations(obligation,context)),"entire preserved scoped obligation relationship")
 core=parse(read(SC["semantic_report"]))
 need(core["physical_runtime"]==pin(context["after"]["source82"][RP])and core["exact32_projected_runtime"]==pin(semantic),"complete actual five-group query-inverse then32 model identities")
 model_index=copy.deepcopy(physical_parent_index);model_index["model_binding"]=I["model_binding"]
 for g,_,_ in GROUPS:model_index[g]=physical_parent_rows[g]
 model_fact=completed_models(read,SC,model_index,H,context,fixed,registry)
 RV=module(read,SC["record_verifier"],"_fp8_complete_actual_semantic_records",SC["record_verifier"])
 semantic_fact=RV.verify_models(read,SC,model_index,H,context,fixed,actual,registry,module,packed_read)
 QV=module(read,SC["query_record_verifier"],"_fp8_complete_actual_query_records",SC["query_record_verifier"])
 query_fact=QV.verify_records(read,SC,I,H,context,J,JI,fixed,query_fixed,actual,registry,module,packed_read)
 need(I["query_models"]==R["query_models"]==outer["query_models"]==SC["query_models"]and R["query_group_actual"]==outer["query_group_actual"]==SC["query_group_receipt"],"all original query report and actual custody")
 corners=dict(physical_runtime=pin(groups["source82"][RP]),physical_index_parent=ident(SC["physical_parent_index"]),exact_query_inverse_runtime=pin(context["after"]["source82"][RP]),query_inverse_parent110=JI.describe(physical_parent),original32_inverse_semantic_runtime=pin(semantic),five_original_populations_reexecuted_on_complete_declared_projection=True,original_model_binding110_is_exact_query_inverse_corner=True,original_model_binding=I["model_binding"],query_component_models=SC["query_models"],physical_all110_never_projected_for_gate=True,query_group_actual=SC["query_group_receipt"],historical_native_qualification_transferred=False)
 need(read(proofs["COMPLETE_MODEL_CORNERS.json"])==enc(corners)and I["complete_model_corners"]==R["complete_model_corners"]==proofs["COMPLETE_MODEL_CORNERS.json"],"full explicit original model-corner relation")
 need(context["M"].LIMITS==q["limits"]and pin(groups["source82"][BP])==BUILDER,"same original builder and all fourteen limits")
 owners=sorted(n.rsplit("/",1)[1][:-6]for n,b in groups["source82"].items()if "/units/"in n and n.endswith(".hepta")and b!=parent["source82"][n])
 need(owners==q["changed_source_owners"]and len(owners)==35,"all35 changed physical owners")
 for name in("compiler","linker"):
  need(ident(q[name])==SC["original_tools"][name]and pin(read(q[name]))==SC["original_tools"][name],"complete original ELF tool")
 for p,e in registry.items():read(e)
 fact=dict(status="PASS_COMPLETE_FP8_QUERY_SOURCE_AND_ALL_ACTUAL_SEMANTIC_RECORDS_FOR_FRESH65",source_index=q["source_index"],source_authority=SC["source_authority"],actual_operator_source=actual,full_SOURCE_admission=ADMISSION,counts=physical_context["counts"],changed_source_owners=owners,complete110_both_orders_and_inverses=True,original64_all14_SSA_CFG_unchanged=True,exact32_projection_and_original36_table=proofs["EXACT32_P8_MODEL_VIEW.json.zlib"],original_getter7_and_FP8=model_fact,original_five_groups=semantic_fact,original_query_groups=query_fact,model_corners=proofs["COMPLETE_MODEL_CORNERS.json"],source_controls=SC["source_control_manifest"],all371_source_controls_read=True,all59_actual_small_records_read=True,all163_original_query_inputs_read=True,all35_original_semantic_inputs_read=True,all28_clients_unchanged_during_cold_input_check=True,client_changes_from_ef9b=2,source_qualification_from_current_actual_only=True,HIA_executed_by_binding=False,models_reexecuted=False,compiler_executed=False,native_executed=False,old_native_qualification_inherited=False)
 M=module(read,I["source82"][BP],"_getw32_original_cold_builder",BUILDER)
 need(M.LIMITS==context["M"].LIMITS==q["limits"]and M.SUPPORT==context["M"].SUPPORT,"unchanged entire original cold builder/supports/limits")
 builder_path=Path(I["source82"][BP]["path"]);inspector=I["source82"]["tools/stack_budget/inspect_stack.py"]
 need(Path(M.__file__)==builder_path and M.ROOT==builder_path.resolve().parents[2],"physical original builder self-file and repository root")
 need(Path(inspector["path"])==M.ROOT/"tools/stack_budget/inspect_stack.py"and inspector["sha256"]==M.INSPECTOR and pin(read(inspector))==ident(inspector),"original complete physical stack inspector")
 fact["physical_cold_builder"]=dict(source=I["source82"][BP],stack_inspector=inspector,original_code_unchanged=True,static_composition_module_not_used_for_cold=True)
 return dict(builder=M,index=I,groups=groups,handoff=H,fact=fact)
def verify(read,q):
 v=source(read,q);M,I=v["builder"],v["index"];source82=v["groups"]["source82"]
 OR=module(read,q["operator_records"],"_current_cold_operator_records",OPERATOR)
 need(q["cold_expected"]["task_kind"]=="cold"and q["cold_expected"]["timeout_seconds"]==600 and q["cold_expected"]["memory_max_bytes"]==4294967296 and q["cold_expected"]["exit_code"]==0,"original600s/4GiB actual cold")
 r=OR.verify(read,q["cold_authority"],q["cold_expected"])
 H=json.loads(read(q["cold_handoff"]));R=json.loads(read(q["cold_report"]));J=json.loads(read(H["original65"]))
 assert H["report"]==q["cold_report"]and H["native"]==R["native"]==q["native"]
 assert R["status"]==H["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"
 assert R["source_index"]==q["source_index"]and R["original65"]==H["original65"]and len(R["children"])==65
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(J["units"])+1==65 and J["units_planned"]==64 and J["limits"]==M.LIMITS
 assert J["complete_core_bodies_matched"]==I["functions"]==q["source_counts"]["functions"] and J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 root=Path(H["original65"]["path"]).parent;objects=[]
 for row,p in zip(J["units"],J["processes"][:64]):
  n=row["name"];assert p["name"]==n and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
  b=source82["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"]
  assert read(dict(path=str(root/(n+".hepta")),**pin(b)))==b
  ob=read(dict(path=str(root/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])and len(ob)<=M.LIMITS["object_bytes"]
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)
  assert read(dict(path=str(root/(n+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b"";objects.append(ob)
 payload=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 p=J["processes"][-1];assert p["name"]=="link"and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
 assert read(dict(path=str(root/"link.request.bin"),bytes=p["input_bytes"],sha256=p["input_sha256"]))==payload and len(payload)<=M.LIMITS["link_bytes"]
 nb=read(q["native"]);assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",nb,16)==(2,62)
 assert read(dict(path=str(root/"link.stderr"),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b""
 for i,c in enumerate(R["children"]):
  tool=str(root/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert c==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""})
 for n,e in J["inputs"].items():read(dict(path=n,**e))
 for e in R["watched_inputs"].values():read(e)
 return M,I,dict(status="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY",source=v["fact"],native=q["native"],source_index=q["source_index"],cold_authority=q["cold_authority"],actual_operator_cold=r,new_local_execution=True,new_CI_execution=False,original_ai395_jobs_recovered=False)
