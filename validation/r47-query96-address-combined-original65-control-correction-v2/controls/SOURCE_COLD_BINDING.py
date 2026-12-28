"""Bind the exact completed address-combined SOURCE to a fresh original64+link build."""
import ast,base64,copy,hashlib,json,struct,sys,types,zlib
from pathlib import Path
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
OPERATOR={"bytes":17255,"sha256":"7ce7f187090ba95cdeceb5de3e874d03891742bc5ec6438b8631fe131adb5fb2"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
NEW_INDEX={"bytes":39307,"sha256":"e7ac01492ade4b6900737a20cea1ff7cbf6b0bcfc3f361f85d78bbc0c51d9498"}
NEW_REPORT={"bytes":188732,"sha256":"082ef0510b87b2ac2f60ed84b5d5dcb66566ef11bf53aee9f7a6b3a7435e0b89"}
NEW_HANDOFF={"bytes":10724,"sha256":"0663ad83e50c7c86e60ec7d395f1c11731bd843e5e4846bb48a5ee3efe0844ca"}
NEW_COUNTS={"blocks":44230,"external_calls":25195,"functions":4459,"instructions":210949,"unit_count":64}
SOURCE={"bytes":46099,"sha256":"6728abbb05f7f72c69ca0560526687672938e1b0de193197fcce48c59c3a18d5"}
INTEGRATION={"bytes":21841,"sha256":"c75a0c51611fee6beb9963c52cb78946bb1897419743f2a7b28255add954ce82"}
QUERY_INTEGRATION={"bytes":14584,"sha256":"1915f19cf987ed52e76b8c6a17817a676abe258a6401c4e4f2a2d26bc9f7673c"}
SOURCE_STATUS="PASS_QUERY96_ADDRESS_COMBINED_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY"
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
def combined_control_correction(read,SC,fixed,manifest_raw,U,Loop):
 current=dict(fixed);current["CONTROL_MANIFEST.json"]=manifest_raw
 need(len(current)==166,"all166 current SOURCE controls")
 correction=parse(read(SC["source_owner_correction"]))
 need(correction["schema"]=="r47.query96.unroll-loop-directory.complete166-control-correction.v2"and correction["original_count"]==correction["current_count"]==166 and correction["unchanged_count"]==162,"exact frozen166 owner mapping correction")
 need(correction["new_files"]=={n:pin(b)for n,b in current.items()},"whole corrected166 identities")
 original=dict(current);changed=set()
 for row in reversed(correction["changes"]):
  n=row["path"];a=row["whole_after_utf8"].encode();b=row["whole_before_utf8"].encode()
  need(n not in changed and original[n]==a and pin(a)==row["after"]and pin(b)==row["before"],"whole unique166 correction inverse")
  original[n]=b;changed.add(n)
 need(changed=={"QUERY96_COMBINED_INTEGRATION.py","FIXED_INPUTS.json","CONTROL_MANIFEST.json","RUN_SOURCE_INPUTS.json"}and correction["old_files"]=={n:pin(b)for n,b in original.items()},"all original166 bytes restored")
 inv=correction["integration_control_inverse"];a=original["QUERY96_COMBINED_INTEGRATION.py"];b=current["QUERY96_COMBINED_INTEGRATION.py"]
 need(pin(a)==inv["before"]and pin(b)==inv["after"]and a==inv["whole_before_utf8"].encode()and b==inv["whole_after_utf8"].encode()and len(inv["edits"])==1,"entire one-edit integration relation")
 edit=inv["edits"][0];x=edit["before_utf8"].encode();y=edit["after_utf8"].encode()
 need(a.count(x)==1 and b.count(y)==1 and a.replace(x,y,1)==b and b.replace(y,x,1)==a,"both whole integration directions")
 S=parse(current["directory/SPEC.json"])
 need(S["owner"]=="scan3920v1_27"and inv["exact_original_unit_name"]==S["owner"]and inv["exact_physical_owner"]=="tools/current_runtime/source/units/scan3920v1_27.hepta"and "tools/current_runtime/source/units/"+S["owner"]+".hepta"==inv["exact_physical_owner"],"one precise unit name to physical member mapping")
 need(pin(current["directory/SPEC.json"])==inv["frozen_specification"],"whole unchanged original component specification")
 request=parse(current["RUN_SOURCE_INPUTS.json"])
 for row in reversed(correction["request_changes"]):
  target=request
  for k in row["path"][:-1]:target=target[k]
  k=row["path"][-1];need(target[k]==row["after"],"exact fresh SOURCE request field");target[k]=row["before"]
 need(U.enc(request)==original["RUN_SOURCE_INPUTS.json"]and len(correction["request_changes"])==7,"whole request inverse and only seven execution metadata fields")
 need(all(current[n]==original[n]for n in set(current)-changed),"all other162 controls unchanged")
 for n,k in(("SOURCE.py","unchanged_SOURCE"),("RUN_SOURCE.py","unchanged_RUN_SOURCE")):need(pin(current[n])==correction[k],"whole unchanged SOURCE/runner")
 package=parse(read(SC["source_combined_package_inverse"]))
 need(package["schema"]=="r47.query96.unroll-loop-directory.complete-control-package-inverse.v1"and package["old_control_count"]==128 and package["new_control_count"]==166 and package["unchanged_original_count"]==123 and package["added_count"]==38,"complete original128 to166 relation")
 need(package["new_files"]=={n:pin(b)for n,b in original.items()},"whole166 package endpoint before owner correction")
 parent=dict(original);added=set();changed_package=set()
 for row in package["added"]:
  n=row["path"];need(n not in added and pin(parent[n])==row["after"],"whole added component input")
  del parent[n];added.add(n)
 for row in reversed(package["changes"]):
  n=row["path"];a=row["whole_after_utf8"].encode();b=row["whole_before_utf8"].encode()
  need(n not in changed_package and parent[n]==a and pin(a)==row["after"]and pin(b)==row["before"],"whole unique parent control inverse")
  parent[n]=b;changed_package.add(n)
 need(len(added)==38 and len(changed_package)==5 and len(parent)==128 and package["old_files"]=={n:pin(b)for n,b in parent.items()},"every original128 control restored")
 for n,b in parent.items():need(current[Loop.OLD_NAMES.get(n,n)]==b,"current aliases equal complete original128 controls")
 parent_manifest=parent.pop("CONTROL_MANIFEST.json")
 old_fact=control_correction(read,{"source_control_correction":SC["original_unroll_control_correction"]},parent,parent_manifest)
 need(pin(parent_manifest)==Loop.PARENT_MANIFEST,"exact original128 manifest")
 return dict(owner_correction=SC["source_owner_correction"],complete166_forward_inverse=True,unchanged_current_controls=162,one_exact_owner_locator_mapping=True,complete128_package_inverse=SC["source_combined_package_inverse"],all_original128_controls_reconstructed=True,original_parser_count_correction=old_fact,original_SOURCE_and_semantic_models_unchanged=True)
def combined_model_proofs(read,H,fixed,CQ,U,Q,Original,Loop,unroll,unroll_raw,projected_records=None):
 def frozen_proof(folder,expected):
  t=fixed[folder+"/COMPLETE_PROOF.original.json.zlib.b64"];report=parse(fixed[folder+"/REPORT.original.json"])
  need(pin(t)==expected and t.endswith(b"\n")and b"\n"not in t[:-1]and b"\r"not in t,"whole canonical "+folder+" proof transport")
  blob=base64.b64decode(t[:-1],validate=True);e=report["proof"]
  need(pin(blob)==ident(e["file"])and type(e["decoded"]["bytes"])is int and 0<e["decoded"]["bytes"]<10000000,"bounded whole original "+folder+" proof")
  z=zlib.decompressobj();raw=z.decompress(blob,e["decoded"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and len(raw)<=e["decoded"]["bytes"],"single complete original "+folder+" proof")
  raw+=z.flush();need(pin(raw)==ident(e["decoded"]),"whole original decoded "+folder+" proof")
  return raw,parse(raw)
 budget=dict(timeout_seconds=180,memory_max_bytes=2147483648)
 S=CQ["unroll"]["spec"];definitions=CQ["parsed"]["definitions"];parent_defs=CQ["unroll"]["parsed"]["definitions"]
 base=dict(schema="r47.query96.unroll.actual-full-HIA-replay-binding.v1",physical_runtime=Original.RUNTIME,physical_body=pin(definitions[Original.NAME]),physical_dependencies={n:pin(definitions[n])for n in ["getw",*S["dependencies"]]},complete_model=Original.MODEL,model_controller=pin(fixed["unroll/MODEL.py"]),original_VM=pin(fixed["SOURCE_MODEL.original.py"]),original202_full_proof_reexecuted=True,controls=202,mutation_controls=5,whole_memory_returns_errors_and_ordered_byte_reads_equal=True,original_model_resource_qualification_transferred=False,outer_SOURCE_budget=budget,native_qualification=None)
 intermediate=dict(base);intermediate.update(schema="r47.query96.unroll-loop.actual-full-HIA-replay-binding.v1",physical_runtime=Loop.RUNTIME,original_unroll_binding=copy.deepcopy(base),all_current_model_bodies_and_dependencies_identical_to_unroll=True)
 expected_unroll=dict(intermediate);expected_unroll.update(schema="r47.query96.unroll-loop-directory.full202-binding.v1",physical_runtime=Q.RUNTIME,original_loop_binding=copy.deepcopy(intermediate),all_current_executed_bodies_and_dependencies_identical=True,complete_model_file=unroll["complete_model_file"])
 need(unroll==expected_unroll,"entire nested original202 proof binding with exact current physical source")
 for n in [Original.NAME,"getw",*S["dependencies"]]:need(definitions[n]==parent_defs[n],"whole unchanged current202 execution dependencies")
 controller_inverse=parse(fixed["unroll/MODEL_INVERSE.json"]);current=fixed["unroll/ORIGINAL_BOUNDARY_MODEL.py"];target=fixed["unroll/MODEL.py"]
 need(current==controller_inverse["whole_before_utf8"].encode()and target==controller_inverse["whole_after_utf8"].encode()and pin(current)==controller_inverse["before"]and pin(target)==controller_inverse["after"],"whole original202 model controller relation")
 for e in controller_inverse["exact_edits"]:
  a=e["before"].encode();b=e["after"].encode();need(current.count(a)==1,"one model controller forward");current=current.replace(a,b,1)
 need(current==target,"entire model controller forward")
 for e in reversed(controller_inverse["exact_edits"]):
  a=e["before"].encode();b=e["after"].encode();need(current.count(b)==1,"one model controller inverse");current=current.replace(b,a,1)
 need(current==fixed["unroll/ORIGINAL_BOUNDARY_MODEL.py"]and controller_inverse["original_VM_executable_and_primitive_whitelist_unchanged"]is True,"entire original model and primitive boundary preserved")
 loop=parse(read(H["loop_cut_model"]))if projected_records is None else projected_records["loop"];loop_raw,loop_model=packed(read,loop["complete_model_file"])
 original_loop_raw,original_loop=frozen_proof("loop",{"bytes":62437,"sha256":"dacea685785808d85e92a93c0047d9797d1d3ee946e101512ea1d9bd32e1edc9"})
 need(loop_raw==U.enc(original_loop["cut"])and pin(loop_raw)==loop["complete_model"],"whole current symbolic2304/6 proof equals complete original proof")
 need(loop_model["status"]=="PASS_EXACT_QUERY96_NONLEASE_CUT_ONLY"and len(loop_model["symbolic"]["assignments"])==4 and len(loop_model["concrete_controls"])==2304 and len(loop_model["negative_controls"])==6,"complete4/2304/6 observed SOURCE model population")
 need(loop_model["symbolic"]["all_arbitrary_u64_results_and_mutbuf_aliases"]is True and loop_model["symbolic"]["all_call_arguments_order_and_trap_prefixes_equal"]is True and loop_model["whole_function_callee_sites_unchanged"]is True,"all opaque-call and trap-prefix obligations")
 need(loop_model["qualification"]==dict(SOURCE=None,cold=None,native=None,performance=None),"finite loop component scope")
 relation=original_loop["source_relation"]
 need(relation["both_runtime_and_unit_composition_orders_equal"]is True and relation["all_four_full_source_inverses"]is True,"whole original loop source relations")
 variant=relation["variants"]["getter32_unroll"]
 need(variant["runtime"]==CQ["loop"]["relation"]["runtime"]and variant["unit"]==CQ["loop"]["relation"]["owner"],"complete current loop source relation")
 loop_base=dict(schema="r47.query96.unroll-loop.actual-cut-replay-binding.v1",physical_runtime=Loop.RUNTIME,physical_owner=Loop.UNIT,physical_query_body=pin(CQ["loop"]["parsed"]["definitions"][Q.NAME]),parent_query_body=pin(parent_defs[Q.NAME]),actual_callee_bodies={n:pin(CQ["loop"]["parsed"]["definitions"][n])for n in ("dptr",Original.NAME)},complete_model=pin(loop_raw),original_whole_proof=pin(original_loop_raw),original_component_report=pin(fixed["loop/REPORT.original.json"]),verifier=pin(fixed["loop/VERIFY.py"]),symbolic_assignments=4,concrete_controls=2304,negative_controls=6,all_current_controls_reexecuted=True,all_call_arguments_order_and_trap_prefixes_equal=True,original_standalone_resource_qualification_transferred=False,outer_SOURCE_budget=budget,native_qualification=None,performance_qualification=None)
 expected_loop=dict(loop_base);expected_loop.update(schema="r47.query96.unroll-loop-directory.loop-cut-binding.v1",physical_runtime=Q.RUNTIME,physical_owner=Q.UNIT,physical_query_body=pin(definitions[Q.NAME]),modeled_query_body=loop_base["physical_query_body"],complete_loop_stage_binding=copy.deepcopy(loop_base),explicit_directory_whole_body_projection=True,current_directory_full_HIA_replay_required=True,complete_model_file=loop["complete_model_file"])
 need(loop==expected_loop,"entire loop proof binding including exact directory projection")
 directory=parse(read(H["directory_full_HIA_model"]))if projected_records is None else projected_records["directory"];directory_raw,directory_model=packed(read,directory["complete_model_file"])
 original_directory_raw,original_directory=frozen_proof("directory",{"bytes":31313,"sha256":"8d4c3309ff47e390b46fb1e0f604d33034159744bd1328ee90edb179b92b9922"})
 need(directory_raw==U.enc(original_directory["directory"])and U.enc(CQ["directory_structural"])==U.enc(original_directory["structural"])and unroll_raw==U.enc(original_directory["original202"]),"all directory338/6 structural and202 dependencies equal")
 need(directory_model["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY"and directory_model["cases"]==338 and directory_model["successful"]==192 and directory_model["trapping"]==146 and len(directory_model["negative_controls"])==6,"whole original338/6 population")
 for k in("actual_original_dptr_and_read_bodies_executed","all_full_memory_values_errors_and_byte_traces_equal","original_VM_methods_and_primitive_whitelist_unchanged","initial_layout_validation_precedes_explicit_directory_or_length_mutation"):need(directory_model[k]is True,"whole directory predicate "+k)
 need(directory_model["full_query_owner_lifecycle_executed"]is False and directory_model["full_SOURCE_qualification"]is None and directory_model["native_qualification"]is None,"finite directory model scope")
 relation=original_directory["source_relation"]
 need(relation["all_four_full_source_inverses"]is True and relation["both_component_orders_equal"]is True,"whole original directory source relations")
 variant=relation["variants"]["unroll_direct_loop"]
 need(variant["runtime"]==CQ["relation"]["directory"]["runtime"]and variant["unit"]==CQ["relation"]["directory"]["owner"],"whole final physical combined source matches original directory relation")
 names=["dptr",CQ["directory_spec"]["reader_name"],"getw",*S["dependencies"]]
 need(definitions["dptr"]==CQ["directory_spec"]["directory_function"]["whole_utf8"].encode()and definitions[Q.NAME]==CQ["directory_spec"]["direct_loop_after"]["whole_utf8"].encode(),"complete physical directory expression and query body")
 for n in names:need(definitions[n]==parent_defs[n],"all actual directory execution dependencies unchanged")
 expected_directory=dict(schema="r47.query96.unroll-loop-directory.directory-full-HIA-binding.v1",physical_runtime=Q.RUNTIME,physical_owner=Q.UNIT,physical_query_body=pin(definitions[Q.NAME]),whole_original_dptr=pin(definitions["dptr"]),executed_physical_bodies={n:pin(definitions[n])for n in names},model_controller=pin(fixed["directory/MODEL.py"]),original_VM=pin(fixed["SOURCE_MODEL.original.py"]),complete_model=pin(directory_raw),original_whole_proof=pin(original_directory_raw),complete_structural=CQ["directory_structural"],cases=338,successful=192,trapping=146,negative_controls=6,all_current_controls_reexecuted=True,all_full_memory_values_errors_and_byte_traces_equal=True,original_VM_and_primitive_whitelist_unchanged=True,complete_current202_and5_also_reexecuted=True,outer_SOURCE_budget=budget,original_standalone_resource_qualification_transferred=False,native_qualification=None,performance_qualification=None,complete_model_file=directory["complete_model_file"])
 need(directory==expected_directory,"entire current directory proof binding and all original obligations")
 return dict(unroll=H["unroll_full_HIA_model"],loop=H["loop_cut_model"],directory=H["directory_full_HIA_model"],whole_nested_bindings_reconstructed=True,all202_5_and4_2304_6_and338_6_complete_models_read=True,all_original_VM_and_primitive_boundaries_preserved=True,current_actual_SOURCE_authority_required=True,semantic_models_executed_by_cold_binding=False)
def address_control_correction(read,SC,fixed,manifest_raw,U,Loop,Q):
 current=dict(fixed);current["CONTROL_MANIFEST.json"]=manifest_raw
 need(len(current)==204,"all204 current address controls")
 package=parse(read(SC["source_address_package_inverse"]))
 need(package["schema"]=="r47.query96.address-combined.complete-control-package-inverse.v1"and package["old_control_count"]==166 and package["new_control_count"]==204 and package["added_count"]==38 and package["unchanged_original_count"]==161 and package["whole_forward_inverse"]is True,"complete166 to204 explicit control inverse")
 need(package["new_files"]=={n:pin(b)for n,b in current.items()},"all current204 complete identities")
 parent=dict(current);added=set();changed=set()
 for e in package["added"]:
  n=e["path"];need(n not in added and pin(parent[n])==e["after"],"exact added address control");del parent[n];added.add(n)
 for e in package["changes"]:
  n=e["path"];a=e["whole_before_utf8"].encode();b=e["whole_after_utf8"].encode()
  need(n not in changed and parent[n]==b and pin(a)==e["before"]and pin(b)==e["after"],"whole address control pair")
  parent[n]=a;changed.add(n)
 need(len(added)==38 and changed=={"SOURCE.py","RUN_SOURCE.py","RUN_SOURCE_INPUTS.json","FIXED_INPUTS.json","CONTROL_MANIFEST.json"}and len(parent)==166 and package["old_files"]=={n:pin(b)for n,b in parent.items()},"all166 exact original controls reconstructed")
 for n,b in parent.items():need(current[Q.OLD_NAMES.get(n,n)]==b,"complete current alias equals original166 control")
 Q.inverse_control(U,fixed["QUERY96_ADDRESS_RUNNER_CONTROL_INVERSE.json"],parent["RUN_SOURCE.py"],fixed["RUN_SOURCE.py"])
 req=parse(fixed["QUERY96_ADDRESS_SOURCE_REQUEST_INVERSE.json"]);r=parse(current["RUN_SOURCE_INPUTS.json"])
 need(req["whole_before_utf8"].encode()==parent["RUN_SOURCE_INPUTS.json"]and req["whole_after_utf8"].encode()==current["RUN_SOURCE_INPUTS.json"]and pin(parent["RUN_SOURCE_INPUTS.json"])==req["before"]and pin(current["RUN_SOURCE_INPUTS.json"])==req["after"],"whole current SOURCE request inverse")
 for e in reversed(req["changes"]):
  target=r
  for k in e["path"][:-1]:target=target[k]
  k=e["path"][-1];need(target[k]==e["after"],"exact current SOURCE request field");target[k]=e["before"]
 need(U.enc(r)==parent["RUN_SOURCE_INPUTS.json"]and len(req["changes"])==8,"only eight current SOURCE execution metadata fields")
 fx=parse(fixed["QUERY96_ADDRESS_FIXED_INPUTS_INVERSE.json"]);r=parse(current["FIXED_INPUTS.json"])
 need(fx["whole_before_utf8"].encode()==parent["FIXED_INPUTS.json"]and fx["whole_after_utf8"].encode()==current["FIXED_INPUTS.json"]and pin(parent["FIXED_INPUTS.json"])==fx["before"]and pin(current["FIXED_INPUTS.json"])==fx["after"],"whole201 fixed input inverse")
 for e in fx["added"]:need(r["files"].pop(e["path"])==e["after"],"exact added fixed input")
 for e in fx["replaced"]:need(r["files"][e["path"]]==e["after"],"exact fixed substitution");r["files"][e["path"]]=e["before"]
 r["schema"]=parse(parent["FIXED_INPUTS.json"])["schema"]
 need(U.enc(r)==parent["FIXED_INPUTS.json"]and len(fx["added"])==38 and len(fx["replaced"])==3,"all163 original fixed inputs restored")
 parent_manifest=parent.pop("CONTROL_MANIFEST.json")
 old=combined_control_correction(read,SC,parent,parent_manifest,U,Loop)
 return dict(complete204_package_inverse=SC["source_address_package_inverse"],all166_original_controls_reconstructed=True,all_current201_fixed_inputs_verified=True,original_combined_control_predicates=old,whole_SOURCE_and_RUN_control_inverses_verified=True,original_semantic_core_and_model_programs_unchanged=True)
def address_full_proof_readback(read,entry,Q,U,M,Query,fixed,unroll_raw,directory_raw):
 NAME=Query.NAME;QUERY_NAME=Query.QUERY_NAME;RUNTIME=Query.RUNTIME;UNIT=Query.UNIT;OWNER=Query.OWNER;inverse_control=Query.inverse_control
 S=Q["address_spec"];A=Q["address_original_spec"];DS=Q["address_directory_spec"]
 need(Q["parsed"]["definitions"][NAME]==A["functions"][NAME]["after"]["whole_utf8"].encode()==S["after"]["whole_utf8"].encode(),"complete current physical address reader")
 need(Q["parsed"]["definitions"][QUERY_NAME]==DS["direct_loop_after"]["whole_utf8"].encode(),"complete current directory-substituted query")
 for n,e in {"getw":A["canonical"],**A["dependencies"],"dptr":DS["directory_function"]}.items():need(Q["parsed"]["definitions"][n]==e["whole_utf8"].encode(),"complete current ordinary-HIA closure "+n)
 inv=inverse_control(U,fixed["address/DIRECTORY_MODEL_INVERSE.json"],fixed["address/DIRECTORY_MODEL.original.py"],fixed["address/DIRECTORY_INLINE_MODEL.py"])
 transport=fixed["address/COMPLETE_PROOF.original.json.zlib.b64"];report=U.parse(fixed["address/REPORT.original.json"])
 need(pin(transport)=={"bytes":84421,"sha256":"20640f9a5832957e392098b381976ffe139386ec70babb3866bdc63818ac848e"}and transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"whole canonical original address proof transport")
 original_packed_bytes=base64.b64decode(transport[:-1],validate=True);need(pin(original_packed_bytes)==ident(report["proof"]["file"]),"whole original address compressed proof")
 z=zlib.decompressobj();decoded=z.decompress(original_packed_bytes)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==report["proof"]["decoded"]=={"bytes":1616862,"sha256":"ede45e123a8fe9cdc03ecb20305671de101aad07e2a9bc1cc80144e91ff66029"},"single complete original proof decoded bytes")
 prior=U.parse(decoded);need(set(prior)=={"structural","directory_control_inverse","original_unroll","original_address","directory_unroll","directory_address","reader_transitive_relation","directory_transitive_relation","source_relation"},"entire original proof membership")
 vm=fixed["SOURCE_MODEL.original.py"]
 current_raw,current_proof=packed(read,entry["complete_model_file"])
 need(current_raw==decoded,"complete current SOURCE proof equals complete fixed original evidence")
 proof=dict(structural=Q["address_structural"],directory_control_inverse=inv,original_unroll=U.parse(unroll_raw),directory_unroll=U.parse(directory_raw),original_address=current_proof["original_address"],directory_address=current_proof["directory_address"])
 for key,mutants in(("original_unroll",5),("original_address",10)):
  v=proof[key];need(v["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(v["controls"])==202 and len(v["mutation_controls"])==mutants,"complete original/current reader population "+key)
  for k in("all_whole_memory_returns_errors_and_ordered_byte_reads_equal","original_VM_methods_unchanged","primitive_whitelist_unchanged","exact_original_loop_block_delta_checked_per_case"):need(v[k]is True,"complete full-reader predicate "+key+"/"+k)
 for key in("directory_unroll","directory_address"):
  v=proof[key];need(v["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY"and v["cases"]==338 and v["successful"]==192 and v["trapping"]==146 and len(v["negative_controls"])==6,"complete original/current directory population "+key)
  for k in("actual_original_dptr_and_read_bodies_executed","all_full_memory_values_errors_and_byte_traces_equal","original_VM_methods_and_primitive_whitelist_unchanged","initial_layout_validation_precedes_explicit_directory_or_length_mutation"):need(v[k]is True,"complete full-directory predicate "+key+"/"+k)
 joined=[]
 fields=("function","memory_limit","failure_phase","live_slots_decimal","pointer_decimal","outcome","whole_state","byte_read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["original_unroll"]["controls"],proof["original_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in fields),"all202 common original outcomes and complete ordered reads")
  need(b["after_calls"]=={NAME:1}and a["after_steps"]>=b["after_steps"],"exact current address closure removed")
  joined.append(dict(identity={k:a[k]for k in("live_slots_decimal","pointer_decimal","memory_limit")},whole_memory=a["whole_state"],outcome=a["outcome"],ordered_reads=a["byte_read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],unroll_calls=a["after_calls"],inline_calls=b["after_calls"],same_complete_original_endpoint=True))
 proof["reader_transitive_relation"]=dict(cases=joined,all202_exact=True,both_original_models_executed=True)
 joined=[]
 fields=("index_decimal","directory_word_decimal","memory_limit","directory_address_decimal","outcome","whole_state","read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["directory_unroll"]["controls"],proof["directory_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in fields),"all338 original directory outcomes and complete ordered reads")
  need(a["after_steps"]-b["after_steps"]==1 and b["removed_blocks"]==a["removed_blocks"]+1,"exact plain address block delta")
  ac=dict(a["after_calls"]);need(ac.pop("object_address")==1 and ac==b["after_calls"],"exact plain address call delta")
  joined.append(dict(identity={k:a[k]for k in("index_decimal","directory_word_decimal","memory_limit")},outcome=a["outcome"],whole_memory=a["whole_state"],ordered_reads=a["read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],one_address_call_and_block_removed=True))
 proof["directory_transitive_relation"]=dict(cases=joined,all338_exact=True,both_complete_models_executed=True)
 pr=prior["source_relation"];relation=copy.deepcopy(Q["address_relation"])
 need(ident(pr["original_builder"])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}and pr["all14_limits"]==M.LIMITS,"original component builder and limits")
 op=M.parse_source(Q["before"]["source82"][OWNER],unit=True);np=M.parse_source(Q["after"]["source82"][OWNER],unit=True);orp=Q["parent_combined"]["parsed"];nrp=Q["parsed"]
 relation.update(original_builder=pr["original_builder"],all14_limits=M.LIMITS,unit_before={k:op[k]for k in("instructions","blocks","functions")},unit_after={k:np[k]for k in("instructions","blocks","functions")},remaining_unit_instruction_slots=10,runtime_before={k:orp[k]for k in("instructions","blocks","functions")},runtime_after={k:nrp[k]for k in("instructions","blocks","functions")},actual_reader_and_query_bodies_equal=True,unchanged_runtime_bodies=4458)
 proof["source_relation"]=relation
 need(set(proof)==set(prior),"complete current proof membership")
 for key in prior:need(U.enc(proof[key])==U.enc(prior[key]),"entire current original proof value reexecuted "+key)
 raw=U.enc(proof);need(pin(raw)==pin(decoded)and raw==decoded,"complete1616862 original proof reproduced byte-for-byte")
 return raw,dict(schema="r47.query96.address-combined.current202-338-full-HIA-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,physical_reader_body=pin(Q["parsed"]["definitions"][NAME]),physical_query_body=pin(Q["parsed"]["definitions"][QUERY_NAME]),executed_physical_bodies={n:pin(Q["parsed"]["definitions"][n])for n in [NAME,"dptr","getw",*A["dependencies"]]},original_combined_projection_runtime=Q["Parent"].RUNTIME,original_unroll_complete_model=pin(unroll_raw),original_directory_complete_model=pin(directory_raw),current_address_complete_model=pin(U.enc(proof["original_address"])),current_directory_complete_model=pin(U.enc(proof["directory_address"])),complete_model=pin(raw),original_whole_proof=pin(decoded),model_controllers={n:pin(fixed["address/"+n])for n in ("ADDRESS_MODEL.original.py","DIRECTORY_INLINE_MODEL.py","DIRECTORY_MODEL_INVERSE.json")},original_VM=pin(vm),original_reader_controls=202,original_reader_mutants=5,current_reader_controls=202,current_reader_mutants=10,original_directory_controls=338,original_directory_mutants=6,current_directory_controls=338,current_directory_mutants=6,all_current_controls_reexecuted=True,complete_original_and_current_reader_directory_relations_equal=True,all_memory_values_errors_and_ordered_read_trap_prefixes_equal=True,original_VM_and_primitive_whitelist_unchanged=True,all_old_models_explicitly_bound_to_complete_parent_projection=True,all_new_reader_models_bound_to_current_physical_bodies=True,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),original_component_resource_qualification_transferred=False,native_qualification=None,performance_qualification=None)
def address_model_proofs(read,H,fixed,CQ,U,Q,ParentQuery,Original,Loop,unroll,unroll_raw,M):
 current_loop=parse(read(H["loop_cut_model"]));current_directory=parse(read(H["directory_full_HIA_model"]))
 old_unroll=copy.deepcopy(unroll["original_combined_binding"]);old_unroll["complete_model_file"]=unroll["complete_model_file"]
 old_loop=copy.deepcopy(current_loop["original_combined_binding"]);old_loop["complete_model_file"]=current_loop["complete_model_file"]
 old_directory=copy.deepcopy(current_directory["original_combined_binding"]);old_directory["complete_model_file"]=current_directory["complete_model_file"]
 original=combined_model_proofs(read,H,CQ["parent_fixed"],CQ["parent_combined"],U,ParentQuery,Original,Loop,old_unroll,unroll_raw,projected_records={"loop":old_loop,"directory":old_directory})
 definitions=CQ["parsed"]["definitions"];A=CQ["address_original_spec"]
 old=copy.deepcopy(old_unroll);del old["complete_model_file"]
 expected=copy.deepcopy(old);expected["original_combined_binding"]=old
 expected.update(schema="r47.query96.address-combined.projected-original202-binding.v1",physical_runtime=Q.RUNTIME,projected_runtime=ParentQuery.RUNTIME,modeled_reader_body=expected.pop("physical_body"),modeled_dependencies=expected.pop("physical_dependencies"),physical_reader_body=pin(definitions[Q.NAME]),physical_dependencies={n:pin(definitions[n])for n in ["getw",*A["dependencies"]]},explicit_whole_reader_projection=True,all_current_executed_bodies_and_dependencies_identical=False,all_current_model_bodies_and_dependencies_identical_to_unroll=False,all_projected_model_bodies_and_dependencies_identical=True,current_address202_and10_required=True,complete_model_file=unroll["complete_model_file"])
 need(expected==unroll,"entire original202 binding plus exact current physical reader projection")
 old=copy.deepcopy(old_loop);del old["complete_model_file"]
 expected=copy.deepcopy(old);expected["original_combined_binding"]=old
 expected.update(schema="r47.query96.address-combined.projected-loop-binding.v1",physical_runtime=Q.RUNTIME,physical_owner=Q.UNIT,projected_runtime=ParentQuery.RUNTIME,modeled_callee_bodies=expected.pop("actual_callee_bodies"),physical_callee_bodies={n:pin(definitions[n])for n in ("dptr",Q.NAME)},explicit_whole_reader_projection=True,current_address202_and10_and_directory338_and6_required=True,complete_model_file=current_loop["complete_model_file"])
 need(expected==current_loop,"entire original loop cut binding plus exact current callee projection")
 old=copy.deepcopy(old_directory);del old["complete_model_file"]
 expected=copy.deepcopy(old);expected["original_combined_binding"]=old
 expected.update(schema="r47.query96.address-combined.projected-original338-binding.v1",physical_runtime=Q.RUNTIME,physical_owner=Q.UNIT,projected_runtime=ParentQuery.RUNTIME,modeled_bodies=expected.pop("executed_physical_bodies"),physical_bodies={n:pin(definitions[n])for n in ["dptr",Q.NAME,"getw",*A["dependencies"]]},explicit_whole_reader_projection=True,current_address_directory338_and6_required=True,all_projected_model_bodies_and_dependencies_identical=True,complete_model_file=current_directory["complete_model_file"])
 need(expected==current_directory,"entire original338 binding plus exact current physical closure")
 directory_raw,_=packed(read,current_directory["complete_model_file"])
 address=parse(read(H["address_full_HIA_model"]));address_raw,expected=address_full_proof_readback(read,address,CQ,U,M,Q,fixed,unroll_raw,directory_raw)
 expected["complete_model_file"]=address["complete_model_file"]
 need(address==expected and pin(address_raw)==address["complete_model"]==address["original_whole_proof"],"entire current physical202/10 and338/6 binding and full proof reconstructed")
 return dict(original_projected_models=original,current_address_model=H["address_full_HIA_model"],all_current_model_bindings_reconstructed=True,all202_5_202_10_338_6_338_6_and4_2304_6_complete_models_read=True,all_exact_read_memory_error_and_trap_prefix_relations_checked=True,all_model_bodies_and_dependencies_bound_to_explicit_physical_or_parent_projection=True,current_actual_SOURCE_authority_required=True,semantic_models_executed_by_cold_binding=False)
def source(read,q):
 need(q["schema"]=="r47.query96.address-combined.complete-source-original65-binding.v1"and q.get("ready")is True,"explicit ready new address SOURCE endpoint")
 SC=parse(read(q["source_contract"]))
 need(SC["schema"]=="r47.query96.address-combined.complete-source-original65-contract.v1"and SC["ready"]is True,"frozen new address SOURCE contract")
 for key in("source_index","static_handoff","source_counts","changed_source_owners","limits","static_authority"):
  need(q[key]==SC[key],"whole frozen source contract "+key)
 need(q["machine_measurement_only"]is True and SC["machine_measurement_only"]is True and SC["old_native_qualification_inherited"]is False,"fresh cold measurement, no old native qualification")
 need(ident(q["source_index"])==NEW_INDEX and ident(q["static_handoff"])==NEW_HANDOFF and ident(SC["source_report"])==NEW_REPORT,"exact completed32 identities")
 I=parse(read(q["source_index"]));H=parse(read(q["static_handoff"]));R=parse(read(SC["source_report"]))
 need(I["schema"]==q["source_schema"]=="r47.query96.address-combined.complete-physical-semantic-source.static-source-index.v1","exact current physical8182 index schema")
 need(I["status"]==H["status"]==R["status"]==SOURCE_STATUS and I["actual_source"]is True,"completed source status")
 need(I["actual_cold"]is None and I["actual_native"]is None and H["actual_cold"]is None and H["actual_native"]is None,"no inherited cold/native")
 need(H["source_index"]==R["source_index"]==q["source_index"]and H["report"]==SC["source_report"]and H["assembly"]==R["assembly"]==SC["assembly"],"complete original handoff/report/index linkage")
 need({k:I[k]for k in COUNT_KEYS}==R["counts_after"]==q["source_counts"]==NEW_COUNTS,"exact physical32 aggregate and external counts")
 need(len(I["limits"])==14 and I["limits"]==R["limits"]==q["limits"],"all original fourteen limits")
 flags=("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","all4459_and4487_CFGs_reachable","complete82_forward_inverse","complete28_forward_inverse","all_original_owner_and_adjoint_models_replayed","owner_and_adjoint_results_identical_except_exact_source_identities","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","all_original_client_model_outputs_identical","graph40_comparisons_and_four_mutations_passed","all_complete_original_model_helpers_bound_to_explicit_ef9b_projection","all32_full_bodies_explicitly_projected","original32_other4427_complete_bodies_unchanged","other4426_complete_bodies_unchanged_from_ef9b","entire_ef9b_runtime_reconstructed","all_physical110_64_ABI_DAG_SSA_CFG_checked_without_projection","all1302_full_HIA_controls_and8_mutants_reexecuted","original_VM_and_original_complete_semantic_core_unchanged","all28_clients_unchanged_from_ef9b","all_inputs_unchanged")
 for key in flags:need(R[key]is True,"completed source predicate "+key)
 need(R["original_native_ssa_limit"]==2047 and R["unchanged_function_count"]==4458 and R["original32_unchanged_function_count"]==4427 and R["changed_client_files"]==[],"exact original and new source populations")
 need(all(R[k]is False for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred")),"SOURCE execution scope")
 OR=module(read,q["operator_records"],"_getw32_source_operator_records",OPERATOR)
 need(q["static_authority"]=={"source":SC["source_authority"]["receipt"]},"one actual new source receipt")
 actual=OR.verify(read,SC["source_authority"],SC["source_expected"])
 need(actual["task_kind"]=="source"and actual["original_task_passed"]is True,"actual original180s/2GiB completed stage")
 outer=parse(read(SC["actual_source_report"]));outer_h=parse(read(SC["actual_source_handoff"]));outer_index=parse(read(SC["actual_source_artifacts"]))
 need(outer["status"]=="PASS_ACTUAL_QUERY96_ADDRESS_COMBINED_COMPLETE_SOURCE_ONLY"and outer["actual_receipt"]==SC["source_authority"]["receipt"],"current SOURCE supervisor report")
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
 need(len(controls_manifest["files"])==203 and len(config["files"])==201,"whole203 manifest and201 fixed control populations")
 fixed={}
 for name,e in controls_manifest["files"].items():
  rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"normalized fixed control member")
  fixed[name]=read(dict(path=str(here/rel),**ident(e)))
 for name,e in config["files"].items():need(name in fixed and pin(fixed[name])==ident(e),"all101 fixed source identities")
 need(fixed["SOURCE.py"]==read(SC["source_controller"])and fixed["FIXED_INPUTS.json"]==read(SC["source_fixed_inputs"]),"exact declared complete source and fixed inputs")
 need(SC["source_read_inputs"]==R["all_inputs"]and len(R["all_inputs"])==313,"complete current direct input closure")
 for path,e in R["all_inputs"].items():
  p=Path(path);graph_model=Path(H["assembly"]).parent/"graph-model/model-controls-v1/MODEL.py"
  need(p.is_absolute()and(p==here or here in p.parents or Path(SC["construction_assembly"])in p.parents or(p==graph_model and ident(e)==pin(fixed["GRAPH_MODEL.original.py"]))),"original source input belongs to frozen control/base or exact graph-model file")
  read(dict(path=path,**ident(e)))
 U=module(read,dict(path=str(here/"COMMON_SOURCE.original.py"),**ident(config["files"]["COMMON_SOURCE.original.py"])),"_getw32_binding_common")
 need(U.GROUPS==GROUPS,"original role mapping")
 G=module(read,dict(path=str(here/"GETW32_INTEGRATION.py"),**ident(config["files"]["GETW32_INTEGRATION.py"])),"_getw32_binding_integration",INTEGRATION)
 OriginalQuery=module(read,dict(path=str(here/"QUERY96_INTEGRATION.py"),**ident(config["files"]["QUERY96_INTEGRATION.py"])),"_query96_binding_original_integration",QUERY_INTEGRATION)
 Loop=module(read,dict(path=str(here/"QUERY96_LOOP_INTEGRATION.py"),**ident(config["files"]["QUERY96_LOOP_INTEGRATION.py"])),"_query96_binding_loop_integration",{"bytes":17848,"sha256":"8ffe605c2912365ee7732de90b7c06aaf662ba8413e55fbb1cc6b6335ea9eb39"})
 ParentQuery=module(read,dict(path=str(here/"QUERY96_COMBINED_INTEGRATION.py"),**ident(config["files"]["QUERY96_COMBINED_INTEGRATION.py"])),"_query96_binding_combined_integration",{"bytes":19195,"sha256":"96bfa428b4183e7f721eb8115dfe1b3aafbf543c2a01ccd62c32ab2853d0ecad"})
 Q=module(read,dict(path=str(here/"QUERY96_ADDRESS_INTEGRATION.py"),**ident(config["files"]["QUERY96_ADDRESS_INTEGRATION.py"])),"_query96_address_integration",{"bytes":27325,"sha256":"87f88ead07c51517b9989d7a85e7bb40e542da69bc09f89694133905fe452005"})
 Rebase=module(read,dict(path=str(here/"address/REBASE.py"),**ident(config["files"]["address/REBASE.py"])),"_query96_address_exact_rebase",{"bytes":3160,"sha256":"16d0975b217bd4794d40be752d6eeb281979c30ed3c92d47643290e0d46b12a5"})
 Inline=module(read,dict(path=str(here/"address/ADDRESS_TRANSFORM.original.py"),**ident(config["files"]["address/ADDRESS_TRANSFORM.original.py"])),"_query96_address_whole_body_transform",{"bytes":5773,"sha256":"516a30258b29105b38d0ca01e48cde38a636c9c62d762beb425e5b942d931b70"})
 AddressPhysical=module(read,dict(path=str(here/"GETW32_ADDRESS_PHYSICAL_GATE.py"),**ident(config["files"]["GETW32_ADDRESS_PHYSICAL_GATE.py"])),"_query96_address_physical_gate",{"bytes":21875,"sha256":"24897ce33cca270e16030118c1eb5b1507f55ebdcf7a78caa52b4c62af2cb00e"})
 Physical=module(read,dict(path=str(here/"GETW32_DPTR_PHYSICAL_GATE.py"),**ident(config["files"]["GETW32_DPTR_PHYSICAL_GATE.py"])),"_query96_binding_physical_gate",{"bytes":21866,"sha256":"a69ab3d1b1c1d3237ea83576a1568739b064395bee70d09d19e2f9b90e5fbadb"})
 current_correction=address_control_correction(read,SC,fixed,read(SC["source_control_manifest"]),U,Loop,Q)
 for key in("all110_parent_getw32_identities_reconstructed","all110_parent_unroll_identities_reconstructed","all128_parent_controls_reconstructed","one_unroll_whole_body_and_entire_runtime_inverse","one_query_whole_body_and_entire_runtime_inverse","other31_getter_bodies_unchanged","other4458_complete_bodies_unchanged","all202_full_HIA_controls_and5_mutants_reexecuted","all4_symbolic2304_concrete6_negative_loop_controls_reexecuted","loop_cut_call_arguments_order_and_trap_prefixes_preserved","all338_directory_full_HIA_controls_and6_mutants_reexecuted","all_directory_byte_reads_and_trap_prefixes_preserved","both_full110_query_component_orders_equal","both_full110_query_component_inverses_verified","original32_integration_and_model_predicates_unchanged","original_unroll_integration_and_model_predicates_unchanged","parent_SOURCE_pass_preserved","parent_cold_and_native_records_unchanged","new_combination_requires_fresh_cold_and_native"):need(R[key]is True,"complete unroll source predicate "+key)
 for key in("all166_parent_combined_controls_reconstructed","all110_parent_combined_identities_reconstructed","one_address_reader_whole_body_and_entire_runtime_inverse","all202_current_address_HIA_controls_and10_mutants_reexecuted","all338_current_address_directory_HIA_controls_and6_mutants_reexecuted","all_original_models_bound_to_explicit_whole_parent_reader_projection","all_new_models_bound_to_current_physical_reader","all_six_complete110_inverse_relations_verified","complete_original_address_proof_reproduced"):need(R[key]is True,"current address SOURCE predicate "+key)
 need(I["parent_index"]==SC["combined_parent_index"]and I["semantic_donor_index"]==SC["semantic_donor_index"]and I["actual25_component_index"]==SC["actual25_index"]and I["construction_parent_index"]==SC["construction_parent_index"],"five explicit parent identities")
 combined_parent=parse(read(SC["combined_parent_index"]));need(ident(SC["combined_parent_index"])==Q.PARENT,"exact completed combined ancestor")
 parent=parse(read(SC["parent_index"]));original32_index=parse(read(SC["original32_index"]));need(ident(SC["original32_index"])==OriginalQuery.PARENT,"exact original32 ancestor index");donor_index=parse(read(SC["semantic_donor_index"]));prior25=parse(read(SC["actual25_index"]));construction=parse(read(SC["construction_parent_index"]))
 need(ident(SC["parent_index"])==ParentQuery.PARENT and ident(SC["semantic_donor_index"])==G.EF9B and ident(SC["actual25_index"])==G.I25 and ident(SC["construction_parent_index"])=={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"},"all five complete frozen parents")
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
 combined=restore(read,H["full_source_inverse"],groups,I,combined_parent,"r47.query96.address-combined.complete110-inverse.v1")
 unroll=restore(read,H["combined_ancestor_inverse"],combined,combined_parent,parent,"r47.query96.unroll-loop-directory.complete110-inverse.v1")
 original32=restore(read,H["unroll_ancestor_inverse"],unroll,parent,original32_index,"r47.query96.unroll.complete110-inverse.v1")
 donor=restore(read,H["original32_ancestor_inverse"],original32,original32_index,donor_index,"r47.getw32.complete110-inverse.v1")
 middle=restore(read,H["actual25_inverse"],original32,original32_index,prior25,"r47.getw32.complete110-inverse.v1")
 original=restore(read,H["donor_construction_inverse"],donor,donor_index,construction,"r47.getw32.complete-original-ef9b-construction-inverse.v1")
 need(all(I["limits"]==x["limits"]for x in(combined_parent,parent,original32_index,donor_index,prior25,construction)),"original limits across all six complete source relations")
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
 LT=module(read,dict(path=str(here/"loop/TRANSFORM.py"),**ident(config["files"]["loop/TRANSFORM.py"])),"_query96_complete_loop_transform")
 DT=module(read,dict(path=str(here/"directory/TRANSFORM.py"),**ident(config["files"]["directory/TRANSFORM.py"])),"_query96_complete_directory_transform")
 CQ=Q.prepare(U,M,G,C,fixed,TQ,OriginalQuery,Loop,LT,DT,Physical,ParentQuery,Rebase,Inline,AddressPhysical)
 need(CQ["after"]==groups and CQ["before"]==combined and CQ["parent_index"]==combined_parent and CQ["parent_combined"]["before"]==unroll and CQ["parent_combined"]["after"]==combined and CQ["unroll"]["before"]==original32 and CQ["unroll"]["after"]==unroll and CQ["unroll"]["parent_index"]==original32_index,"all six current110 physical forward and inverse relations")
 need(R["proof_compression_level"]==1 and R["proof_compression_whole_controller_inverse"]==CQ["compression_control"],"whole explicit proof-only compression controller inverse")
 relation=dict(source_relation=CQ["unroll"]["relation"],manifest_relation=CQ["unroll"]["manifest_relation"],whole_SOURCE_control_inverse=CQ["unroll"]["control_inverse"],parent_index=OriginalQuery.PARENT,all110_original32_bytes_reconstructed=True,other107_files_and28_clients_unchanged=True)
 need(read(H["unroll_relation"])==U.enc(relation),"whole unroll relation and manifest/control inverses")
 loop_relation=dict(source_relation=CQ["relation"],manifest_relation=CQ["manifest_relation"],whole_SOURCE_control_inverse=CQ["control_inverse"],parent_controls=CQ["original_controls"],parent_index=Q.PARENT,all110_original_unroll_bytes_reconstructed=True,other107_files_and28_clients_unchanged=True)
 need(read(H["loop_relation"])==U.enc(loop_relation),"both complete component orders and whole query relation")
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
 OriginalQuery.verify_control(U,CQ["original_fixed"])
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
 need(pin(model_raw)==OriginalQuery.MODEL and model_raw==fixed["unroll/COMPLETE_MODEL.original.json"],"complete original202/5 model values equal")
 need(model["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(model["controls"])==202 and len(model["mutation_controls"])==5,"complete current202/5 population")
 for key in("all_whole_memory_returns_errors_and_ordered_byte_reads_equal","original_VM_methods_unchanged","primitive_whitelist_unchanged","exact_original_loop_block_delta_checked_per_case"):need(model[key]is True,"whole unroll HIA proof "+key)
 need(unroll["physical_runtime"]==pin(runtime)==Q.RUNTIME and unroll["physical_reader_body"]==pin(CQ["parsed"]["definitions"][OriginalQuery.NAME])and unroll["modeled_reader_body"]==pin(CQ["parent_combined"]["parsed"]["definitions"][OriginalQuery.NAME])and unroll["projected_runtime"]==ParentQuery.RUNTIME,"whole current reader and exact original202 parent projection")
 need(unroll["physical_dependencies"]=={n:pin(CQ["parsed"]["definitions"][n])for n in ["getw",*CQ["unroll"]["spec"]["dependencies"]]}and unroll["modeled_dependencies"]=={n:pin(CQ["parent_combined"]["parsed"]["definitions"][n])for n in ["getw",*CQ["unroll"]["spec"]["dependencies"]]},"all current physical and explicitly restored model dependencies")
 need(unroll["original_VM"]==pin(fixed["SOURCE_MODEL.original.py"])and fixed["SOURCE_MODEL.original.py"]==fixed["unroll/SOURCE_MODEL.original.py"]and unroll["model_controller"]==pin(fixed["unroll/MODEL.py"]),"whole unchanged VM and fixed model controller")
 need(unroll["original202_full_proof_reexecuted"]is True and unroll["controls"]==202 and unroll["mutation_controls"]==5 and unroll["whole_memory_returns_errors_and_ordered_byte_reads_equal"]is True,"actual complete unroll replay facts")
 need(unroll["complete_model"]==OriginalQuery.MODEL and unroll["outer_SOURCE_budget"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}and unroll["original_model_resource_qualification_transferred"]is False and unroll["native_qualification"]is None,"exact original outer budget without native authority")
 component_models=address_model_proofs(read,H,fixed,CQ,U,Q,ParentQuery,OriginalQuery,Loop,unroll,model_raw,M)
 gp=parse(read(H["graph_model_report"]));read(gp["proof"])
 need(gp["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and gp["comparison_count"]==40 and len(gp["negative_controls"])==4,"complete original graph40/four model")
 for key in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(gp[key]is True,"complete graph predicate "+key)
 for key in("client_composition","semantic_extraction"):read(H[key])
 for tool in NEW_TOOLS:
  need(ident(q[tool])==NEW_TOOLS[tool]and q[tool]==SC[tool],"original frozen native tool");read(q[tool])
 for path,e in R["all_inputs"].items():read(dict(path=path,**ident(e)))
 for group,folder,count in GROUPS:
  for name,e in I[group].items():need(read(e)==groups[group][name],"all110 actual source unchanged after binding")
 fact=dict(schema="r47.query96.address-combined.complete-source-original65-readonly-binding-fact.v1",status="PASS_EXACT_COMPLETED_QUERY96_ADDRESS_COMBINED_SOURCE_BINDING_ONLY",counts=NEW_COUNTS,source_index=q["source_index"],source_report=SC["source_report"],static_handoff=q["static_handoff"],changed_source_owners=q["changed_source_owners"],all110_complete=True,all_five110_relations_recomputed=True,all_six110_relations_recomputed=True,all_current_address202_10_and338_6_complete_proofs_bound=True,one_exact_address_reader_inverse=H["full_source_inverse"],combined_ancestor_inverse=H["combined_ancestor_inverse"],all32_complete_functions_recomputed=True,all4427_original32_other_bodies_unchanged=True,all4426_final_other_bodies_unchanged=True,all28_clients_unchanged_from_ef9b=True,all_original64_14_ABI_DAG_recomputed=True,all_original8946_SSA_CFG_instances_recomputed=True,complete_semantic_proofs_fully_read=True,original_semantic_core_unchanged=True,semantic_execution_authority=actual,semantic_models_reexecuted_by_cold_binding=False,seven_original1302_8_proof_bound=True,original_VM_unchanged=True,complete_source_inverse=H["full_source_inverse"],original32_ancestor_inverse=H["original32_ancestor_inverse"],one_unroll_full_body_and_all4458_other_bodies_verified=True,all202_and5_full_HIA_proof_bound=True,source_control_correction=current_correction,unroll_relation=H["unroll_relation"],unroll_model=H["unroll_full_HIA_model"],unroll_ancestor_inverse=H["unroll_ancestor_inverse"],complete_query_component_models=component_models,complete_query_relation=H["loop_relation"],actual25_inverse=H["actual25_inverse"],original_donor_construction_inverse=H["donor_construction_inverse"],physical_original64_abi_dag=H["unit_proof"],physical_native_structure_proofs={k:H[k]for k,_,_ in proofs},explicit_model_inline_projection=H["model_inline_projection"],source_before_summary=C["donor_summary"],source_after_summary=summary,original_tools={n:q[n]for n in NEW_TOOLS},new_machine_bytes=None,new_native_stack_measurement=None,compiler_executed_by_binding=False,native_executed_by_binding=False,old_native_qualification_transferred=False)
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
