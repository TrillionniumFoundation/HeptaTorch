"""Exact one-reader layer above the unchanged complete32 composition and model controls.
Every physical gate reads the candidate. Only original semantic replay uses the
complete inverse to the original32 source and then its exact ef9b donor.
"""
import copy,hashlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
NAME="r43_local_getw_scan3920v1_27"
PARENT={"bytes":37985,"sha256":"9f517e52a81604fb7284a33b7626accece58b1018b37e36ceab34a57b6705b59"}
RUNTIME={"bytes":15629615,"sha256":"c117a63912b827d723df3cb9c4247bfa095239674aaffc01ef589f82bb97bc2b"}
UNIT={"bytes":697083,"sha256":"170b9224074b30dbbc5be323f6d50562e28cd11781ef3a1c80b593515681c4ee"}
COUNTS=dict(functions=4459,blocks=44228,instructions=210862,external_calls=25197,unit_count=64)
MODEL={"bytes":224904,"sha256":"85ed00294fa99cb48ca77442ea0b96079e014a924bfa34d9bf5bb45255fbc343"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(raw,before,after):
 need(raw.count(before)==1,"one complete explicit span")
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete unique span inverse")
 return result
def verify_control(U,fixed):
 proof=U.parse(fixed["QUERY96_SOURCE_CONTROL_INVERSE.json"])
 before=fixed["SOURCE.getw32.original.py"];after=fixed["SOURCE.py"]
 need(pin(before)==proof["before"]and pin(after)==proof["after"],"whole original32 and unroll SOURCE controls")
 need(proof["whole_before_utf8"].encode()==before and proof["whole_after_utf8"].encode()==after,"complete stored control endpoints")
 current=before
 for e in proof["edits"]:current=exact(current,e["before_utf8"].encode(),e["after_utf8"].encode())
 need(current==after,"whole SOURCE exact forward")
 for e in reversed(proof["edits"]):current=exact(current,e["after_utf8"].encode(),e["before_utf8"].encode())
 need(current==before,"whole original32 SOURCE restored")
 core=proof["whole_original_semantic_core"].encode()
 need(pin(core)==proof["semantic_core"]and before.count(core)==after.count(core)==1,"entire original semantic core unchanged")
 return dict(before=pin(before),after=pin(after),edits=len(proof["edits"]),semantic_core=pin(core),whole_forward_inverse=True)
def prepare(U,M,G,C32,fixed,T):
 prior=U.parse(fixed["GETW32_ACTUAL_INDEX.original.json"])
 need(pin(fixed["GETW32_ACTUAL_INDEX.original.json"])==PARENT,"exact actual getter32 index")
 need(prior["schema"]=="r47.getw32.complete-physical-semantic-source.static-source-index.v1"and prior["status"]=="PASS_GETW32_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY","exact complete32 source identity")
 need(prior["actual_source"]is True and prior["actual_cold"]is None and prior["actual_native"]is None and prior["unit_count"]==64 and prior["limits"]==M.LIMITS,"distinct source-only parent")
 G.check_groups(U,C32["after"],prior)
 parent_report=U.parse(fixed["GETW32_ACTUAL_REPORT.original.json"])
 need(parent_report["status"]==prior["status"]and ident(parent_report["source_index"])==PARENT,"entire original source record identity")
 for key in("all64_original14_passed","all32_full_bodies_explicitly_projected","other4427_complete_bodies_unchanged","all1302_full_HIA_controls_and8_mutants_reexecuted","original_VM_and_original_complete_semantic_core_unchanged"):
  need(parent_report[key]is True,"historical source predicate "+key)
 need(parent_report["actual_cold"]is None and parent_report["actual_native"]is None,"no historical native authority inherited")
 S=U.parse(fixed["unroll/SPEC.json"]);T.verify_spec(S)
 before=C32["after"];after=G.copied(before)
 changed_runtime,changed_owner,relation=T.apply(before["source82"][RP],before["source82"][OWNER],S)
 need(relation==U.parse(fixed["unroll/SOURCE_RELATION.original.json"]),"complete frozen one-reader relation")
 need(pin(changed_runtime)==RUNTIME and pin(changed_owner)==UNIT,"complete new physical source pins")
 after["source82"][RP]=changed_runtime;after["source82"][OWNER]=changed_owner
 manifest,manifest_relation=G.manifest_for(U,M,before,after)
 parsed=M.parse_source(changed_runtime);old=C32["physical_parsed"]
 need(parsed["signatures"]==old["signatures"]and set(parsed["definitions"])==set(old["definitions"]),"all4459 full signatures and membership")
 changed={n for n in old["definitions"]if old["definitions"][n]!=parsed["definitions"][n]}
 need(changed=={NAME}and NAME in C32["names"]and len(C32["names"]-{NAME})==31,"one of32 exact getter bodies changed")
 row=S["functions"][NAME];b=row["before"]["whole_utf8"].encode();a=row["after"]["whole_utf8"].encode()
 need(old["definitions"][NAME]==b and parsed["definitions"][NAME]==a,"full actual one-reader bodies")
 for n in set(old["definitions"])-{NAME}:
  need(parsed["definitions"][n]==old["definitions"][n]and parsed["calls"][n]==old["calls"][n],"all4458 other definitions and ordered calls unchanged")
 need({k:parsed[k]-old[k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=0,instructions=65),"only65 new aggregate instructions")
 need({k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"full candidate aggregate counts")
 for n,e in {"getw":S["canonical"],**S["dependencies"]}.items():
  need(parsed["definitions"][n]==old["definitions"][n]==e["whole_utf8"].encode(),"canonical getter and full unchanged address closure")
 need(manifest_relation["changed_unit_names"]==["scan3920v1_27"],"one unchanged-import owner")
 source_changes=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n])
 need(source_changes==sorted((RP,MP,OWNER)),"exact three source files")
 for group,_,count in U.GROUPS:
  need(set(before[group])==set(after[group])and len(after[group])==count,"complete110 current membership")
  if group!="source82":need(before[group]==after[group],"all28 parent clients unchanged")
 physical_context=dict(C32)
 physical_context.update(after=after,manifest=manifest,physical_parsed=parsed)
 need(C32["after"]==before and pin(C32["after"]["source82"][RP])==G.FINAL_RUNTIME,"original32 context not mutated")
 return dict(parent_index=prior,before=before,after=after,manifest=manifest,parsed=parsed,physical_context=physical_context,spec=S,relation=relation,manifest_relation=manifest_relation,changed_files=source_changes,control_inverse=verify_control(U,fixed))
def physical_gate(Q,G,C32,M,raw,units,summary):
 need(raw==Q["after"]["source82"][RP]and pin(raw)==RUNTIME,"whole physical candidate gate input")
 rows,external,original=G.physical_gate(Q["physical_context"],M,raw,units,summary)
 found=[(e,b,p)for e,b,p in units if e["name"]=="scan3920v1_27"]
 need(len(found)==1,"one scan27 physical owner")
 e,b,p=found[0]
 need(b==Q["after"]["source82"][OWNER]and pin(b)==UNIT,"whole current owner")
 parent=M.parse_source(C32["after"]["source82"][OWNER],unit=True)
 need(len(parent["signatures"])==256 and parent["blocks"]==1626 and parent["instructions"]==8030,"exact original builder parent-unit statistics")
 need(Q["relation"]["unit_instructions"]==8086 and Q["spec"]["resource_relation"]["unit_value_instructions_before"]==8021,"original component observations retained without rewriting")
 need(len(p["signatures"])==256 and p["blocks"]==1626 and p["instructions"]==8095 and p["instructions"]-parent["instructions"]==65 and p["definitions"][NAME]==Q["spec"]["functions"][NAME]["after"]["whole_utf8"].encode(),"original256 and8192 unit limits on new complete body")
 need(external==COUNTS["external_calls"],"one external call replaces one external call")
 need(Q["parsed"]["calls"][NAME]!=C32["physical_parsed"]["calls"][NAME],"call getw replaced explicitly by object_address")
 return rows,external,dict(schema="r47.query96.unroll.complete64-ABI-DAG.v1",parent_index=PARENT,physical_runtime=RUNTIME,physical_owner=UNIT,original_complete64_gate=original,one_reader_relation=Q["relation"],all_physical_checks_without_projection=True,no_ABI_or_import_changes_from_original32=True,unit_signatures=256,unit_blocks=1626,unit_instructions=8095,original_parser_observation=dict(parent_unit=pin(C32["after"]["source82"][OWNER]),parent_instructions=8030,physical_instructions=8095,delta=65,original_component_parent_instructions=8021,original_component_physical_instructions=8086,complete_original_component_relation_retained=True,remaining_instruction_slots=97),limits=M.LIMITS)
def project(Q,G,C32,M,physical):
 need(physical==Q["after"]["source82"][RP]and pin(physical)==RUNTIME,"whole unroll physical runtime before explicit projection")
 row=Q["spec"]["functions"][NAME];b=row["before"]["whole_utf8"].encode();a=row["after"]["whole_utf8"].encode()
 original32=exact(physical,a,b)
 need(original32==C32["after"]["source82"][RP]and pin(original32)==G.FINAL_RUNTIME,"entire actual32 runtime restored before original strict projection")
 result,parsed,original=G.project(C32,M,original32)
 need(result==C32["donor"]["source82"][RP],"entire ef9b donor after both exact projection stages")
 return result,parsed,dict(schema="r47.query96.unroll.explicit-whole-source-semantic-projection.v1",physical_runtime=RUNTIME,original32_runtime=pin(original32),original32_index=PARENT,semantic_donor_runtime=pin(result),one_complete_function=dict(name=NAME,before=pin(b),after=pin(a),whole_before_utf8=b.decode(),whole_after_utf8=a.decode()),original32_projection=original,other31_getter_bodies_and4458_other_complete_bodies_unchanged=True,all_other_runtime_bytes_identical=True,original_VM_and_primitive_whitelist_unchanged=True,physical110_ABI_DAG_SSA_CFG_never_projected=True,full202_HIA_replay_required=True)
def replay_full_HIA(Q,U,M,Model,fixed):
 S=Q["spec"];physical=Q["parsed"]
 need(physical["definitions"][NAME]==S["functions"][NAME]["after"]["whole_utf8"].encode(),"actual physical unrolled body executed by model")
 for n,e in {"getw":S["canonical"],**S["dependencies"]}.items():
  need(physical["definitions"][n]==e["whole_utf8"].encode(),"every actual physical model dependency")
 proof=U.parse(fixed["unroll/MODEL_INVERSE.json"])
 before=fixed["unroll/ORIGINAL_BOUNDARY_MODEL.py"];after=fixed["unroll/MODEL.py"]
 need(pin(before)==proof["before"]and pin(after)==proof["after"]and before==proof["whole_before_utf8"].encode()and after==proof["whole_after_utf8"].encode(),"whole202 model controller endpoints")
 current=before
 for e in proof["exact_edits"]:current=exact(current,e["before"].encode(),e["after"].encode())
 need(current==after,"whole202 model exact forward")
 for e in reversed(proof["exact_edits"]):current=exact(current,e["after"].encode(),e["before"].encode())
 need(current==before and proof["original_VM_executable_and_primitive_whitelist_unchanged"]is True,"whole original model restored without new primitive allowance")
 vm=fixed["SOURCE_MODEL.original.py"]
 need(vm==fixed["unroll/SOURCE_MODEL.original.py"],"complete original VM bytes reused")
 value=Model.verify(S,vm);raw=U.enc(value)
 need(pin(raw)==MODEL and raw==fixed["unroll/COMPLETE_MODEL.original.json"],"all202 observations and5 mutants exactly reproduce complete frozen model")
 need(value["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(value["controls"])==202 and len(value["mutation_controls"])==5,"all202 and5 current executions")
 for key in("all_whole_memory_returns_errors_and_ordered_byte_reads_equal","original_VM_methods_unchanged","primitive_whitelist_unchanged","exact_original_loop_block_delta_checked_per_case"):
  need(value[key]is True,"whole-HIA model predicate "+key)
 binding=dict(schema="r47.query96.unroll.actual-full-HIA-replay-binding.v1",physical_runtime=RUNTIME,physical_body=pin(physical["definitions"][NAME]),physical_dependencies={n:pin(physical["definitions"][n])for n in ["getw",*S["dependencies"]]},complete_model=MODEL,model_controller=pin(after),original_VM=pin(vm),original202_full_proof_reexecuted=True,controls=202,mutation_controls=5,whole_memory_returns_errors_and_ordered_byte_reads_equal=True,original_model_resource_qualification_transferred=False,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),native_qualification=None)
 return raw,binding
def bind_seven(Q,C32,G,original):
 need(original["physical_runtime"]==G.FINAL_RUNTIME and original["all1302_and8_executed"]is True,"original seven replay complete result")
 names=list(C32["S7"]["functions"]);deps=list(C32["S7"]["dependencies"])+["getw"]
 need(NAME not in names+deps,"unroll target outside seven executed closure")
 for n in names+deps:need(Q["parsed"]["definitions"][n]==C32["physical_parsed"]["definitions"][n],"whole physical seven execution closure unchanged")
 need(original["executed_physical_bodies"]=={n:pin(Q["parsed"]["definitions"][n])for n in names}and original["executed_physical_dependencies"]=={n:pin(Q["parsed"]["definitions"][n])for n in deps},"seven actual body/dependency pins bound to current physical source")
 return dict(schema="r47.query96.unroll.seven-full-body-replay-binding.v1",physical_runtime=RUNTIME,original_complete_replay=original,executed_physical_bodies=original["executed_physical_bodies"],executed_physical_dependencies=original["executed_physical_dependencies"],all1302_and8_executed=True,complete_original_predicate_core_unchanged=True,original_VM_methods_unchanged=True,qualification_transferred=False,outer_SOURCE_budget=original["outer_source_budget"])
def inverse(U,Q,index):
 row=Q["spec"]["functions"][NAME];b=row["before"]["whole_utf8"].encode();a=row["after"]["whole_utf8"].encode()
 inv=dict(schema="r47.query96.unroll.complete110-inverse.v1",before_index=Q["parent_index"],after_index=index,groups={},whole_forward_inverse=True,changed_files=Q["changed_files"],all28_client_bytes_unchanged=True)
 for group,_,count in U.GROUPS:
  inv["groups"][group]={}
  for name,before in Q["before"][group].items():
   after=Q["after"][group][name]
   if group=="source82"and name in(RP,OWNER):restored=exact(after,a,b)
   elif group=="source82"and name==MP:
    need(after==Q["manifest_relation"]["whole_after_utf8"].encode(),"complete manifest after")
    restored=Q["manifest_relation"]["whole_before_utf8"].encode()
   else:restored=after
   need(restored==before and pin(before)==ident(Q["parent_index"][group][name])and pin(after)==ident(index[group][name]),"each110 full inverse with complete index identities")
   inv["groups"][group][name]=dict(before=pin(before),after=pin(after),before_utf8=before.decode(),after_utf8=after.decode())
 return inv
