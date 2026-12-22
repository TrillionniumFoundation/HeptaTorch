function createImportOrderNativeSuccessor(D,M,U) {
"use strict";
const {copy,equal,encode,full,jsonFile,textFile}=D;
function run(B,X) {
 const checks=[];function need(ok,label){if(!ok)throw Error("source import order native: "+label);checks.push(label);}
 const S0=JSON.parse(full(B.source,"complete prior SOURCE")),S=JSON.parse(full(X.source,"complete corrected SOURCE")),N0=JSON.parse(full(B.native,"complete prior native")),R=S.source_composition.physical_import_order_correction;
 need(B.source.pin.blob_sha==="7f8e2e77406cd0925cc71ea0693cbb59f61d9331"&&X.source.pin.blob_sha==="191540daad5585891282fffd02662cdc661b0a61","exact immediate SOURCE pair");
 need(B.native.pin.blob_sha==="948455b69b76892f3f644aadf1aa3dc3ee58b344"&&B.sourceMap.pin.blob_sha==="1de8ef652a44f9aee2e06716cdb1b1c54a6816c1","exact current native/map before");
 need(X.source_publication==="a24b1caec67232f57cc04624359bfe0aac4e1707"&&X.source_tree==="618f60316b603ca3a982a7fcc5e3924381f91860"&&X.canonical_before==="361382083582499e1466af6d7481531e748b5a8a","real corrected SOURCE snapshot");
 for(const k of ["source","complete_source_identity","complete_counts","qualification_only_counts","packing_strategy","complete_inverse_layers","limits","scope","permute_component","permute_profile","permute_revision","view_audit_scratch_revision","parameter_reply_revision","joint_revision","pure_math_group_revision"])need(equal(S[k],S0[k]),"entire semantic/source ancestry unchanged "+k);
 const changed=S.complete_units.filter(r=>!equal(r,S0.complete_units.find(v=>v.name===r.name)));
 need(changed.length===1&&changed[0].name==="main_callforward_3908_v1_54"&&S.complete_units.length===64,"one physical unit54 declaration move only");
 const allowed=new Set(["aggregate_reconstruction","complete_aggregate_reconstruction_descriptor","complete_plan_identity","complete_plan_manifest","complete_units","lineage","manifest","parent4005_scalar_binding","source_composition","source_interface"]);
 for(const k of Object.keys(S))if(!allowed.has(k))need(equal(S[k],S0[k]),"whole other SOURCE field "+k);
 need(R.schema==="heptatorch.physical-source-import-order-correction.v1"&&R.changed_function_bodies===0&&R.changed_ABIs===0&&R.changed_exports===0&&R.changed_call_sites===0&&R.changed_external_declarations===1&&R.strict_original_checker_predicates_unchanged===true,"pure physical order repair, all original guards");
 need(equal(R.prior_source,B.source.pin)&&equal(R.whole_source_unchanged,S.complete_source_identity),"exact repair parent and unchanged aggregate");
 const component=JSON.parse(full(X.repairComponent,"complete unit54 component"));
 need(equal(X.repairComponent.pin,R.component)&&component.schema==="heptatorch.source.external-declaration-order-correction.v1"&&component.source_semantics_unchanged===true,"whole source correction component");
 const before=component.complete_before,after=component.complete_after,m=component.whole_move;
 need(equal(U.identity(before),{blob_sha:component.unit_before.blob_sha,bytes:component.unit_before.bytes,sha256:component.unit_before.sha256})&&equal(U.identity(after),{blob_sha:component.unit_after.blob_sha,bytes:component.unit_after.bytes,sha256:component.unit_after.sha256}),"entire actual unit before and after");
 need(equal(component.unit_before,R.complete_prior_unit)&&equal(component.unit_after,changed[0])&&equal(component.unit_after,R.complete_current_unit),"actual changed physical unit identities");
 need(m.bytes===92&&m.from_index===188&&m.to_index===44&&m.from_byte===20185&&m.to_byte===5852&&before.slice(m.from_byte,m.from_byte+m.bytes)===m.complete_external_header,"exact complete 92-byte header move");
 const stripped=before.slice(0,m.from_byte)+before.slice(m.from_byte+m.bytes);
 need(stripped.slice(0,m.to_byte)+m.complete_external_header+stripped.slice(m.to_byte)===after,"whole physical forward equals actual after");
 const reverse=after.slice(0,m.to_byte)+after.slice(m.to_byte+m.bytes);
 need(reverse.slice(0,m.from_byte)+m.complete_external_header+reverse.slice(m.from_byte)===before,"whole physical inverse equals actual before");
 const definitions=x=>x.slice(x.search(/^fn [^\n]* entry\(/m));
 need(definitions(before)===definitions(after),"all full HIA function bodies and order unchanged");
 const imports=x=>[...x.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]* external\(\)\n/gm)].map(m=>m[1]);
 const aimports=imports(after);need(aimports.length===189&&equal(aimports,[...aimports].sort())&&equal([...imports(before)].sort(),aimports),"all original external names sorted without ABI change");
 const checkerBefore=full(B.sourceChecker,"whole prior source checker"),checkerAfter=full(X.checker,"whole corrected source checker");
 const oldPair=JSON.stringify({bytes:B.source.pin.bytes,sha256:B.source.pin.sha256}),newPair=JSON.stringify({bytes:X.source.pin.bytes,sha256:X.source.pin.sha256});
 need(checkerBefore.split(oldPair).length===2&&checkerBefore.replace(oldPair,newPair)===checkerAfter,"whole original checker changes only current CONTRACT pair");
 const snapshot=JSON.parse(full(X.snapshotReceipt,"complete actual snapshot receipt"));
 need(snapshot.commit.sha===X.source_publication&&snapshot.commit.tree.sha===X.source_tree&&snapshot.commit.parents.length===1&&snapshot.commit.parents[0].sha===X.canonical_before&&snapshot.source_paths.length===74&&snapshot.native_before_paths.length===23&&snapshot.all_actual_tree_entries_equal===true,"complete actual GitHub tree and all native before bindings");
 const out={};for(const role of X.output_python_roles){const v=textFile(B.files[role],[],role);need(v.raw===B.files[role].raw,"entire Python body unchanged "+role);out[role]=v;}
 need(X.output_python_roles.length===17&&new Set(X.output_python_roles).size===17,"all original 17 production Python roles");
 const N=copy(N0);N.candidate_manifest=copy(S.manifest);N.source_contract=copy(X.source.pin);N.source_checker=copy(X.checker.pin);N.source_interface=copy(S.source_interface);
 for(const key of Object.keys(N0))if(!["candidate_manifest","source_contract","source_checker","source_interface"].includes(key))need(equal(N[key],N0[key]),"whole native field unchanged "+key);
 need(N.source_publication===null&&N.native_execution_enabled===false&&N.actual_native_image===null&&N.native_qualification===null&&N.actual_source_qualification===null,"immutable unqualified template only");
 const native=jsonFile(B.native,N,"native contract");out[native.role]=native;
 const C={out,native,consumer:out["check_consumers.py"],files:[native]};
 const evidence=JSON.parse(full(X.consumerEvidence,"complete unchanged consumer evidence"));
 need(evidence.complete_before===B.files["check_consumers.py"].raw&&evidence.complete_after===C.consumer.raw&&equal(evidence.whole_source_contract,X.source.pin)&&equal(evidence.complete_main_counts,S.complete_counts)&&equal(evidence.complete_probe_counts,S.qualification_only_counts),"same whole consumer guards with exact corrected source");
 need(equal(X.current_delta.changed_units,["main_callforward_3908_v1_54"])&&X.current_delta.new_call_sites===0&&X.current_delta.new_external_call_sites===0&&X.current_delta.whole_unchanged_units===63,"current physical delta is not historical permutation delta");
 const originalMap=JSON.parse(B.sourceMap.raw),intermediate=M.deriveMap(B,X,C),body=JSON.parse(intermediate.raw);
 for(const key of ["previous_view_audit_scratch_delta","previous_consumer_inverse_census_correction","previous_consumer_call_census_correction"])body[key]=copy(originalMap[key]);
 body.before_import_order_correction={source_native_map:copy(B.sourceMap.pin),current_corrective_delta:copy(originalMap.current_corrective_delta),consumer_inverse_census_correction:copy(originalMap.consumer_inverse_census_correction),consumer_call_census_correction:copy(originalMap.consumer_call_census_correction)};
 body.physical_import_order_correction=copy(R);
 const map=jsonFile(B.sourceMap,body,"source/native consumer map");
 const ci=M.deriveCI(B,X,C,map),oldCI=JSON.parse(B.ciMap.raw),newCI=JSON.parse(ci.ciMap.raw);
 newCI.before_import_order_correction=copy(oldCI.corrective_scope);
 newCI.corrective_scope={source:copy(S.complete_source_identity),source_snapshot:X.source_publication,source_contract:copy(X.source.pin),physical_order_component:copy(X.repairComponent.pin),immediate_changed_units:["main_callforward_3908_v1_54"],all_original_64_native_gates_retained:true,original_unit49_diagnostic_is_unchanged:true,original_unit49_HIA_is_unchanged:true,unit49_diagnostic_changes_only_common_identity:false,complete_unchanged_core_functions:4005,complete_unchanged_functions:S.complete_counts.native_definitions,complete_changed_functions:[],all_original_call_targets_and_multiplicities_preserved:true,new_call_sites:0,new_external_call_sites:0,new_whole_body_moves:0,moved_external_declaration_bytes:92,whole_unchanged_units:63,Parameter_reply_and_retained_Saved_history_preserved:true,diagnostic_algorithm_and_supervision_unchanged:true,new_bound_unit49_diagnostic_actual_execution:false,only_unit49_isolated_compile_claimed:true,full64_two_cold_required:true,old_image_qualification_transferred:false};
 const finalCI=jsonFile(B.ciMap,newCI,"native CI integration");
 const outputs=[...Object.values(out),map,ci.fresh,ci.workspace,ci.workflow,finalCI];
 need(outputs.length===23&&new Set(outputs.map(x=>x.pin.path)).size===23,"complete 23 output paths");
 for(const r of outputs){const old=r.role==="native contract"?B.native:r.role==="source/native consumer map"?B.sourceMap:r.role==="fresh toolchain contract"?B.fresh:r.role==="workspace toolchain contract"?B.workspace:r.role==="standalone14 workflow"?B.workflow:r.role==="native CI integration"?B.ciMap:B.files[r.role];need(equal(r.derivation.before,old.pin),"whole original before "+r.role);if(r.derivation.kind==="JSON")need(encode(D.apply(JSON.parse(r.raw),r.derivation.edits,true))===old.raw,"whole canonical JSON inverse "+r.role);}
 need(equal(JSON.parse(ci.fresh.raw).source_admission_order,JSON.parse(B.fresh.raw).source_admission_order)&&equal(JSON.parse(ci.workspace.raw).source_admission_order,JSON.parse(B.workspace.raw).source_admission_order),"exact original activation and compiler phase ordering");
 need((ci.workflow.raw.match(/^      - name:/gm)||[]).length===14&&(ci.workflow.raw.match(/^        run: \|/gm)||[]).length===11,"all original standalone steps and shell scalars");
 return {schema:"heptatorch.source-import-order.native-successor.v1",status:"COMPLETE_SOURCE_ONLY_NATIVE_BINDINGS",source_snapshot:X.source_publication,source_contract:X.source.pin,native,map,files:outputs,checks_count:checks.length,checks,production_count:23,changed_count:outputs.filter(r=>r.pin.blob_sha!==r.derivation.before.blob_sha).length,unchanged_Python_roles:X.output_python_roles,all_original_native_populations_and_controls_preserved:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,old_qualification_transferred:false,ref_writes:false};
}
return {run};
}
