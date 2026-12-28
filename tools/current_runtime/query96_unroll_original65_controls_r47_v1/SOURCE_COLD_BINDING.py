"""Bind the exact completed query96-unroll SOURCE to a fresh original64+link build."""
import ast,base64,copy,hashlib,json,struct,sys,types,zlib
from pathlib import Path
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
OPERATOR={"bytes":14559,"sha256":"2a006463591ba62a4011ca4d0ab7e5c103d78ac7dec39237d7a71a2b292c8449"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
NEW_INDEX={"bytes":38145,"sha256":"7ce1dd7140cc4969613f1d9352b1d09b7146aeaef5beafffdb6c6f29847c2973"}
NEW_REPORT={"bytes":73077,"sha256":"794ebb78d81cbd7f480fa44c1353f62800566545d7d3c12f4e74205479ecef29"}
NEW_HANDOFF={"bytes":8388,"sha256":"2cdbd0cc0a4cab1485b294af34c5e193262996e5ca6ed582a755bc3fee932daa"}
NEW_COUNTS={"functions":4459,"blocks":44228,"instructions":210862,"external_calls":25197,"unit_count":64}
SOURCE={"bytes":40266,"sha256":"0b39698e685aa70086e3a3d57c7d4d264e033ada6d2ab981e69af4b387c1fa39"}
INTEGRATION={"bytes":21841,"sha256":"c75a0c51611fee6beb9963c52cb78946bb1897419743f2a7b28255add954ce82"}
QUERY_INTEGRATION={"bytes":14584,"sha256":"1915f19cf987ed52e76b8c6a17817a676abe258a6401c4e4f2a2d26bc9f7673c"}
SOURCE_STATUS="PASS_QUERY96_UNROLL_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY"
NEW_TOOLS={"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}}
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
OWNER="tools/current_runtime/source/units/scan3920v1_28.hepta"
TARGET="gradient_get_public"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate record key "+k);out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(read,e,name,expected=None):
 b=read(e)
 if expected is not None:need(pin(b)==ident(expected),"complete fixed module "+name)
 ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,e["path"],"exec"),m.__dict__);return m
def packed(read,e):
 need(e["codec"]=="zlib"and type(e["decoded"]["bytes"])is int and 0<e["decoded"]["bytes"]<200000000,"bounded complete zlib proof")
 original=read(e["file"]);d=zlib.decompressobj();raw=d.decompress(original,e["decoded"]["bytes"]+1)
 need(len(raw)<=e["decoded"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"single complete proof stream")
 raw+=d.flush();need(pin(raw)==ident(e["decoded"]),"whole decoded proof pin");return raw,parse(raw)
def restore(read,entry,after,index,parent,schema):
 raw,inv=packed(read,entry)
 need(inv["schema"]==schema and inv["whole_forward_inverse"]is True,"explicit whole110 inverse schema")
 need(inv["before_index"]==parent and inv["after_index"]==index,"both entire original index objects")
 need(set(inv["groups"])=={g for g,_,_ in GROUPS},"all three exact roles")
 before={}
 for group,folder,count in GROUPS:
  rows=inv["groups"][group];need(len(rows)==count and set(rows)==set(index[group])==set(parent[group])==set(after[group]),"exact whole110 inverse population")
  before[group]={}
  for name,e in rows.items():
   b=e["before_utf8"].encode();a=e["after_utf8"].encode()
   need(pin(b)==ident(e["before"])==ident(parent[group][name])and pin(a)==ident(e["after"])==ident(index[group][name])and a==after[group][name],"complete member forward and inverse equality")
   before[group][name]=b
 return before
def donor_rebuild(read,SC,fixed,config,before,I,M,U,G):
  P=Path;here=P(SC["source_controls"]);base=P(SC["construction_assembly"])
  enc,parse,pin,ident,need=U.enc,U.parse,U.pin,U.ident,U.need
  def module(name,path,expected=None):
   raw=read(dict(path=str(path),**ident(expected or config["files"][P(path).relative_to(here).as_posix()])))
   m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical original construction manifest")
  runtime,units,summary=G.original_gate(M,before,base)
  need(runtime==before["source82"][RP]and len(units)==64,"complete original construction64")
  oldp=M.parse_source(runtime)
  HIA=module("HIA_APPLY",here/"component/HIA_APPLY.py",config["files"]["component/HIA_APPLY.py"])
  HS=parse(fixed["component/HIA_PATCH_SPEC.json"]);old,new=HIA.function_pair(HS)
  need(oldp["definitions"][TARGET]==old and pin(before["source82"][OWNER])==ident(HS["owner"]),"complete getter and owner preimages")
  after={g:dict(files)for g,files in before.items()}
  after["source82"][RP]=HIA.apply(runtime,"repaired0ebe",HS)
  after["source82"][OWNER]=HIA.apply(before["source82"][OWNER],"owner",HS)
  np=M.parse_source(after["source82"][RP])
  need(np["signatures"]==oldp["signatures"]and np["calls"]==oldp["calls"]and set(np["definitions"])==set(oldp["definitions"]),"all aggregate ABI and ordered calls")
  for name,body in oldp["definitions"].items():need(np["definitions"][name]==(new if name==TARGET else body),"one changed complete HIA definition")
  need({k:np[k]-oldp[k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=0,instructions=6),"exact six-instruction HIA delta")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no old native image transferred")
  m["name"]="current96_integral_leaf_diagnostics_graph_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
  changed_entries=[]
  for entry in m["units"]:
   if PREFIX+"/"+entry["path"]==OWNER:
    need("expected_object_sha256"not in entry,"no original owner object identity transferred")
    entry["sha256"]=pin(after["source82"][OWNER])["sha256"];changed_entries.append(entry["name"])
  need(changed_entries==["scan3920v1_28"],"one original native owner")
  after["source82"][MP]=enc(m)
  back_m=copy.deepcopy(m);back_m["name"]=manifest["name"];back_m["runtime"]=copy.deepcopy(manifest["runtime"])
  for current,original in zip(back_m["units"],manifest["units"]):
   if PREFIX+"/"+current["path"]==OWNER:current["sha256"]=original["sha256"]
  need(enc(back_m)==before["source82"][MP],"complete manifest inverse")
  Post=module("_post28_exact_apply",here/"POST28_APPLY.py",config["files"]["POST28_APPLY.py"]);PS=parse(fixed["POST28_SPEC.json"])
  Diag=module("APPLY",here/"component/APPLY.py",config["files"]["component/APPLY.py"]);DS=parse(fixed["component/PATCH_SPEC.json"])
  GS=parse(fixed["GRAPH_SPEC.json"]);gb=GS["whole_before_utf8"].encode();ga=GS["whole_after_utf8"].encode()
  need(pin(gb)==GS["before"]and pin(ga)==GS["after"],"whole original graph request pair")
  def replace_once(body,old,new):
   need(body.count(old)==1,"one exact complete edit");result=body.replace(old,new,1)
   need(result.count(new)==1 and result.replace(new,old,1)==body,"whole unique edit inverse");return result
  def client_parts(body,spec,role,reverse=False):
   names=["backward","physical_backward_metadata"]
   if reverse:names.reverse()
   for name in names:
    pair=spec["clients"][role][name];a=pair["after"if reverse else"before"];b=pair["before"if reverse else"after"]
    need(pin(a["whole_utf8"].encode())==ident(a)and pin(b["whole_utf8"].encode())==ident(b),"complete client function identities")
    body=replace_once(body,a["whole_utf8"].encode(),b["whole_utf8"].encode())
   return body
  middle={};client_order_proof={}
  for group,directory,count in U.GROUPS:
   if group=="source82":continue
   name="heptatorch/_tensor.py";b=before[group][name]
   first=Post.apply(b,group,PS)
   need(first==fixed["component/original/"+group+"/_tensor.py"],"exact b85 client intermediate")
   diagnostic=Diag.apply(first,group,DS)
   need(diagnostic==fixed["component/candidate/"+group+"/_tensor.py"],"exact actual160 modeled client intermediate")
   result=replace_once(diagnostic,gb,ga)
   alternate=client_parts(client_parts(replace_once(b,gb,ga),PS,group),DS,group)
   need(result==alternate,"both complete graph/diagnostic composition orders equal")
   restored=client_parts(client_parts(replace_once(result,ga,gb),DS,group,True),PS,group,True)
   need(restored==b,"entire client three-stage inverse")
   for pair in DS["clients"][group].values():
    if isinstance(pair,dict)and "after"in pair and "whole_utf8"in pair["after"]:need(result.count(pair["after"]["whole_utf8"].encode())==1,"all final diagnostic methods bound")
   classes=[n for n in ast.parse(result).body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"];need(len(classes)==1,"one graph session")
   methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"];need(len(methods)==1,"one request method")
   method=methods[0];need(b"".join(result.splitlines(keepends=True)[method.lineno-1:method.end_lineno])==ga,"complete final graph request body")
   after[group][name]=result;middle[group]=first
   client_order_proof[group]=dict(before=pin(b),post28=pin(first),diagnostics160=pin(diagnostic),after=pin(result),graph_first_final=pin(alternate),whole_forward_inverse=True,both_orders_equal=True)
  return after,dict(client_composition_orders=client_order_proof,construction_summary=summary,changed_source_members=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]))
def control_correction(read,SC,fixed,manifest_raw):
 e=SC["source_control_correction"];proof=parse(read(e))
 need(proof["schema"]=="r47.query96.unroll.complete128-control-correction.v2"and proof["original_count"]==proof["current_count"]==128 and proof["unchanged_count"]==124,"explicit parser-observation correction")
 current=dict(fixed);current["CONTROL_MANIFEST.json"]=manifest_raw
 need(len(current)==128 and {n:pin(b)for n,b in current.items()}==proof["new_files"],"whole current128 source controls")
 original=dict(current);changed=set()
 for row in reversed(proof["changes"]):
  n=row["path"];a=row["whole_after_utf8"].encode();b=row["whole_before_utf8"].encode()
  need(n not in changed and original[n]==a and pin(a)==row["after"]and pin(b)==row["before"],"whole corrected member inverse")
  original[n]=b;changed.add(n)
 need(changed=={"QUERY96_INTEGRATION.py","RUN_SOURCE_INPUTS.json","FIXED_INPUTS.json","CONTROL_MANIFEST.json"}and {n:pin(b)for n,b in original.items()}==proof["old_files"],"complete original128 controls restored")
 inv=proof["integration_control_inverse"];a=original["QUERY96_INTEGRATION.py"];b=current["QUERY96_INTEGRATION.py"]
 need(pin(a)==inv["before"]and pin(b)==inv["after"]and inv["whole_before_utf8"].encode()==a and inv["whole_after_utf8"].encode()==b,"complete integration endpoints")
 for row in inv["edits"]:
  x=row["before_utf8"].encode();y=row["after_utf8"].encode();need(a.count(x)==1,"unique integration forward");a=a.replace(x,y,1)
 need(a==b,"whole integration forward")
 for row in reversed(inv["edits"]):
  x=row["before_utf8"].encode();y=row["after_utf8"].encode();need(a.count(y)==1,"unique integration reverse");a=a.replace(y,x,1)
 need(a==original["QUERY96_INTEGRATION.py"]and len(inv["edits"])==2,"whole original integration restored")
 return dict(file=e,whole128_inverse=True,unchanged_controls=124,original_SOURCE_and_all_models_unchanged=True)
def source(read,q):
 need(q["schema"]=="r47.query96.unroll.complete-source-original65-binding.v1"and q.get("ready")is True,"explicit ready new32 endpoint")
 SC=parse(read(q["source_contract"]))
 need(SC["schema"]=="r47.query96.unroll.complete-source-original65-contract.v1"and SC["ready"]is True,"frozen new32 contract")
 for key in("source_index","static_handoff","source_counts","changed_source_owners","limits","static_authority"):
  need(q[key]==SC[key],"whole frozen source contract "+key)
 need(q["machine_measurement_only"]is True and SC["machine_measurement_only"]is True and SC["old_native_qualification_inherited"]is False,"fresh cold measurement, no old native qualification")
 need(ident(q["source_index"])==NEW_INDEX and ident(q["static_handoff"])==NEW_HANDOFF and ident(SC["source_report"])==NEW_REPORT,"exact completed32 identities")
 I=parse(read(q["source_index"]));H=parse(read(q["static_handoff"]));R=parse(read(SC["source_report"]))
 need(I["schema"]==q["source_schema"]=="r47.query96.unroll.complete-physical-semantic-source.static-source-index.v1","exact complete32 index schema")
 need(I["status"]==H["status"]==R["status"]==SOURCE_STATUS and I["actual_source"]is True,"completed source status")
 need(I["actual_cold"]is None and I["actual_native"]is None and H["actual_cold"]is None and H["actual_native"]is None,"no inherited cold/native")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==SC["source_report"]and H["assembly"]==R["assembly"]==SC["assembly"],"complete original handoff/report/index linkage")
 need({k:I[k]for k in COUNT_KEYS}==R["counts_after"]==q["source_counts"]==NEW_COUNTS,"exact physical32 aggregate and external counts")
 need(len(I["limits"])==14 and I["limits"]==R["limits"]==q["limits"],"all original fourteen limits")
 flags=("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","all4459_and4487_CFGs_reachable","complete82_forward_inverse","complete28_forward_inverse","all_original_owner_and_adjoint_models_replayed","owner_and_adjoint_results_identical_except_exact_source_identities","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","all_original_client_model_outputs_identical","graph40_comparisons_and_four_mutations_passed","all_complete_original_model_helpers_bound_to_explicit_ef9b_projection","all32_full_bodies_explicitly_projected","other4427_complete_bodies_unchanged","entire_ef9b_runtime_reconstructed","all_physical110_64_ABI_DAG_SSA_CFG_checked_without_projection","all1302_full_HIA_controls_and8_mutants_reexecuted","original_VM_and_original_complete_semantic_core_unchanged","all28_clients_unchanged_from_ef9b","all_inputs_unchanged")
 for key in flags:need(R[key]is True,"completed source predicate "+key)
 need(R["original_native_ssa_limit"]==2047 and R["unchanged_function_count"]==4458 and R["original32_unchanged_function_count"]==4427 and R["changed_client_files"]==[],"exact original and new source populations")
 need(all(R[k]is False for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred")),"SOURCE execution scope")
 OR=module(read,q["operator_records"],"_getw32_source_operator_records",OPERATOR)
 need(q["static_authority"]=={"source":SC["source_authority"]["receipt"]},"one actual new source receipt")
 actual=OR.verify(read,SC["source_authority"],SC["source_expected"])
 need(actual["task_kind"]=="source"and actual["original_task_passed"]is True,"actual original180s/2GiB completed stage")
 outer=parse(read(SC["actual_source_report"]));outer_h=parse(read(SC["actual_source_handoff"]));outer_index=parse(read(SC["actual_source_artifacts"]))
 need(outer["status"]=="PASS_ACTUAL_QUERY96_UNROLL_COMPLETE_SOURCE_ONLY"and outer["actual_receipt"]==SC["source_authority"]["receipt"],"original SOURCE supervisor report")
 for key in("source_index","report","candidate_handoff"):
  expected={"source_index":q["source_index"],"report":SC["source_report"],"candidate_handoff":q["static_handoff"]}[key]
  need(outer[key]==expected,"supervisor exact source output "+key)
 need(outer_h["report"]==SC["actual_source_report"]and outer_h["status"]==outer["status"],"complete outer handoff")
 need(outer["stage"]["command"]==SC["source_expected"]["command"]and outer["stage"]["timeout_seconds"]==180 and outer["stage"]["memory_max_bytes"]==2147483648,"actual whole stage command/resources")
 need(outer["compiler_executed"]is False and outer["native_executed"]is False and outer["Torch_executed"]is False and outer["historical_native_qualification_transferred"]is False,"actual outer scope")
 need(outer_index["count"]==len(outer_index["files"])==9,"complete original source artifact index")
 for e in outer_index["files"].values():read(e)
 need(ident(SC["source_controller"])==SOURCE and pin(read(SC["source_controller"]))==SOURCE,"complete actually executed SOURCE")
 here=Path(SC["source_controls"]);need(SC["source_controller"]["path"]==str(here/"SOURCE.py"),"exact source control directory")
 controls_manifest=parse(read(SC["source_control_manifest"]));config=parse(read(SC["source_fixed_inputs"]))
 need(len(controls_manifest["files"])==127 and len(config["files"])==123,"whole127 manifest and123 fixed control populations")
 fixed={}
 for name,e in controls_manifest["files"].items():
  rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"normalized fixed control member")
  fixed[name]=read(dict(path=str(here/rel),**ident(e)))
 for name,e in config["files"].items():need(name in fixed and pin(fixed[name])==ident(e),"all101 fixed source identities")
 need(fixed["SOURCE.py"]==read(SC["source_controller"])and fixed["FIXED_INPUTS.json"]==read(SC["source_fixed_inputs"]),"exact declared complete source and fixed inputs")
 need(SC["source_read_inputs"]==R["all_inputs"]and len(R["all_inputs"])==235,"complete original direct input closure")
 for path,e in R["all_inputs"].items():
  p=Path(path);graph_model=Path(H["assembly"]).parent/"graph-model/model-controls-v1/MODEL.py"
  need(p.is_absolute()and(p==here or here in p.parents or Path(SC["construction_assembly"])in p.parents or(p==graph_model and ident(e)==pin(fixed["GRAPH_MODEL.original.py"]))),"original source input belongs to frozen control/base or exact graph-model file")
  read(dict(path=path,**ident(e)))
 U=module(read,dict(path=str(here/"COMMON_SOURCE.original.py"),**ident(config["files"]["COMMON_SOURCE.original.py"])),"_getw32_binding_common")
 need(U.GROUPS==GROUPS,"original role mapping")
 G=module(read,dict(path=str(here/"GETW32_INTEGRATION.py"),**ident(config["files"]["GETW32_INTEGRATION.py"])),"_getw32_binding_integration",INTEGRATION)
 Q=module(read,dict(path=str(here/"QUERY96_INTEGRATION.py"),**ident(config["files"]["QUERY96_INTEGRATION.py"])),"_query96_binding_integration",QUERY_INTEGRATION)
 current_correction=control_correction(read,SC,fixed,read(SC["source_control_manifest"]))
 for key in("all110_parent_getw32_identities_reconstructed","one_unroll_whole_body_and_entire_runtime_inverse","other31_getter_bodies_unchanged","other4458_complete_bodies_unchanged","all202_full_HIA_controls_and5_mutants_reexecuted","original32_integration_and_model_predicates_unchanged"):need(R[key]is True,"complete unroll source predicate "+key)
 need(I["parent_index"]==SC["parent_index"]and I["semantic_donor_index"]==SC["semantic_donor_index"]and I["actual25_component_index"]==SC["actual25_index"]and I["construction_parent_index"]==SC["construction_parent_index"],"four explicit parent identities")
 parent=parse(read(SC["parent_index"]));donor_index=parse(read(SC["semantic_donor_index"]));prior25=parse(read(SC["actual25_index"]));construction=parse(read(SC["construction_parent_index"]))
 need(ident(SC["parent_index"])==Q.PARENT and ident(SC["semantic_donor_index"])==G.EF9B and ident(SC["actual25_index"])==G.I25 and ident(SC["construction_parent_index"])=={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"},"all four complete frozen parents")
 root=Path(H["assembly"]);need(root.is_absolute()and not any(p.is_symlink()for p in(root,*root.parents)),"ordinary complete candidate root")
 groups={}
 for group,folder,count in GROUPS:
  rows=I[group];need(len(rows)==count and set(rows)==set(parent[group])==set(donor_index[group])==set(prior25[group])==set(construction[group]),"complete exact110 memberships")
  need({p.relative_to(root/folder).as_posix()for p in(root/folder).rglob("*")if p.is_file()}==set(rows),"exact actual role membership")
  groups[group]={}
  for name,e in rows.items():
   relative=Path(name);need(not relative.is_absolute()and ".."not in relative.parts and str(relative)==name,"normalized role name")
   need(e["path"]==str(root/folder/name),"complete physical member locator");b=read(e)
   if group!="source82":ast.parse(b,filename=e["path"])
   groups[group][name]=b
 original32=restore(read,H["full_source_inverse"],groups,I,parent,"r47.query96.unroll.complete110-inverse.v1")
 donor=restore(read,H["original32_ancestor_inverse"],original32,parent,donor_index,"r47.getw32.complete110-inverse.v1")
 middle=restore(read,H["actual25_inverse"],original32,parent,prior25,"r47.getw32.complete110-inverse.v1")
 original=restore(read,H["donor_construction_inverse"],donor,donor_index,construction,"r47.getw32.complete-original-ef9b-construction-inverse.v1")
 need(all(I["limits"]==x["limits"]for x in(parent,donor_index,prior25,construction)),"original limits across all four complete source relations")
 M=module(read,I["source82"][BP],"_getw32_original_cold_builder",BUILDER)
 need(q["builder"]==BUILDER and M.LIMITS==q["limits"]and M.SUPPORT==G.SUPPORT,"unchanged original builder/supports/limits")
 restored,construction_fact=donor_rebuild(read,SC,fixed,config,original,construction,M,U,G)
 need(restored==donor and construction_fact["changed_source_members"]==sorted((RP,MP,OWNER)),"complete original ef9b source/client construction core replay")
 need({k:construction[k]for k in COUNT_KEYS}==dict(functions=4459,blocks=44324,instructions=211195,external_calls=25193,unit_count=64),"original construction counts")
 T25=module(read,dict(path=str(here/"GETW25_TRANSFORM.py"),**ident(config["files"]["GETW25_TRANSFORM.py"])),"_getw32_binding_transform25")
 T7=module(read,dict(path=str(here/"GETW7_TRANSFORM.py"),**ident(config["files"]["GETW7_TRANSFORM.py"])),"_getw32_binding_transform7")
 C=G.prepare(U,M,Path(SC["construction_assembly"]),donor,fixed,T25,T7)
 need(C["after"]==original32 and C["middle"]==middle and C["donor"]==donor,"all original three entire110 relations and two complete composition orders")
 TQ=module(read,dict(path=str(here/"unroll/TRANSFORM.py"),**ident(config["files"]["unroll/TRANSFORM.py"])),"_query96_complete_transform")
 CQ=Q.prepare(U,M,G,C,fixed,TQ)
 need(CQ["after"]==groups and CQ["before"]==original32 and CQ["parent_index"]==parent,"all current110 physical forward and inverse relations")
 relation=dict(source_relation=CQ["relation"],manifest_relation=CQ["manifest_relation"],whole_SOURCE_control_inverse=CQ["control_inverse"],parent_index=Q.PARENT,all110_original32_bytes_reconstructed=True,other107_files_and28_clients_unchanged=True)
 need(read(H["unroll_relation"])==U.enc(relation),"whole unroll relation and manifest/control inverses")
 need(read(H["composition"])==U.enc(C["composition"]),"entire original composition proof")
 runtime,units,summary=G.original_gate(M,groups,root)
 rows,external,abi=Q.physical_gate(CQ,G,C,M,runtime,units,summary)
 need(external==I["external_calls"]and runtime==groups["source82"][RP]and len(units)==64,"complete physical original64 gate")
 proof_raw,_=packed(read,H["unit_proof"]);need(proof_raw==U.enc(abi),"entire original64 ABI/DAG proof equality")
 need(R["changed_files"]==CQ["changed_files"]and R["changed_functions"]==[Q.NAME]and R["changed_owners"]==[Q.OWNER]and q["changed_source_owners"]==["scan3920v1_27"],"one complete new body and three source files")
 need(set(R["original32_changed_files"])==set(C["changed_files"])and R["original32_changed_functions"]==sorted(C["names"]),"exact original34 files and32 complete function declarations")
 need(len(C["changed_files"])==34 and len(C["changed_from25"])==9,"34 ef9b and9 actual25 changed source files")
 projected,parsed,projection=Q.project(CQ,G,C,M,runtime)
 need(projected==donor["source82"][RP]and read(H["model_inline_projection"])==U.enc(projection),"entire model donor restoration and complete32 explicit body projection")
 refinement=T25.structural_proof(C["S25"],middle["source82"][RP],donor["source82"][RP])
 need(read(H["direct25_refinement"])==U.enc(refinement),"complete25 typed canonical-call refinement")
 revision=parse(fixed["GETW32_SOURCE_CONTROL_INVERSE.json"])
 current=fixed["SOURCE.original.py"];need(pin(current)==revision["before"]and pin(fixed["SOURCE.getw32.original.py"])==revision["after"],"whole original32 SOURCE controller inverse endpoints")
 for e in revision["edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(a)==1,"unique SOURCE control forward");current=current.replace(a,b,1)
 need(current==fixed["SOURCE.getw32.original.py"],"whole original32 SOURCE forward")
 for e in reversed(revision["edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(b)==1,"unique SOURCE control reverse");current=current.replace(b,a,1)
 need(current==fixed["SOURCE.original.py"],"whole original SOURCE restored")
 core=revision["whole_original_semantic_core"].encode()
 need(pin(core)==revision["semantic_core"]and fixed["SOURCE.original.py"].count(core)==fixed["SOURCE.getw32.original.py"].count(core)==fixed["SOURCE.py"].count(core)==1,"whole original16238 semantic core unchanged")
 Q.verify_control(U,fixed)
 guard_modules={}
 for n in("NATIVE_SSA_CAPACITY_GUARD.py","SSA_DECLARATION_UNIQUENESS.py","CFG_EQUIVALENCE.py"):
  guard_modules[n]=module(read,dict(path=str(here/n),**ident(config["files"][n])),"_getw32_cold_"+n.replace(".","_"))
 ssa=guard_modules["NATIVE_SSA_CAPACITY_GUARD.py"].verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
 declarations=guard_modules["SSA_DECLARATION_UNIQUENESS.py"].scan(M,runtime,units)
 cfg=guard_modules["CFG_EQUIVALENCE.py"].all_cfg(M,runtime,units)
 proofs=(("native_ssa_proof",ssa,"PASS_ORIGINAL_NATIVE_SSA_CAPACITY"),("declaration_uniqueness_proof",declarations,"PASS_COMPLETE_DECLARATION_UNIQUENESS"),("cfg_proof",cfg,"PASS_ALL_NATIVE_CFG_REACHABILITY"))
 for key,value,status in proofs:
  need(value["status"]==status and not value["violations"]and value["aggregate_functions"]==4459 and value["unit_function_instances"]==4487,"all original physical native structure predicates")
  raw,_=packed(read,H[key]);need(raw==U.enc(value),"complete current physical guard proof equality "+key)
 need(ssa["maximum_highest_slot"]<=2047,"original native SSA2047 bound")
 for key in("preserved_models","getter_model","client_model"):
  need(H[key]==R[key],"whole semantic proof linkage "+key)
  packed(read,H[key])
 seven_binding=parse(read(H["seven_full_body_model"]));seven=seven_binding["original_complete_replay"]
 need(seven_binding==Q.bind_seven(CQ,C,G,seven)and seven_binding["physical_runtime"]==pin(runtime),"complete seven-body proof bound to current physical runtime")
 sr=parse(read(seven["report"]));controls=read(seven["controls"])
 need(pin(controls)==G.CONTROLS7 and seven["physical_runtime"]==G.FINAL_RUNTIME,"complete original1302/8 result and original32 body identities")
 need(sr["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and sr["functions"]==7 and sr["cases_per_function"]==186 and sr["total_controls"]==1302 and sr["mutation_controls"]==8,"complete actual seven replay population")
 need(seven["all1302_and8_executed"]is True and seven["complete_original_predicate_core_unchanged"]is True and seven["all_original_VM_methods_unchanged"]is True,"original seven complete semantic core")
 need(seven["original_VM"]==pin(fixed["SOURCE_MODEL.original.py"])and seven["original_controller"]==pin(fixed["GETW7_MODEL.original.py"])and seven["replay_controller"]==pin(fixed["GETW7_MODEL_REPLAY.py"]),"complete fixed original VM and replay controls")
 need(seven["outer_source_budget"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}and seven["native_resource_qualification"]is False,"seven replay belongs to original outer SOURCE, no standalone claim")
 need(seven["executed_physical_bodies"]=={n:pin(C["physical_parsed"]["definitions"][n])for n in C["S7"]["functions"]},"all7 complete actual physical model bodies")
 need(seven["executed_physical_dependencies"]=={n:pin(C["physical_parsed"]["definitions"][n])for n in list(C["S7"]["dependencies"])+["getw"]},"all physical model dependencies")
 transport=fixed["GETW7_COMPLETE_CONTROLS.original.json.zlib.b64"];need(transport.endswith(b"\n")and b"\n"not in transport[:-1],"original complete controls transport")
 blob=base64.b64decode(transport[:-1],validate=True);z=zlib.decompressobj();original_controls=z.decompress(blob,len(controls)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and original_controls+z.flush()==controls,"complete original1302/8 model values equal")
 unroll=parse(read(H["unroll_full_HIA_model"]));model_raw,model=packed(read,unroll["complete_model_file"])
 need(pin(model_raw)==Q.MODEL and model_raw==fixed["unroll/COMPLETE_MODEL.original.json"],"complete original202/5 model values equal")
 need(model["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(model["controls"])==202 and len(model["mutation_controls"])==5,"complete current202/5 population")
 for key in("all_whole_memory_returns_errors_and_ordered_byte_reads_equal","original_VM_methods_unchanged","primitive_whitelist_unchanged","exact_original_loop_block_delta_checked_per_case"):need(model[key]is True,"whole unroll HIA proof "+key)
 need(unroll["physical_runtime"]==pin(runtime)==Q.RUNTIME and unroll["physical_body"]==pin(CQ["parsed"]["definitions"][Q.NAME]),"whole actual unroll model body")
 need(unroll["physical_dependencies"]=={n:pin(CQ["parsed"]["definitions"][n])for n in ["getw",*CQ["spec"]["dependencies"]]},"all actual unroll physical dependencies")
 need(unroll["original_VM"]==pin(fixed["SOURCE_MODEL.original.py"])and fixed["SOURCE_MODEL.original.py"]==fixed["unroll/SOURCE_MODEL.original.py"]and unroll["model_controller"]==pin(fixed["unroll/MODEL.py"]),"whole unchanged VM and fixed model controller")
 need(unroll["original202_full_proof_reexecuted"]is True and unroll["controls"]==202 and unroll["mutation_controls"]==5 and unroll["whole_memory_returns_errors_and_ordered_byte_reads_equal"]is True,"actual complete unroll replay facts")
 need(unroll["complete_model"]==Q.MODEL and unroll["outer_SOURCE_budget"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}and unroll["original_model_resource_qualification_transferred"]is False and unroll["native_qualification"]is None,"exact original outer budget without native authority")
 gp=parse(read(H["graph_model_report"]));read(gp["proof"])
 need(gp["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and gp["comparison_count"]==40 and len(gp["negative_controls"])==4,"complete original graph40/four model")
 for key in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(gp[key]is True,"complete graph predicate "+key)
 for key in("client_composition","semantic_extraction"):read(H[key])
 for tool in NEW_TOOLS:
  need(ident(q[tool])==NEW_TOOLS[tool]and q[tool]==SC[tool],"original frozen native tool");read(q[tool])
 for path,e in R["all_inputs"].items():read(dict(path=path,**ident(e)))
 for group,folder,count in GROUPS:
  for name,e in I[group].items():need(read(e)==groups[group][name],"all110 actual source unchanged after binding")
 fact=dict(schema="r47.query96.unroll.complete-source-original65-readonly-binding-fact.v1",status="PASS_EXACT_COMPLETED_QUERY96_UNROLL_SOURCE_BINDING_ONLY",counts=NEW_COUNTS,source_index=q["source_index"],source_report=SC["source_report"],static_handoff=q["static_handoff"],changed_source_owners=q["changed_source_owners"],all110_complete=True,all_four110_relations_recomputed=True,all32_complete_functions_recomputed=True,all4427_other_bodies_unchanged=True,all28_clients_unchanged_from_ef9b=True,all_original64_14_ABI_DAG_recomputed=True,all_original8946_SSA_CFG_instances_recomputed=True,complete_semantic_proofs_fully_read=True,original_semantic_core_unchanged=True,semantic_execution_authority=actual,semantic_models_reexecuted_by_cold_binding=False,seven_original1302_8_proof_bound=True,original_VM_unchanged=True,complete_source_inverse=H["full_source_inverse"],original32_ancestor_inverse=H["original32_ancestor_inverse"],one_unroll_full_body_and_all4458_other_bodies_verified=True,all202_and5_full_HIA_proof_bound=True,source_control_correction=current_correction,unroll_relation=H["unroll_relation"],unroll_model=H["unroll_full_HIA_model"],actual25_inverse=H["actual25_inverse"],original_donor_construction_inverse=H["donor_construction_inverse"],physical_original64_abi_dag=H["unit_proof"],physical_native_structure_proofs={k:H[k]for k,_,_ in proofs},explicit_model_inline_projection=H["model_inline_projection"],source_before_summary=C["donor_summary"],source_after_summary=summary,original_tools={n:q[n]for n in NEW_TOOLS},new_machine_bytes=None,new_native_stack_measurement=None,compiler_executed_by_binding=False,native_executed_by_binding=False,old_native_qualification_transferred=False)
 return dict(index=I,groups=groups,builder=M,handoff=H,fact=fact)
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
