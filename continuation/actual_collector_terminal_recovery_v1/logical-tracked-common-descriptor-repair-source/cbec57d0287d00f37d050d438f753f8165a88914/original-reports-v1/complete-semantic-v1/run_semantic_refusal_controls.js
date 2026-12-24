"use strict";
// Refusals operate on derived comparison models only. Original retained report bytes are never rewritten.
function runCommon131SemanticRefusalControls(H,api,A,parseRaw) {
 const P=api.prepare(A),models=Object.fromEntries(Object.entries(A.reports).map(([role,r])=>[role,parseRaw(r.raw).value]));
 const positive=api.modelChecks(P,models);
 if(positive.check_count!==6811)throw Error("exact actual positive model baseline before refusals");
 const cases=[];
 function refuse(name,role,change,expected){
   const altered={...models,[role]:JSON.parse(JSON.stringify(models[role]))};change(altered[role]);
   let caught=null;try{api.modelChecks(P,altered);}catch(e){caught=String(e.message);}
   if(caught!==expected)throw Error("semantic refusal "+name+": expected "+expected+"; got "+caught);
   cases.push({name,target_role:role,expected_error:expected,complete_error:caught,status:"PASS",derived_comparison_model_only:true,original_report_bytes_changed:false});
 }
 const c=models.common,l=models.logical,t=models.tracked,r=models.readmission;
 const first=c.complete_physical_readbacks[0].path.replace("/home/runner/work/HeptaTorch/HeptaTorch/","");
 const logicalPin=Object.values(l.complete_fixed_inputs_before)[0].pin.path;
 refuse("changed-complete-source-input-identity","common",x=>{x.complete_physical_readbacks[0].identity.sha256="0".repeat(64);},"common131 common: whole current physical source "+first);
 refuse("same-size-physical-custody-nanosecond-change","common",x=>{const f=x.complete_physical_readbacks.find(q=>q.path.endsWith("/"+logicalPin));f.physical.st_mtime_ns={__exact_decimal_integer__:"1798068000000000000"};},"common131 relations: same logical physical checkout "+logicalPin);
 refuse("missing-one-compiled-Python-input","common",x=>{x.complete_compiled_python.pop();},"common131 common: all767 inputs and300 compilation results");
 refuse("old123-logical-report-identity-substitution","common",x=>{x.complete_fresh_logical_source_report.identity.blob_sha="e313ab0000000000000000000000000000000000";},"common131 common: fresh complete report logical-report");
 refuse("unknown-physical-field-not-stripped","common",x=>{x.complete_fresh_owner_source_report.physical.unexpected=1;},"common131 common: fresh complete report tracked-report");
 refuse("one-failed-descriptor-case-not-hidden-by-counts","common",x=>{x.complete_ancestor_descriptor_controls.controls[0].status="FAIL";},"common131 common: entire descriptor output embedded without change");
 refuse("changed-readmission-descriptor-metadata","readmission",x=>{x.exact_ancestor_descriptor_readback.bindings[0].descriptor.unexpected_metadata=1;},"common131 common: entire descriptor readback and separate readmission");
 refuse("common-native-execution-claim","common",x=>{x.actual_native=true;},"common131 common: common exact false actual_native");
 refuse("extra-common-report-field","common",x=>{x.unrecognized_admission=true;},"common131 common: exact complete common report field population");
 refuse("changed-original-custody-definition-identity","logical",x=>{x.complete_retained_custody.complete_preserved_regions[0].sha256="0".repeat(64);},"common131 relations: all twelve original complete custody identities");
 refuse("tracked-case-expected-branch-substitution","tracked",x=>{x.complete_classifier_source_controls[0].selected="commit";},"common131 relations: original exact case and expected branch tracked_classifier_cases/0");
 refuse("readmission-control-count-cannot-claim-standalone-execution","readmission",x=>{x.complete_owner_source_admission.source_classifier_control_count=277;},"common131 readmission: entire owner controls=False branch field source_classifier_control_count");
 refuse("readmission-control-output-must-stay-empty","readmission",x=>{x.complete_owner_source_admission.complete_classifier_source_controls=[t.complete_classifier_source_controls[0]];},"common131 readmission: entire owner controls=False branch field complete_classifier_source_controls");
 refuse("readmission-original-regular-file-custody-change","readmission",x=>{x.complete_owner_source_admission.complete_source_inputs[0].physical.st_ino+=1;},"common131 readmission: entire owner controls=False branch field complete_source_inputs");
 refuse("current-logical-composition-cannot-claim-native-admission","readmission",x=>{x.complete_logical_SOURCE_composition.native_qualification_granted=true;},"common131 readmission: entire logical verifier object matches same-job logical report");
 refuse("unknown-ancestor-pin-metadata-not-projected-away","readmission",x=>{x.complete_F64_predecessor_source_admission.complete_c7_predecessor_source_admission.complete_original_four_parent_source_admission.complete_input_pins[0].unknown_metadata="unbound";},"common131 readmission: whole original core input "+r.complete_F64_predecessor_source_admission.complete_c7_predecessor_source_admission.complete_original_four_parent_source_admission.complete_input_pins[0].path);
 refuse("c7-one-whole-parent-route-endpoint-change","readmission",x=>{x.complete_F64_predecessor_source_admission.complete_c7_predecessor_source_admission.whole_parent_routes[0].after.sha256="0".repeat(64);},"common131 readmission: c7 exact four-parent whole route 0");
 refuse("F64-one-whole-direct-route-endpoint-change","readmission",x=>{x.complete_F64_predecessor_source_admission.complete_c7_to_metadata_unit_routes[0].before.sha256="0".repeat(64);},"common131 readmission: F64 exact direct whole route 0");
 refuse("tracked-one-whole-parent-route-endpoint-change","readmission",x=>{x.whole_parent_routes[255].after.sha256="0".repeat(64);},"common131 readmission: tracked exact four-parent whole route 255");
 refuse("tracked-F64-direct-route-endpoint-change","readmission",x=>{x.complete_F64_to_tracked_unit_routes[0].before.sha256="0".repeat(64);},"common131 readmission: tracked exact direct whole route 0");
 refuse("readmission-missing-source-input-union-row","readmission",x=>{x.complete_input_pins.pop();},"common131 readmission: tracked complete source input union");
 refuse("readmission-native-admission-placeholder","readmission",x=>{x.current_native_admission={};},"common131 readmission: tracked complete inherited or successor field current_native_admission");
 function preRefuse(name,change,expected){
   const altered={...A,sources:{...A.sources},checkout:{...A.checkout,entries:A.checkout.entries.map(r=>({...r,tree_entry:{...r.tree_entry}}))}};change(altered);
   let caught=null;try{api.prepare(altered);}catch(e){caught=String(e.message);}
   if(caught!==expected)throw Error("source binding refusal "+name+": expected "+expected+"; got "+caught);
   cases.push({name,target_role:"original_source_checkout",expected_error:expected,complete_error:caught,status:"PASS",derived_comparison_model_only:true,original_report_bytes_changed:false});
 }
 preRefuse("logical-fixture-same-bytes-wrong-source-input-path",x=>{const s=x.sources.logical_input;x.sources.logical_input={...s,pin:{...s.pin,path:s.pin.path.replace("fixture-input.json","source-input.json")}};},"common131 preparation: exact current source role logical_input");
 preRefuse("wrong-original-source-commit",x=>{x.checkout.commit="3223a65c25a477a7e7369b398bdb614fba6d974b";},"common131 preparation: exact actual source checkout");
 preRefuse("same-source-path-wrong-tree-entry-blob",x=>{x.checkout.entries[0].tree_entry.sha="0".repeat(40);},"common131 preparation: actual complete tree path "+A.checkout.entries[0].pin.path);
 preRefuse("same-source-path-symlink-tree-entry",x=>{x.checkout.entries[0].tree_entry.mode="120000";},"common131 preparation: actual complete tree path "+A.checkout.entries[0].pin.path);
 for(const [name,raw,expected]of [
  ["duplicate-JSON-key",'{ "a":1, "a":2 }',"stopped-source-decode: unique nonreserved JSON object key"],
  ["reserved-exact-integer-object-injection",'{"__exact_decimal_integer__":"1798068000000000000"}',"stopped-source-decode: unique nonreserved JSON object key"],
  ["nonfinite-JSON-number",'{"a":1e999}',"stopped-source-decode: finite JSON number"],
  ["trailing-JSON-payload",'{"a":1} null',"stopped-source-decode: complete JSON EOF"]
 ]){
  let caught=null;try{parseRaw(raw);}catch(e){caught=String(e.message);}
  if(caught!==expected)throw Error("strict JSON refusal "+name+": "+caught);
  cases.push({name,target_role:"strict_JSON_boundary",expected_error:expected,complete_error:caught,status:"PASS",derived_comparison_model_only:true,original_report_bytes_changed:false});
 }
 const exact='{"n":1798068008979471087}',p=parseRaw(exact);
 if(p.value.n.__exact_decimal_integer__!=="1798068008979471087"||p.unsafe_integer_lexemes.length!==1||p.unsafe_integer_lexemes[0].lexeme!=="1798068008979471087"||p.raw_preserved!==true)throw Error("unchanged unsafe integer positive");
 return {schema:"heptatorch.common131.semantic-refusal-controls.v1",status:"PASS_ACTUAL_RETAINED_REPORT_MODELS_AND_ALL_TARGETED_REFUSALS",positive_complete_model_checks:positive.check_count,refusal_count:cases.length,controls:cases,unsafe_integer_positive:{raw:exact,complete_result:p},actual_original_reports_used:true,mutations_only_to_disposable_comparison_models:true,original_report_bytes_changed:false,original_SOURCE_results_changed:false,archive_or_log_GETs:0,ref_writes:0,CPython_reexecuted:false,actual_native:false,actual_Torch:false,current_native_activation_granted:false};
}
