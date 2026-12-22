function deriveMeanNativeFixture(I,B,H) {
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
function ident(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function read(p,label){const raw=B[p.blob_sha];need(typeof raw==="string","complete input: "+label);need(same(H.identity(raw),ident(p)),"complete input three identities: "+label);return raw;}
function pathPin(p){need(p&&typeof p.path==="string"&&/^[a-zA-Z0-9_.\/-]+$/.test(p.path)&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>x==="."||x===".."||x===""),"confined exact file path");need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete immutable file identity");return {path:p.path,...ident(p)};}
need(I.schema==="heptatorch.f64.mean-noad.native-fixture-derivation-input.v1","fixed derivation schema");
const beforeRaw=read(I.original_fixture,"original fixture"),before=JSON.parse(beforeRaw);
need(before.schema==="heptatorch.permute-gradient-version.native-fixture-input.v1"&&before.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE","original complete fixture status");
need(before.files.length===117&&new Set(before.files.map(p=>p.path)).size===117,"original full117 unique inputs");
const S=JSON.parse(read(I.source_construction,"complete4011 construction"));
const C=JSON.parse(read(I.candidate_component,"complete composed HIA component"));
const RC=JSON.parse(read(I.runtime_loading_component,"complete Runtime load-only component"));
const P=JSON.parse(read(I.plan,"complete mean plan"));
need(S.schema==="heptatorch.f64.mean-noad.corrected-source-native-fixture-construction.v1"&&S.source_only===true,"exact source-only complete construction");
need(S.main.core_functions===4011&&S.main.native_definitions===4039&&S.main.global_exports===4022&&S.main.objects===64,"complete HIA definition and object populations");
need(S.main.all_calls===45379&&S.main.external_calls===31812&&S.probe.all_calls===45387&&S.probe.external_calls===31819,"exact main and separate Owner probe call populations");
need(P.paired_case_count===36&&P.native_only_case_count===12&&P.cases.length===36&&P.native_only.length===12,"all36 paired and12 native controls");
need(C.changed_functions.length===7&&C.added_functions.length===6&&C.candidate_units.length===6&&C.moves.length===0,"seven original replacements and six additions in six existing units");
need(same(C.base_source,before.base_source)&&C.base_SOURCE_snapshot===before.base_SOURCE_snapshot,"same complete original4005 SOURCE baseline");
need(RC.schema==="heptatorch.f64.mean-noad.complete-runtime-loading-component.v1"&&same(RC.changed_methods,["Runtime._load"]),"one complete Runtime loading method changed");
const out=JSON.parse(beforeRaw);
out.schema="heptatorch.f64.mean-noad.native-fixture-input.v1";
out.baseline_commit=I.candidate_source_publication;
out.candidate_source_publication=I.candidate_source_publication;
need(/^[0-9a-f]{40}$/.test(out.baseline_commit),"exact source publication");
out.programs=Object.fromEntries(Object.entries(I.programs).map(([k,p])=>[k,pathPin(p)]));
for(const k of ["driver","prepare","build","gate","qualifier","runtime_candidate","native_adapter","suite","api_extension"])need(!!out.programs[k],"complete program role: "+k);
need(same(out.programs.native_adapter,before.programs.native_adapter),"whole original native adapter retained");
out.source_construction=pathPin(I.source_construction);
out.source_constructor=pathPin(I.source_constructor);
out.source_constructor_input=pathPin(I.source_constructor_input);
out.candidate_component=pathPin(I.candidate_component);
out.candidate_units=C.candidate_units;
out.dependencies.candidate_typed_calls=pathPin(I.candidate_typed_calls);
out.candidate=out.programs.runtime_candidate;
out.component=pathPin(I.runtime_loading_component);
out.runtime_loading_component=out.component;
out.plan=pathPin(I.plan);
out.paired_cases=36;
out.native_only_controls=12;
out.full_comparisons_planned=72;
out.actual_native_only_controls_planned=24;
out.complete_comparison_reports_planned=2;
out.scope={
candidate_core_functions:S.main.core_functions,candidate_scoped_functions:S.main.native_definitions,
main_calls:S.main.all_calls,main_external_calls:S.main.external_calls,
probe_calls:S.probe.all_calls,probe_external_calls:S.probe.external_calls,
objects:S.main.objects,cold_build_processes:130,separate_original_owner_probe_preparation_processes:2,
changed_HIA_functions:C.changed_functions.map(p=>p.name),added_functions:C.added_functions.length,moved_functions:C.moves.length,
original_plan_unchanged:false,original_54_strict_comparator_unchanged:false,
complete_mean_plan_bound:true,complete_mean_strict_comparator_bound:true,
original_Owner_and_wire_readback_unchanged:true,Version_candidate_included:true,
f64_mean_noad_candidate_included:true,profile_source_only_rebound_to_actual_candidate:true,
full_PyTorch_qualification:false
};
const files=new Map(before.files.map(p=>[p.path,pathPin(p)]));
const additions=[...Object.values(out.programs),out.source_construction,out.source_constructor,out.source_constructor_input,
out.candidate_component,out.component,out.dependencies.candidate_typed_calls,out.plan,
...out.candidate_units.map(p=>p.after),...I.additional_source_inputs];
for(const p0 of additions){const p=pathPin(p0),old=files.get(p.path);need(!old||same(old,p),"unique fixed path identity: "+p.path);files.set(p.path,p);}
out.files=[...files.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(out.files.length===new Set(out.files.map(p=>p.path)).size,"complete unique file population");
for(const p of additions)need(out.files.some(q=>q.path===p.path&&same(ident(q),ident(p))),"included complete dependency: "+p.path);
for(const k of ["base_SOURCE_snapshot","source_snapshot","coherent_baseline_publication","base_source","base_native",
"native_tools","native_address_limit","runtime_base","source_spec","public_contract","native_contract","source_contract",
"values_source","original_roles","private_boundary","original_journal","native_observer","dtype_common",
"fixed_reference","per_child_timeout_seconds","actual_reference_processes_planned","actual_native_Runtime_processes_planned",
"complete_empty_Owner_proofs_planned","empty_owner_proofs_per_cold_execution","original_private_boundary_SOURCE_controls_planned",
"actual_supervised_smoke_processes_planned","actual_SOURCE_control_processes_planned","original_supervisor_unchanged",
"original_private_helper_unchanged","private_boundary_version","canonical_installation_modified","candidate_installation_admitted",
"old_image_qualification_transferred","candidate_Tensor_methods_changed","candidate_Runtime_methods_changed",
"candidate_original_Tensor_operation_bodies_unchanged","candidate_original_Session_and_EventJournal_bodies_unchanged",
"actual_CPython","actual_Torch","actual_native","full_PyTorch_qualification","original_diagnostic","original_protocol",
"original_Prepared_SOURCE_controls_planned"])need(same(before[k],out[k]),"whole original field retained: "+k);
need(out.per_child_timeout_seconds===600&&out.actual_reference_processes_planned===1&&out.actual_native_Runtime_processes_planned===2,"original bounded three actual child processes");
need(out.complete_empty_Owner_proofs_planned===2&&out.original_private_boundary_SOURCE_controls_planned===32&&out.original_Prepared_SOURCE_controls_planned===13,"complete original Owner and SOURCE control populations");
need(out.canonical_installation_modified===false&&out.actual_CPython===false&&out.actual_native===false&&out.actual_Torch===false,"source-only fixture grants no execution");
const edits=[];
for(const k of new Set([...Object.keys(before),...Object.keys(out)]))if(!same(before[k],out[k]))edits.push({key:k,before_present:Object.prototype.hasOwnProperty.call(before,k),before:before[k],after:out[k]});
const inverse=JSON.parse(JSON.stringify(out));
for(const e of edits){if(e.before_present)inverse[e.key]=e.before;else delete inverse[e.key];}
need(same(inverse,before),"whole semantic inverse equals original fixture");
const raw=JSON.stringify(out,null,2)+"\n";
return {schema:"heptatorch.f64.mean-noad.complete-native-fixture-forward-inverse.v1",
status:"PASS_SOURCE_DERIVATION_ONLY",complete_checks:checks.length,checks,
before:{pin:I.original_fixture,complete_utf8:beforeRaw},after:{identity:H.identity(raw),complete_utf8:raw},
changed_complete_fields:edits,whole_original_semantic_inverse:inverse,complete_fixed_file_count:out.files.length,
actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false};
}
