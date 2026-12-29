"""One exact nonlease-loop layer above the frozen complete unroll SOURCE.
Physical110/64/ABI/DAG/SSA/CFG inspect current bytes. Original semantic replay
first restores the complete unroll and original32 sources by explicit full bodies.
"""
import base64,copy,hashlib,zlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
NAME="native_f32_graph_external_owner_r46_v1"
PARENT={"bytes":38145,"sha256":"7ce1dd7140cc4969613f1d9352b1d09b7146aeaef5beafffdb6c6f29847c2973"}
PARENT_REPORT={"bytes":73077,"sha256":"794ebb78d81cbd7f480fa44c1353f62800566545d7d3c12f4e74205479ecef29"}
PARENT_HANDOFF={"bytes":8388,"sha256":"2cdbd0cc0a4cab1485b294af34c5e193262996e5ca6ed582a755bc3fee932daa"}
PARENT_MANIFEST={"bytes":19728,"sha256":"10c0d97a9ad428f17a5d2f811aea5b8f833f687ee1b09e1514be24f06868c21f"}
RUNTIME={"bytes":15629705,"sha256":"011e378b43b36e08a425ce6d315d7d09bab5bede37a64e9cd9d17967567e7c44"}
UNIT={"bytes":697173,"sha256":"6f359e4820ef168f49d03f1d5f43a6662c933b0f46a622dff85a5ed2614438ec"}
COUNTS=dict(functions=4459,blocks=44228,instructions=210863,external_calls=25197,unit_count=64)
OLD_NAMES={"SOURCE.py":"SOURCE.unroll.original.py","RUN_SOURCE.py":"RUN_SOURCE.unroll.original.py","FIXED_INPUTS.json":"FIXED_INPUTS.unroll.original.json","CONTROL_MANIFEST.json":"CONTROL_MANIFEST.unroll.original.json","RUN_SOURCE_INPUTS.json":"RUN_SOURCE_INPUTS.unroll.original.json"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(raw,before,after):
 need(raw.count(before)==1,"one complete explicit span")
 value=raw.replace(before,after,1)
 need(value.count(after)==1 and value.replace(after,before,1)==raw,"whole unique inverse")
 return value
def restore_parent_controls(U,fixed):
 raw=fixed[OLD_NAMES["CONTROL_MANIFEST.json"]]
 need(pin(raw)==PARENT_MANIFEST,"whole original128 control manifest")
 mf=U.parse(raw);need(len(mf["files"])==127,"original127 listed controls")
 restored={n:fixed[OLD_NAMES.get(n,n)]for n in mf["files"]}
 restored["CONTROL_MANIFEST.json"]=raw
 need(len(restored)==128,"exact original128 complete controls")
 for n,e in mf["files"].items():need(pin(restored[n])==ident(e),"each original complete control "+n)
 config=U.parse(restored["FIXED_INPUTS.json"])
 need(len(config["files"])==123 and config["schema"]=="r47.query96.unroll.complete-source-fixed-inputs.v1","original123 fixed-input contract")
 for n,e in config["files"].items():need(pin(restored[n])==ident(e),"original fixed identity "+n)
 return {n:restored[n]for n in config["files"]},dict(whole_manifest=PARENT_MANIFEST,files={n:pin(b)for n,b in restored.items()},complete_controls=128,fixed_inputs=123,all_original_bytes_reconstructed=True,explicit_path_aliases=OLD_NAMES)
def verify_control(U,fixed):
 proof=U.parse(fixed["QUERY96_LOOP_SOURCE_CONTROL_INVERSE.json"])
 a=fixed["SOURCE.unroll.original.py"];b=fixed["SOURCE.py"]
 need(pin(a)==proof["before"]and pin(b)==proof["after"],"whole SOURCE endpoints")
 need(a==proof["whole_before_utf8"].encode()and b==proof["whole_after_utf8"].encode(),"whole stored SOURCE bodies")
 x=a
 for e in proof["edits"]:x=exact(x,e["before_utf8"].encode(),e["after_utf8"].encode())
 need(x==b,"complete SOURCE forward")
 for e in reversed(proof["edits"]):x=exact(x,e["after_utf8"].encode(),e["before_utf8"].encode())
 need(x==a,"complete original SOURCE restored")
 core=proof["whole_original_semantic_core"].encode()
 need(pin(core)==proof["semantic_core"]and a.count(core)==b.count(core)==1,"entire original16238 semantic core unchanged")
 return dict(before=pin(a),after=pin(b),edits=len(proof["edits"]),semantic_core=pin(core),whole_forward_inverse=True)
def prepare(U,M,G,C32,fixed,QT,Original,Transform):
 original_fixed,controls=restore_parent_controls(U,fixed)
 old=Original.prepare(U,M,G,C32,original_fixed,QT)
 need(pin(fixed["UNROLL_ACTUAL_INDEX.original.json"])==PARENT and pin(fixed["UNROLL_ACTUAL_REPORT.original.json"])==PARENT_REPORT and pin(fixed["UNROLL_ACTUAL_HANDOFF.original.json"])==PARENT_HANDOFF,"whole actual unroll source records")
 prior=U.parse(fixed["UNROLL_ACTUAL_INDEX.original.json"]);report=U.parse(fixed["UNROLL_ACTUAL_REPORT.original.json"]);handoff=U.parse(fixed["UNROLL_ACTUAL_HANDOFF.original.json"])
 need(prior["schema"]=="r47.query96.unroll.complete-physical-semantic-source.static-source-index.v1"and prior["status"]==report["status"]==handoff["status"]=="PASS_QUERY96_UNROLL_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY","exact source-only parent")
 need(prior["actual_source"]is True and prior["actual_cold"]is None and prior["actual_native"]is None and prior["unit_count"]==64 and prior["limits"]==M.LIMITS,"parent source budget and scope")
 need(ident(report["source_index"])==ident(handoff["source_index"])==PARENT and ident(handoff["report"])==PARENT_REPORT,"complete original source record chain")
 for k in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","all4459_and4487_CFGs_reachable","complete82_forward_inverse","complete28_forward_inverse","all_original_owner_and_adjoint_models_replayed","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","graph40_comparisons_and_four_mutations_passed","all1302_full_HIA_controls_and8_mutants_reexecuted","all202_full_HIA_controls_and5_mutants_reexecuted","one_unroll_whole_body_and_entire_runtime_inverse","original32_integration_and_model_predicates_unchanged"):
  need(report[k]is True,"exact historical source predicate "+k)
 G.check_groups(U,old["after"],prior)
 S=U.parse(fixed["loop/SPEC.json"])
 need(S["schema"]=="r47.query96-nonlease-direct-loop-component.v1"and S["function"]==NAME and S["owner"]==OWNER and S["static_delta"]==dict(functions=0,imports=0,blocks=0,instructions=1),"one exact published loop component")
 b=S["before"]["whole_utf8"].encode();a=S["after"]["whole_utf8"].encode()
 need(pin(b)==ident(S["before"])and pin(a)==ident(S["after"])and b==fixed["loop/before.hepta"]and a==fixed["loop/after.hepta"],"whole component bodies")
 before=old["after"];after=G.copied(before)
 after["source82"][RP],rr=Transform.apply(before["source82"][RP],S)
 after["source82"][OWNER],ur=Transform.apply(before["source82"][OWNER],S)
 need(Transform.apply(after["source82"][RP],S,True)[0]==before["source82"][RP]and Transform.apply(after["source82"][OWNER],S,True)[0]==before["source82"][OWNER],"both complete runtime and owner inverses")
 published=U.parse(fixed["loop/REPORT.original.json"]);v=published["variants"]["getter32_unroll"]
 need(published["status"]=="PASS_QUERY96_CUT_AND_TWO_ORIGINAL_SOURCE_RELATIONS"and rr==v["runtime"]and ur==v["unit"],"exact published complete source relations")
 need(pin(after["source82"][RP])==RUNTIME and pin(after["source82"][OWNER])==UNIT,"complete current physical target pins")
 manifest,mr=G.manifest_for(U,M,before,after);parsed=M.parse_source(after["source82"][RP]);op=old["parsed"]
 need(parsed["signatures"]==op["signatures"]and set(parsed["definitions"])==set(op["definitions"]),"all4459 complete function ABI and membership")
 need({n for n in op["definitions"]if op["definitions"][n]!=parsed["definitions"][n]}=={NAME},"exact sole incremental query body")
 need(op["definitions"][NAME]==b and parsed["definitions"][NAME]==a and parsed["calls"]==op["calls"]and M.CALL.findall(a)==M.CALL.findall(b),"whole query endpoints and all ordered calls unchanged")
 for n in set(op["definitions"])-{NAME}:need(parsed["definitions"][n]==op["definitions"][n],"other4458 whole bodies unchanged")
 need({k:parsed[k]-op[k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=0,instructions=1),"one aggregate instruction")
 need({k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"exact physical aggregate counts")
 need(NAME not in C32["names"]and len(C32["names"])==32,"separate query body and32 getters")
 names=set(C32["names"])|{NAME}
 need(len(names)==33 and len(set(parsed["definitions"])-names)==4426,"explicit total changed-function domain")
 for n in set(parsed["definitions"])-names:need(parsed["definitions"][n]==C32["donor_parsed"]["definitions"][n],"other4426 entire ef9b bodies unchanged")
 need(mr["changed_unit_names"]==["scan3920v1_27"],"one unchanged-import physical owner")
 changes=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n])
 need(changes==sorted((RP,MP,OWNER)),"exact three physical source members")
 for group,_,count in U.GROUPS:
  need(set(before[group])==set(after[group])and len(after[group])==count,"complete110 membership")
  if group!="source82":need(before[group]==after[group],"whole28 current clients unchanged")
 ctx=dict(old["physical_context"]);ctx.update(after=after,manifest=manifest,physical_parsed=parsed)
 return dict(parent_index=prior,before=before,after=after,manifest=manifest,parsed=parsed,physical_context=ctx,spec=S,relation=dict(runtime=rr,owner=ur),manifest_relation=mr,changed_files=changes,control_inverse=verify_control(U,fixed),original_controls=controls,original_fixed=original_fixed,unroll=old,Original=Original,Transform=Transform)
def physical_gate(Q,G,C32,M,raw,units,summary):
 need(raw==Q["after"]["source82"][RP]and pin(raw)==RUNTIME,"whole actual physical candidate")
 rows,external,original=G.physical_gate(Q["physical_context"],M,raw,units,summary)
 found=[(e,b,p)for e,b,p in units if e["name"]=="scan3920v1_27"];need(len(found)==1,"one physical scan27")
 e,b,p=found[0];parent=M.parse_source(Q["before"]["source82"][OWNER],unit=True)
 need(pin(b)==UNIT and b==Q["after"]["source82"][OWNER],"whole physical owner")
 need(len(parent["signatures"])==256 and parent["blocks"]==1626 and parent["instructions"]==8095,"exact original parser parent statistics")
 need(len(p["signatures"])==256 and len(p["definitions"])==116 and len(p["imports"])==140 and p["blocks"]==1626 and p["instructions"]==8096 and p["instructions"]-parent["instructions"]==1,"all original physical unit bounds")
 need(p["definitions"][NAME]==Q["spec"]["after"]["whole_utf8"].encode()and p["calls"]==parent["calls"],"complete changed body and unchanged physical ordered call sites")
 need(external==COUNTS["external_calls"],"original external call total")
 return rows,external,dict(schema="r47.query96.unroll-loop.complete64-ABI-DAG.v1",parent_index=PARENT,physical_runtime=RUNTIME,physical_owner=UNIT,original_complete64_gate=original,exact_loop_relation=Q["relation"],all_physical_checks_without_projection=True,no_ABI_or_import_changes_from_unroll=True,unit_signatures=256,unit_blocks=1626,unit_instructions=8096,parent_unit_instructions=8095,remaining_instruction_slots=96,limits=M.LIMITS)
def project(Q,G,C32,M,physical):
 need(physical==Q["after"]["source82"][RP]and pin(physical)==RUNTIME,"complete physical source before projection")
 b=Q["spec"]["before"]["whole_utf8"].encode();a=Q["spec"]["after"]["whole_utf8"].encode()
 unroll=exact(physical,a,b);need(unroll==Q["before"]["source82"][RP],"entire prior unroll reconstructed")
 result,parsed,original=Q["Original"].project(Q["unroll"],G,C32,M,unroll)
 need(result==C32["donor"]["source82"][RP],"entire ef9b donor through all explicit layers")
 return result,parsed,dict(schema="r47.query96.unroll-loop.complete-explicit-semantic-projection.v1",physical_runtime=RUNTIME,parent_unroll_runtime=pin(unroll),parent_unroll_index=PARENT,semantic_donor_runtime=pin(result),one_query_function=dict(name=NAME,before=pin(b),after=pin(a),whole_before_utf8=b.decode(),whole_after_utf8=a.decode()),original_unroll_and32_projection=original,other4458_complete_bodies_unchanged_from_unroll=True,other4426_complete_bodies_unchanged_from_ef9b=True,all_other_runtime_bytes_identical_from_unroll=True,original_VM_and_primitive_whitelist_unchanged=True,physical110_ABI_DAG_SSA_CFG_never_projected=True,full202_and4symbolic2304concrete6negative_replay_required=True)
def replay_full_HIA(Q,U,M,Model,fixed):
 old=Q["unroll"];S=old["spec"];names=[Q["Original"].NAME,"getw",*S["dependencies"]]
 need(NAME not in names,"loop target outside whole202 execution closure")
 for n in names:need(Q["parsed"]["definitions"][n]==old["parsed"]["definitions"][n],"whole current unroll model body and dependencies")
 raw,binding=Q["Original"].replay_full_HIA(old,U,M,Model,Q["original_fixed"])
 original=copy.deepcopy(binding);binding["original_unroll_binding"]=original;binding["physical_runtime"]=RUNTIME
 binding["schema"]="r47.query96.unroll-loop.actual-full-HIA-replay-binding.v1"
 binding["all_current_model_bodies_and_dependencies_identical_to_unroll"]=True
 need(binding["physical_body"]==pin(Q["parsed"]["definitions"][Q["Original"].NAME]),"current complete executed reader body")
 return raw,binding
def bind_seven(Q,C32,G,original):
 binding=Q["Original"].bind_seven(Q["unroll"],C32,G,original)
 names=list(C32["S7"]["functions"]);deps=list(C32["S7"]["dependencies"])+["getw"]
 need(NAME not in names+deps,"loop target outside whole1302 execution closure")
 for n in names+deps:need(Q["parsed"]["definitions"][n]==Q["unroll"]["parsed"]["definitions"][n],"every actual seven model body and dependency")
 old=copy.deepcopy(binding);binding["original_unroll_binding"]=old;binding["physical_runtime"]=RUNTIME
 binding["schema"]="r47.query96.unroll-loop.seven-full-body-replay-binding.v1"
 binding["all_current_executed_bodies_and_dependencies_identical_to_unroll"]=True
 return binding
def replay_loop(Q,U,Verifier,fixed):
 need(Q["parsed"]["definitions"][NAME]==Q["spec"]["after"]["whole_utf8"].encode(),"whole physical query body bound to executed cut")
 parent=Q["unroll"]["parsed"]
 for n in {x.decode()if isinstance(x,bytes)else x for x in parent["calls"][NAME]}:
  if n in parent["definitions"]:need(Q["parsed"]["definitions"][n]==parent["definitions"][n],"all actual query callees whole-byte unchanged")
 transport=fixed["loop/COMPLETE_PROOF.original.json.zlib.b64"];report=U.parse(fixed["loop/REPORT.original.json"])
 need(pin(transport)=={"bytes":62437,"sha256":"dacea685785808d85e92a93c0047d9797d1d3ee946e101512ea1d9bd32e1edc9"}and transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"canonical entire original proof transport")
 packed=base64.b64decode(transport[:-1],validate=True);need(pin(packed)==ident(report["proof"]["file"]),"entire original compressed proof")
 z=zlib.decompressobj();decoded=z.decompress(packed)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==report["proof"]["decoded"],"strict single original proof stream")
 prior=U.parse(decoded);value=Verifier.verify(Q["spec"]);raw=U.enc(value)
 need(raw==U.enc(prior["cut"]),"all complete symbolic concrete and mutation proof values exactly reproduced")
 need(value["status"]=="PASS_EXACT_QUERY96_NONLEASE_CUT_ONLY"and len(value["symbolic"]["assignments"])==4 and len(value["concrete_controls"])==2304 and len(value["negative_controls"])==6,"complete4/2304/6 current executions")
 need(value["symbolic"]["all_arbitrary_u64_results_and_mutbuf_aliases"]is True and value["symbolic"]["all_call_arguments_order_and_trap_prefixes_equal"]is True and value["whole_function_callee_sites_unchanged"]is True,"full opaque-call symbolic and failure obligations")
 need(value["qualification"]==dict(SOURCE=None,cold=None,native=None,performance=None),"no component qualification inherited")
 relation=prior["source_relation"]
 need(relation["both_runtime_and_unit_composition_orders_equal"]is True and relation["all_four_full_source_inverses"]is True,"full frozen component source relation")
 variant=relation["variants"]["getter32_unroll"]
 need(variant["runtime"]==Q["relation"]["runtime"]and variant["unit"]==Q["relation"]["owner"],"current complete source bound to published component")
 return raw,dict(schema="r47.query96.unroll-loop.actual-cut-replay-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,physical_query_body=pin(Q["parsed"]["definitions"][NAME]),parent_query_body=pin(parent["definitions"][NAME]),actual_callee_bodies={n:pin(Q["parsed"]["definitions"][n])for n in ("dptr",Q["Original"].NAME)},complete_model=pin(raw),original_whole_proof=pin(decoded),original_component_report=pin(fixed["loop/REPORT.original.json"]),verifier=pin(fixed["loop/VERIFY.py"]),symbolic_assignments=4,concrete_controls=2304,negative_controls=6,all_current_controls_reexecuted=True,all_call_arguments_order_and_trap_prefixes_equal=True,original_standalone_resource_qualification_transferred=False,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),native_qualification=None,performance_qualification=None)
def inverse(U,Q,index):
 b=Q["spec"]["before"]["whole_utf8"].encode();a=Q["spec"]["after"]["whole_utf8"].encode()
 inv=dict(schema="r47.query96.unroll-loop.complete110-inverse.v1",before_index=Q["parent_index"],after_index=index,groups={},whole_forward_inverse=True,changed_files=Q["changed_files"],all28_client_bytes_unchanged=True)
 for group,_,count in U.GROUPS:
  inv["groups"][group]={}
  for name,before in Q["before"][group].items():
   after=Q["after"][group][name]
   if group=="source82"and name in(RP,OWNER):restored=exact(after,a,b)
   elif group=="source82"and name==MP:
    need(after==Q["manifest_relation"]["whole_after_utf8"].encode(),"complete manifest after");restored=Q["manifest_relation"]["whole_before_utf8"].encode()
   else:restored=after
   need(restored==before and pin(before)==ident(Q["parent_index"][group][name])and pin(after)==ident(index[group][name]),"every110 complete inverse and complete index identity")
   inv["groups"][group][name]=dict(before=pin(before),after=pin(after),before_utf8=before.decode(),after_utf8=after.decode())
 return inv
