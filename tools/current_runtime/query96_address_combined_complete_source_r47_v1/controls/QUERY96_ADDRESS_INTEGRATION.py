"""One complete address-reader layer above the exact 8106 SOURCE.
Physical gates always inspect the new 8182 owner. Older semantic models execute
only explicitly restored complete parents; the current reader and directory
closure also execute their complete unchanged ordinary-HIA models.
"""
import base64,copy,hashlib,zlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
NAME="r43_local_getw_scan3920v1_27"
QUERY_NAME="native_f32_graph_external_owner_r46_v1"
PARENT={"bytes":39885,"sha256":"5ea518200d5907990bc5580be14949f3727198426d9d9baa5e7713a2c24929c7"}
PARENT_REPORT={"bytes":87006,"sha256":"182a58eeb97848d7f3ee399d51791d155d10d0db9106472793acd29f3e6ccb36"}
PARENT_HANDOFF={"bytes":10103,"sha256":"96bcdb48d514aea79b909dd376a9bed34cc59614fc1836cc1fc7225572c8fe79"}
PARENT_MANIFEST={"bytes":25477,"sha256":"4abecbd61a61a72bd0ac05ec2a3cbdc0a1df9fd2c49c9a0a4c6fa5145ea4b31b"}
RUNTIME={"bytes":15633215,"sha256":"730f70b85f4a3b9b33b75fdd3d57a7cbb73b69446fdc1c4bc3f0449976e25de9"}
UNIT={"bytes":700683,"sha256":"73393046bd2c9b259520570bf151133bfd8f105a9d2449a4f57d330c39bc5228"}
COUNTS=dict(functions=4459,blocks=44230,instructions=210949,external_calls=25195,unit_count=64)
OLD_NAMES={"SOURCE.py":"SOURCE.combined.original.py","RUN_SOURCE.py":"RUN_SOURCE.combined.original.py","FIXED_INPUTS.json":"FIXED_INPUTS.combined.original.json","CONTROL_MANIFEST.json":"CONTROL_MANIFEST.combined.original.json","RUN_SOURCE_INPUTS.json":"RUN_SOURCE_INPUTS.combined.original.json"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(raw,before,after):
 need(before!=after and raw.count(before)==1,"one whole exact changed span")
 out=raw.replace(before,after,1);need(out.count(after)==1 and out.replace(after,before,1)==raw,"whole unique inverse");return out
def inverse_control(U,raw,a,b):
 p=U.parse(raw)
 need(pin(a)==p["before"]and pin(b)==p["after"]and a==p["whole_before_utf8"].encode()and b==p["whole_after_utf8"].encode(),"whole original controller endpoints")
 x=a
 for e in p["edits"]:x=exact(x,e["before_utf8"].encode(),e["after_utf8"].encode())
 need(x==b,"entire controller forward")
 for e in reversed(p["edits"]):x=exact(x,e["after_utf8"].encode(),e["before_utf8"].encode())
 need(x==a,"entire original controller restored")
 return p
def restore_parent_controls(U,fixed):
 raw=fixed[OLD_NAMES["CONTROL_MANIFEST.json"]];need(pin(raw)==PARENT_MANIFEST,"exact full parent166 manifest")
 mf=U.parse(raw);need(len(mf["files"])==165,"all165 listed parent controls")
 restored={n:fixed[OLD_NAMES.get(n,n)]for n in mf["files"]};restored["CONTROL_MANIFEST.json"]=raw
 need(len(restored)==166,"all166 original controls reconstructed")
 for n,e in mf["files"].items():need(pin(restored[n])==ident(e),"whole parent control "+n)
 cfg=U.parse(restored["FIXED_INPUTS.json"]);need(cfg["schema"]=="r47.query96.unroll-loop-directory.complete-source-fixed-inputs.v1"and len(cfg["files"])==163,"exact original163 fixed inputs")
 for n,e in cfg["files"].items():need(pin(restored[n])==ident(e),"whole parent fixed input "+n)
 return {n:restored[n]for n in cfg["files"]},dict(whole_manifest=PARENT_MANIFEST,files={n:pin(b)for n,b in restored.items()},complete_controls=166,fixed_inputs=163,all_original_bytes_reconstructed=True,explicit_path_aliases=OLD_NAMES)
def prepare(U,M,G,C32,fixed,QT,Original,Loop,LT,DT,Physical,Parent,Rebase,Inline,AddressPhysical):
 oldfixed,control_restore=restore_parent_controls(U,fixed)
 old=Parent.prepare(U,M,G,C32,oldfixed,QT,Original,Loop,LT,DT,Physical)
 for name,e in(("COMBINED_ACTUAL_INDEX.original.json",PARENT),("COMBINED_ACTUAL_REPORT.original.json",PARENT_REPORT),("COMBINED_ACTUAL_HANDOFF.original.json",PARENT_HANDOFF)):need(pin(fixed[name])==e,"whole actual combined source record")
 I=U.parse(fixed["COMBINED_ACTUAL_INDEX.original.json"]);R=U.parse(fixed["COMBINED_ACTUAL_REPORT.original.json"]);H=U.parse(fixed["COMBINED_ACTUAL_HANDOFF.original.json"])
 need(I["schema"]=="r47.query96.unroll-loop-directory.complete-physical-semantic-source.static-source-index.v1"and I["status"]==R["status"]==H["status"]=="PASS_QUERY96_UNROLL_LOOP_DIRECTORY_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY","exact distinct parent SOURCE")
 need(I["actual_source"]is True and I["actual_cold"]is None and I["actual_native"]is None and I["unit_count"]==64 and I["limits"]==M.LIMITS,"parent SOURCE scope and original14 limits")
 need(ident(R["source_index"])==ident(H["source_index"])==PARENT and ident(H["report"])==PARENT_REPORT,"complete parent source chain")
 for k in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","all4459_and4487_CFGs_reachable","complete82_forward_inverse","complete28_forward_inverse","all_original_owner_and_adjoint_models_replayed","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","graph40_comparisons_and_four_mutations_passed","all1302_full_HIA_controls_and8_mutants_reexecuted","all202_full_HIA_controls_and5_mutants_reexecuted","all4_symbolic2304_concrete6_negative_loop_controls_reexecuted","all338_directory_full_HIA_controls_and6_mutants_reexecuted","all_physical110_64_ABI_DAG_SSA_CFG_checked_without_projection"):
  need(R[k]is True,"whole historical source predicate "+k)
 G.check_groups(U,old["after"],I)
 S=U.parse(fixed["address/SPEC.json"]);US=U.parse(fixed["address/UNROLL_SPEC.original.json"]);AS=U.parse(fixed["address/ADDRESS_SPEC.original.json"]);DS=U.parse(fixed["address/DIRECTORY_SPEC.original.json"])
 need(S["function"]==NAME and S["query_function"]==QUERY_NAME and S["expected_delta"]==dict(instructions=76,blocks=2,functions=0),"one exact complete reader increment")
 need(fixed["address/UNROLL_SPEC.original.json"]==oldfixed["unroll/SPEC.json"]and fixed["address/DIRECTORY_SPEC.original.json"]==oldfixed["directory/SPEC.json"]and fixed["address/DIRECT_LOOP_SPEC.original.json"]==oldfixed["loop/SPEC.json"],"whole original component specifications")
 need(fixed["address/SOURCE_MODEL.original.py"]==fixed["SOURCE_MODEL.original.py"]and fixed["address/UNROLL_MODEL.original.py"]==oldfixed["unroll/MODEL.py"]and fixed["address/DIRECTORY_MODEL.original.py"]==oldfixed["directory/MODEL.py"],"original VM and old202/338 model programs unchanged")
 for label,name in(("unroll","UNROLL_SPEC.original.json"),("address","ADDRESS_SPEC.original.json"),("directory","DIRECTORY_SPEC.original.json"),("loop","DIRECT_LOOP_SPEC.original.json")):need(pin(fixed["address/"+name])==S["original_components"][label],"whole original component identity "+label)
 before=old["after"];after=G.copied(before)
 nr,nu,relation=Rebase.apply(before["source82"][RP],before["source82"][OWNER],S,US,AS,DS,Inline)
 need(pin(nr)==RUNTIME and pin(nu)==UNIT,"whole final8182 runtime and owner")
 after["source82"][RP]=nr;after["source82"][OWNER]=nu
 manifest,mr=G.manifest_for(U,M,before,after);p=M.parse_source(nr);op=old["parsed"]
 need(p["signatures"]==op["signatures"]and set(p["definitions"])==set(op["definitions"]),"all4459 ABI and names")
 need({n for n in p["definitions"]if p["definitions"][n]!=op["definitions"][n]}=={NAME},"one existing whole reader changed")
 need(p["definitions"][NAME]==S["after"]["whole_utf8"].encode()and op["definitions"][NAME]==S["before"]["whole_utf8"].encode(),"exact old and new physical reader")
 need(p["definitions"][QUERY_NAME]==op["definitions"][QUERY_NAME]==S["unchanged_query"]["whole_utf8"].encode(),"complete combined query unchanged")
 need(not M.CALL.findall(p["definitions"][NAME])and M.CALL.findall(op["definitions"][NAME])==[b"object_address"],"exact one original external call inlined")
 for n in set(p["definitions"])-{NAME}:need(p["definitions"][n]==op["definitions"][n]and p["calls"][n]==op["calls"][n],"other4458 complete bodies and calls unchanged")
 need({k:p[k]-op[k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=2,instructions=76),"original parser exact physical delta")
 need({k:p[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"whole final aggregate counts")
 for n,e in {"getw":AS["canonical"],**AS["dependencies"]}.items():need(p["definitions"][n]==op["definitions"][n]==e["whole_utf8"].encode(),"unchanged complete canonical and address helper closure")
 for n in C32["names"]-{NAME}:need(p["definitions"][n]==op["definitions"][n],"all other31 getter bodies unchanged")
 alternate=G.copied(C32["after"])
 for path in(RP,OWNER):
  a=exact(alternate["source82"][path],S["common_original_reader"]["whole_utf8"].encode(),S["after"]["whole_utf8"].encode())
  alternate["source82"][path]=exact(a,S["common_original_query"]["whole_utf8"].encode(),S["unchanged_query"]["whole_utf8"].encode())
 G.manifest_for(U,M,C32["after"],alternate)
 need(alternate==after,"both complete110 reader/query composition orders identical")
 changes=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n])
 need(changes==sorted((RP,MP,OWNER))and mr["changed_unit_names"]==["scan3920v1_27"],"only runtime one owner and manifest changed")
 for group,_,count in U.GROUPS:
  need(len(after[group])==count and set(after[group])==set(before[group]),"complete110 membership")
  if group!="source82":need(after[group]==before[group],"all28 original client bytes unchanged")
 gate=inverse_control(U,fixed["GETW32_ADDRESS_PHYSICAL_GATE_INVERSE.json"],oldfixed["GETW32_DPTR_PHYSICAL_GATE.py"],fixed["GETW32_ADDRESS_PHYSICAL_GATE.py"])
 need(len(gate["edits"])==1 and gate["edits"][0]["before_utf8"]==' need(external==25196,"physical original external count plus exact four minus one directory call")'and gate["edits"][0]["after_utf8"]==' need(external==25195,"physical original external count plus exact four minus directory and address calls")',"one exact physical external count adjustment")
 need(AddressPhysical.SUPPORT==Physical.SUPPORT and AddressPhysical.FINAL_RUNTIME==Physical.FINAL_RUNTIME,"original physical helper constants unchanged")
 compression=U.parse(fixed["PROOF_COMPRESSION_CONTROL_INVERSE.json"])
 need(compression["whole_before_utf8"].encode()==oldfixed["SOURCE.py"]and pin(oldfixed["SOURCE.py"])==compression["before"],"exact proof-only compression donor")
 need(len(compression["edits"])==1,"one frozen compression control edit")
 compressed=compression["whole_after_utf8"].encode()
 inverse_control(U,fixed["PROOF_COMPRESSION_CONTROL_INVERSE.json"],oldfixed["SOURCE.py"],compressed)
 source_control=inverse_control(U,fixed["QUERY96_ADDRESS_SOURCE_CONTROL_INVERSE.json"],compressed,fixed["SOURCE.py"])
 core=U.parse(oldfixed["GETW32_SOURCE_CONTROL_INVERSE.json"])["whole_original_semantic_core"].encode()
 need(oldfixed["SOURCE.py"].count(core)==compressed.count(core)==fixed["SOURCE.py"].count(core)==1 and pin(core)==source_control["semantic_core"],"entire16238 original semantic core unchanged")
 ctx=dict(old["physical_context"]);ctx.update(after=after,manifest=manifest,physical_parsed=p)
 Q=dict(old)
 Q.update(parent_index=I,before=before,after=after,manifest=manifest,parsed=p,physical_context=ctx,changed_files=changes,parent_combined=old,parent_fixed=oldfixed,Parent=Parent,AddressPhysical=AddressPhysical,address_spec=S,address_original_spec=AS,address_unroll_spec=US,address_directory_spec=DS,address_relation=relation,address_structural=relation["structural"],relation=dict(parent_components=old["relation"],address=relation,both_full110_orders_equal=True),manifest_relation=mr,control_inverse=source_control,original_controls=dict(combined166=control_restore,unroll128=old["original_controls"]),address_physical_gate_control=gate,compression_control=compression)
 return Q
def physical_gate(Q,G,C32,M,raw,units,summary):
 need(raw==Q["after"]["source82"][RP]and pin(raw)==RUNTIME,"whole actual physical8182 source")
 rows,external,proof=Q["AddressPhysical"].physical_gate(Q["physical_context"],M,raw,units,summary)
 selected=[(e,b,p)for e,b,p in units if e["name"]=="scan3920v1_27"];need(len(selected)==1,"one physical scan27")
 _,b,p=selected[0];old=M.parse_source(Q["before"]["source82"][OWNER],unit=True)
 need(pin(b)==UNIT and b==Q["after"]["source82"][OWNER],"whole physical owner")
 need(old["instructions"]==8106 and p["instructions"]==8182<=M.LIMITS["instructions"]and old["blocks"]==1626 and p["blocks"]==1628,"exact original parser physical capacities")
 need(old["signatures"]==p["signatures"]and old["imports"]==p["imports"]and old["exports"]==p["exports"]and len(p["signatures"])==256 and len(p["definitions"])==116 and len(p["imports"])==140,"all original signatures imports exports")
 need(p["definitions"][NAME]==Q["address_spec"]["after"]["whole_utf8"].encode()and p["definitions"][QUERY_NAME]==Q["address_spec"]["unchanged_query"]["whole_utf8"].encode(),"whole current reader and unchanged query")
 before_calls=sum(t.decode()in old["imports"]for t in M.CALL.findall(Q["before"]["source82"][OWNER]));after_calls=sum(t.decode()in p["imports"]for t in M.CALL.findall(b))
 need(after_calls==before_calls-1 and external==Q["parent_index"]["external_calls"]-1==COUNTS["external_calls"],"exact original external call reduction in whole64")
 return rows,external,dict(schema="r47.query96.address-combined.complete64-ABI-DAG.v1",parent_index=PARENT,physical_runtime=RUNTIME,physical_owner=UNIT,complete_physical64_gate=proof,physical_gate_control_inverse=Q["address_physical_gate_control"],unit_signatures=256,unit_definitions=116,unit_imports=140,unit_blocks=1628,unit_instructions=8182,parent_unit_instructions=8106,remaining_instruction_slots=10,external_call_site_delta=-1,all_physical_checks_without_projection=True,limits=M.LIMITS)
def restore_reader(Q,physical):
 S=Q["address_spec"];need(physical==Q["after"]["source82"][RP]and pin(physical)==RUNTIME,"whole physical reader projection input")
 prior=exact(physical,S["after"]["whole_utf8"].encode(),S["before"]["whole_utf8"].encode())
 need(prior==Q["before"]["source82"][RP]and pin(prior)==Q["Parent"].RUNTIME,"entire parent combined runtime reconstructed")
 return prior
def project(Q,G,C32,M,physical):
 prior=restore_reader(Q,physical)
 donor,p,old=Q["Parent"].project(Q["parent_combined"],G,C32,M,prior)
 need(donor==C32["donor"]["source82"][RP],"whole ef9b reconstructed through every explicit layer")
 return donor,p,dict(schema="r47.query96.address-combined.complete-semantic-projection.v1",physical_runtime=RUNTIME,parent_combined_index=PARENT,parent_combined_runtime=pin(prior),semantic_donor_runtime=pin(donor),one_complete_reader_inverse=Q["address_spec"],address_whole_source_relation=Q["address_relation"],original_combined_projection=old,original_VM_methods_and_primitive_whitelist_unchanged=True,physical110_ABI_DAG_SSA_CFG_never_projected=True,all_original_and_new_complete_HIA_replays_required=True)
def replay_full_HIA(Q,U,M,Model,fixed):
 restore_reader(Q,Q["after"]["source82"][RP])
 raw,old=Q["Parent"].replay_full_HIA(Q["parent_combined"],U,M,Model,Q["parent_fixed"])
 b=copy.deepcopy(old);b["original_combined_binding"]=old
 b.update(schema="r47.query96.address-combined.projected-original202-binding.v1",physical_runtime=RUNTIME,projected_runtime=Q["Parent"].RUNTIME,modeled_reader_body=b.pop("physical_body"),modeled_dependencies=b.pop("physical_dependencies"),physical_reader_body=pin(Q["parsed"]["definitions"][NAME]),physical_dependencies={n:pin(Q["parsed"]["definitions"][n])for n in ["getw",*Q["address_original_spec"]["dependencies"]]},explicit_whole_reader_projection=True,all_current_executed_bodies_and_dependencies_identical=False,all_current_model_bodies_and_dependencies_identical_to_unroll=False,all_projected_model_bodies_and_dependencies_identical=True,current_address202_and10_required=True)
 return raw,b
def bind_seven(Q,C32,G,original):
 old=Q["Parent"].bind_seven(Q["parent_combined"],C32,G,original)
 names=list(C32["S7"]["functions"])+list(C32["S7"]["dependencies"])+["getw"]
 need(NAME not in names,"address target outside original1302 execution closure")
 for n in names:need(Q["parsed"]["definitions"][n]==Q["parent_combined"]["parsed"]["definitions"][n],"all current seven execution bodies unchanged")
 b=copy.deepcopy(old);b.update(schema="r47.query96.address-combined.seven-binding.v1",physical_runtime=RUNTIME,original_combined_binding=old,all_current_executed_bodies_and_dependencies_identical=True)
 return b
def replay_loop(Q,U,Verifier,fixed):
 restore_reader(Q,Q["after"]["source82"][RP])
 raw,old=Q["Parent"].replay_loop(Q["parent_combined"],U,Verifier,Q["parent_fixed"])
 b=copy.deepcopy(old);b["original_combined_binding"]=old
 b.update(schema="r47.query96.address-combined.projected-loop-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,projected_runtime=Q["Parent"].RUNTIME,modeled_callee_bodies=b.pop("actual_callee_bodies"),physical_callee_bodies={n:pin(Q["parsed"]["definitions"][n])for n in ("dptr",NAME)},explicit_whole_reader_projection=True,current_address202_and10_and_directory338_and6_required=True)
 return raw,b
def replay_directory(Q,U,Model,fixed,unroll_model_raw):
 restore_reader(Q,Q["after"]["source82"][RP])
 raw,old=Q["Parent"].replay_directory(Q["parent_combined"],U,Model,Q["parent_fixed"],unroll_model_raw)
 b=copy.deepcopy(old);b["original_combined_binding"]=old
 b.update(schema="r47.query96.address-combined.projected-original338-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,projected_runtime=Q["Parent"].RUNTIME,modeled_bodies=b.pop("executed_physical_bodies"),physical_bodies={n:pin(Q["parsed"]["definitions"][n])for n in ["dptr",NAME,"getw",*Q["address_original_spec"]["dependencies"]]},explicit_whole_reader_projection=True,current_address_directory338_and6_required=True,all_projected_model_bodies_and_dependencies_identical=True)
 return raw,b
def replay_address(Q,U,M,AddressModel,DirectoryModel,fixed,unroll_raw,directory_raw):
 S=Q["address_spec"];A=Q["address_original_spec"];DS=Q["address_directory_spec"]
 need(Q["parsed"]["definitions"][NAME]==A["functions"][NAME]["after"]["whole_utf8"].encode()==S["after"]["whole_utf8"].encode(),"complete current physical address reader")
 need(Q["parsed"]["definitions"][QUERY_NAME]==DS["direct_loop_after"]["whole_utf8"].encode(),"complete current directory-substituted query")
 for n,e in {"getw":A["canonical"],**A["dependencies"],"dptr":DS["directory_function"]}.items():need(Q["parsed"]["definitions"][n]==e["whole_utf8"].encode(),"complete current ordinary-HIA closure "+n)
 inv=inverse_control(U,fixed["address/DIRECTORY_MODEL_INVERSE.json"],fixed["address/DIRECTORY_MODEL.original.py"],fixed["address/DIRECTORY_INLINE_MODEL.py"])
 transport=fixed["address/COMPLETE_PROOF.original.json.zlib.b64"];report=U.parse(fixed["address/REPORT.original.json"])
 need(pin(transport)=={"bytes":84421,"sha256":"20640f9a5832957e392098b381976ffe139386ec70babb3866bdc63818ac848e"}and transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"whole canonical original address proof transport")
 packed=base64.b64decode(transport[:-1],validate=True);need(pin(packed)==ident(report["proof"]["file"]),"whole original address compressed proof")
 z=zlib.decompressobj();decoded=z.decompress(packed)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==report["proof"]["decoded"]=={"bytes":1616862,"sha256":"ede45e123a8fe9cdc03ecb20305671de101aad07e2a9bc1cc80144e91ff66029"},"single complete original proof decoded bytes")
 prior=U.parse(decoded);need(set(prior)=={"structural","directory_control_inverse","original_unroll","original_address","directory_unroll","directory_address","reader_transitive_relation","directory_transitive_relation","source_relation"},"entire original proof membership")
 vm=fixed["SOURCE_MODEL.original.py"]
 proof=dict(structural=Q["address_structural"],directory_control_inverse=inv,original_unroll=U.parse(unroll_raw),directory_unroll=U.parse(directory_raw),original_address=AddressModel.verify(A,vm),directory_address=DirectoryModel.verify(DS,A,vm))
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
def inverse(U,Q,index):
 inv=dict(schema="r47.query96.address-combined.complete110-inverse.v1",before_index=Q["parent_index"],after_index=index,groups={},whole_forward_inverse=True,changed_files=Q["changed_files"],all28_client_bytes_unchanged=True,complete_reader_inverse=Q["address_spec"],both_full110_composition_orders_equal=True)
 for group,_,count in U.GROUPS:
  inv["groups"][group]={}
  for name,before in Q["before"][group].items():
   after=Q["after"][group][name]
   if group=="source82"and name in(RP,OWNER):restored=exact(after,Q["address_spec"]["after"]["whole_utf8"].encode(),Q["address_spec"]["before"]["whole_utf8"].encode())
   elif group=="source82"and name==MP:
    need(after==Q["manifest_relation"]["whole_after_utf8"].encode(),"whole new manifest")
    restored=Q["manifest_relation"]["whole_before_utf8"].encode()
   else:restored=after
   need(restored==before and pin(before)==ident(Q["parent_index"][group][name])and pin(after)==ident(index[group][name]),"all110 exact original identities and whole inverses")
   inv["groups"][group][name]=dict(before=pin(before),after=pin(after),before_utf8=before.decode(),after_utf8=after.decode())
 return inv
