function verifyOriginal123CompleteSourceReports(H, A) {
 const checks=[], need=(name,ok,details={})=>{if(!ok)throw Error(name);checks.push({name,status:"PASS",details});};
 const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
 const same=(a,b)=>stable(a)===stable(b);
 const idEqual=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const M=A.main.object,T=A.tracked.object,I=A.logical_input.object,J=A.tracked_input.object,B=A.boundary.object,G=A.main_gate.object,Q=A.tracked_gate.object;
 need("main-whole-original-identity",idEqual(H.identity(A.main.raw),A.main.identity));
 need("tracked-whole-original-identity",idEqual(H.identity(A.tracked.raw),A.tracked.identity));
 need("logical-input-whole-original-binding",idEqual(H.identity(A.logical_input.raw),M.complete_input_identity)&&idEqual(M.complete_input_identity,A.logical_input.pin));
 need("tracked-input-whole-original-binding",idEqual(H.identity(A.tracked_input.raw),T.source_input)&&same(T.source_input,A.tracked_input.pin));
 need("complete-main-source-pass",M.schema==="heptatorch.public-logical-reductions.tracked-owner-source-report.v1"&&M.status==="PASS_ACTUAL_CPYTHON_LOGICAL_TRACKED_OWNER_SOURCE_ONLY"&&M.primary_present===false&&M.complete_cleanup_errors.length===0);
 need("all322-method-names-order",M.method_control_count===322&&M.method_controls.length===322&&same(M.method_controls.map(r=>r.name),I.method_source_control_names)&&new Set(M.method_controls.map(r=>r.name)).size===322);
 need("method-populations",M.retained_predicate_method_controls===150&&M.logical_method_controls===172&&M.any_method_controls===86&&M.all_method_controls===86);
 need("all18-composition-names-order",M.composition_control_count===18&&M.composition_controls.length===18&&same(M.composition_controls.map(r=>r.name),I.composition_source_control_names)&&M.composition_positive_controls===4&&M.composition_rejection_controls===14);
 const boundaryNames=["original-frontend-tuple-producer-rejected-by-unchanged-writer","explicit-details-boundary-preserves-producer-and-complete-readback","actual-record-control-normalizes-only-report-details","non-string-object-keys-refused","non-JSON-values-refused","nonfinite-report-values-refused","cyclic-report-values-refused"];
 need("all-seven-complete-JSON-boundary-controls",M.report_json_boundary_control_count===7&&M.report_json_boundary_controls.length===7&&same(M.report_json_boundary_controls.map(r=>r.name),boundaryNames)&&same(I.report_json_boundary_control_names,boundaryNames)&&M.report_json_boundary_controls.every(r=>r.status==="PASS"));
 need("entire-boundary-report-exact-join",idEqual(H.identity(A.boundary.raw),M.report_json_boundary_report.identity)&&same(B.controls,M.report_json_boundary_controls)&&B.control_count===7&&B.original_writer_unchanged===true&&B.schema==="heptatorch.logical-tracked.report-json-boundary-controls.v1"&&B.status==="PASS_ORIGINAL_PRODUCER_STRICT_REPORT_BOUNDARY_SOURCE_CONTROLS");
 for(const key of ["source_only","actual_CPython","actual_file_IO"])need("boundary-required-"+key,B[key]===true);
 for(const key of ["actual_native","actual_Torch","native_qualification_granted"])need("boundary-no-native-"+key,B[key]===false);
 let methodTuples=0,allTuples=0;
 for(const [index,row]of [...M.method_controls,...M.composition_controls].entries()){
  const bd=row.report_json_boundary;
  need("action-"+index+"-"+row.name,row.status==="PASS"&&bd.schema==="heptatorch.source-report-json-details.v1"&&bd.producer_value_mutated===false&&bd.only_exact_builtin_tuples_converted===true&&same(JSON.parse(JSON.stringify(row.details)),row.details));
  for(const [ordinal,c]of bd.tuple_fields.entries()){
   need("tuple-receipt-"+index+"-"+ordinal,same(Object.keys(c).sort(),["json_type","length","path","source_type"])&&Array.isArray(c.path)&&c.path.every(p=>typeof p==="string"||Number.isInteger(p))&&c.source_type==="tuple"&&c.json_type==="array"&&Number.isInteger(c.length)&&c.length>=0);
   let value=row.details;for(const p of c.path){need("tuple-path-"+index+"-"+ordinal+"-"+String(p),value!==null&&typeof value==="object"&&Object.prototype.hasOwnProperty.call(value,p));value=value[p];}
   need("tuple-result-array-"+index+"-"+ordinal,Array.isArray(value)&&value.length===c.length);
   allTuples++;if(index<M.method_controls.length)methodTuples++;
  }
 }
 need("all684-original-method-tuples",methodTuples===684&&M.method_report_tuple_field_count===684);
 const pins=new Map(I.files.map(p=>[p.path,p]));
 need("complete679-fixed-source-population",pins.size===679&&I.files.length===679&&M.complete_source_input_count===679&&Object.keys(M.complete_fixed_inputs_before).length===679&&same(M.complete_fixed_inputs_before,M.complete_fixed_inputs_after));
 for(const [abs,r]of Object.entries(M.complete_fixed_inputs_before)){
  need("fixed-source-"+r.pin.path,same(r.pin,pins.get(r.pin.path))&&abs==="/home/runner/work/HeptaTorch/HeptaTorch/"+r.pin.path&&r.fact.path===abs&&idEqual(r.fact.identity,r.pin)&&r.fact.physical.st_size===r.pin.bytes&&r.fact.physical.st_nlink===1&&(r.fact.physical.st_mode&61440)===32768);
 }
 need("all270-Python-inputs-compiled",M.complete_Python_source_count===270&&I.complete_fixed_Python_file_count===270&&same(M.complete_compiled_inputs,I.files.filter(p=>p.path.endsWith(".py")))&&M.complete_compiled_inputs.length===270);
 need("twelve-original-custody-regions",M.complete_retained_custody.complete_preserved_region_count===12&&M.complete_retained_custody.complete_preserved_regions.length===12&&M.complete_retained_custody.duplicate_JSON_keys_rejected===true&&M.complete_retained_custody.exact_whole_EOF_physical_stability_and_rechecks_preserved===true);
 need("three-complete-package-imports",M.packages.length===3&&M.whole_package_import_controls===3&&same(M.packages.map(p=>Object.keys(p.complete_copy_facts).length),[26,27,30]));
 for(const [i,p]of M.packages.entries()){need("package-cleanup-"+i,p.complete_namespace_cleanup===true&&p.sys_path_restored===true);if(i<2)need("parent-package-constructor-scope-"+i,p.actual_Tensor_constructor_called===false&&p.original_Runtime_constructor_called===false&&p.manual_package_exports_assigned===false);else need("current-complete-HELD-constructor-scope",p.actual_Runtime_instance_constructed===false&&p.actual_complete_constructor_body_entered===true&&p.actual_native_Owner_constructed===false&&p.original_constructor_tail_entered===false&&p.complete_file_count===30);}
 const C=M.complete_current_source_relations;
 need("complete-logical-source-relations",C.unchanged_complete_runtime_declarations===213&&C.complete_unit_count===64&&C.complete_unit_rows.length===64&&C.unchanged_non_owner_unit_count===63&&C.current_constructor_and_qualifier_are_HELD===true&&C.original_trial_and_byte_equality_unchanged===true);
 for(const r of C.complete_unit_rows)need("logical-source-unit-"+r.name,r.name==="owners"?r.whole_equal===false&&!idEqual(r.before,r.after):r.whole_equal===true&&same(r.before,r.after));
 need("two-real-file-controls-and-two-original-emitter-controls",M.real_file_source_controls===2&&M.real_file_controls.length===2&&M.real_file_controls.every(r=>r.status==="PASS")&&M.original_bounded_emitter_controls===2&&M.complete_emitter_control_report.value.passed_controls===2);
 need("entire-original-emitter-report-join",idEqual(H.identity(A.emitter.raw),M.complete_emitter_control_report.fact.identity)&&same(A.emitter.object,M.complete_emitter_control_report.value));
 need("complete-tracked-source-pass",T.schema==="heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1"&&T.status==="PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"&&T.primary_present===false&&T.complete_retention_errors.length===0);
 const controls=T.complete_classifier_source_controls;
 need("all277-tracked-classifier-control-names",controls.length===277&&T.source_classifier_control_count===277&&J.source_contract.source_classifier_controls===277&&new Set(controls.map(r=>r.name)).size===277);
 let preserve=0,commit=0;
 for(const r of controls){
  need("tracked-classifier-"+r.name,r.status==="PASS"&&r.helper_replies_are_explicit_fixtures===true&&r.native_Owner_observed===false&&r.HIA_compiler_executed===false&&r.native_executed===false&&r.Torch_executed===false&&Number.isInteger(r.steps)&&r.steps>0);
  if(r.selected==="preserve"){preserve++;need("tracked-preserve-entire-byte-equality-"+r.name,idEqual(r.original_fixture,r.trial_fixture));}else{need("tracked-fallback-selection-"+r.name,r.selected==="commit");commit++;}
 }
 need("exact97-preserve180-commit-populations",preserve===97&&commit===180&&T.source_classifier_positive_count===97&&T.source_classifier_fallback_count===180);
 for(const [field,count,size]of [["complete_predecessor_classifier_source_controls","predecessor_source_classifier_control_count",76],["complete_f64_predecessor_classifier_source_controls","f64_predecessor_source_classifier_control_count",106],["complete_floating_predecessor_classifier_source_controls","floating_predecessor_source_classifier_control_count",193]]){
  need("entire-parent-population-"+field,T[field].length===size&&T[count]===size&&new Set(T[field].map(r=>r.name)).size===size);
  for(const r of T[field])need("parent-"+field+"-"+r.name,r.status==="PASS"&&r.native_executed===false&&r.Torch_executed===false);
 }
 need("all375-parent-controls-replayed",T.actual_parent_all375_control_rows_replayed===true);
 need("all-original-source-structure",T.portable_rejection_control_count===14&&T.complete_portable_rejections.length===14&&T.original_plan_pin_boundary_control_count===10&&T.complete_original_plan_pin_boundary_controls.length===10&&T.complete_unit_routes.length===64&&T.unchanged_units===63&&T.complete_defined_functions===4047&&T.complete_exported_functions===4030&&T.explicit_domain_migration_count===13&&T.complete_explicit_domain_migrations.length===13&&T.floating_parent_domain_migration_count===6&&T.complete_floating_parent_domain_migrations.length===6);
 need("reported-typed-source-call-census",T.global_source_counts.all_calls===45478&&T.global_source_counts.external_calls===31889&&T.global_source_counts.strict_limit===32768&&T.global_source_counts.actual_ELF_rows_received===false);
 for(const r of T.complete_unit_routes)need("tracked-source-unit-"+r.name,r.name==="owners"?r.whole_equal===false&&!idEqual(r.before,r.after):r.whole_equal===true&&idEqual(r.before,r.after));
 const X=T.complete_tracked_metadata_semantic_context,S=X.complete_tracked_recipe_selection_controls;
 need("entire-tracked-semantics-context",X.complete_HIA_providers.length===17&&X.complete_unchanged_Owner_blocks.length===20&&X.complete_current_public_methods.length===2&&X.original_recipes===49&&X.original_cases===147&&X.complete_tracked_prefix_recipes.length===8&&X.complete_tracked_recipes.length===3&&X.retained_any_all_refusal_names.length===6);
 need("all-three-complete-exact-recipe-selector-controls",S.length===3&&X.tracked_recipe_selection_control_count===3&&same(S.map(r=>r.name),["actual-eight-prefix-and-three-exact-invalid-recipes","original-broad-prefix-mismatch-reproduced","changed-valid-prefix-name-refused"])&&S.every(r=>r.status==="PASS")&&X.actual_metadata_or_logical_call===false&&X.whole_call_refusal_qualification===false);
 const expectedTracked=new Map(J.files.map(p=>[p.path,p]));
 need("complete144-tracked-inputs",expectedTracked.size===144&&T.complete_source_input_count===144&&T.complete_source_inputs.length===144&&new Set(T.complete_source_inputs.map(r=>r.pin.path)).size===144);
 for(const r of T.complete_source_inputs)need("tracked-input-"+r.pin.path,same(r.pin,expectedTracked.get(r.pin.path))&&r.physical.st_size===r.pin.bytes);
 need("all23-tracked-Python-inputs",T.compiled_python_input_count===23&&T.compiled_python_inputs.length===23&&same(T.compiled_python_inputs,J.files.filter(p=>p.path.endsWith(".py"))));
 for(const k of ["actual_CPython","actual_HIA_source_control_flow_interpreted","original_Bool_I64_value98_domain_unchanged","original_trial_execution_and_complete_byte_equality_unchanged","legitimate_refresh_changes_may_still_change_Owner"])need("tracked-required-"+k,T[k]===true);
 for(const k of ["actual_HIA_compiler","actual_native","actual_Torch","full_PyTorch_qualification","native_qualification_granted","public_whole_call_refusal_qualification"])need("tracked-forbidden-"+k,T[k]===false);
 for(const k of ["source_only","actual_CPython","actual_file_IO","actual_HIA_source_control_flow_interpreted","current_constructor_and_qualifier_are_HELD","actual_complete_constructor_body_entered","complete_source_namespace_cleanup"])need("logical-required-"+k,M[k]===true);
 for(const k of ["actual_native","actual_Torch","actual_HIA_compiler","actual_Runtime_instance_constructed","actual_Tensor_constructor_called","actual_native_Owner_constructed","native_qualification_granted","public_whole_call_refusal_Owner_equality_qualified","full_PyTorch_qualification","old_image_qualification_transferred","registry_or_VERIFIERS_modified","current_F64_only_pipeline_modified"])need("logical-forbidden-"+k,M[k]===false);
 need("explicit-missing-native-build-and-admission",M.required_common_build_fixture===null&&M.required_actual_native_admission===null);
 const summary={status:T.status,current_classifier_controls:277,current_preserve_controls:97,current_commit_controls:180,original_parent_classifier_controls:[76,106,193],original_parent_control_rows:375,portable_rejections:14,plan_pin_controls:10,complete_units:64,unchanged_non_owner_units:63,complete_definitions:4047,complete_exports:4030,current_domain_migrations:13,prior_domain_migrations:6,semantic_provider_functions:17,unchanged_Owner_blocks:20,preserved_public_methods:2,original_recipes:49,original_cases:147,tracked_prefix_recipes:8,selected_refusal_recipes:3,selector_controls:3,complete_tracked_source_inputs:144,complete_tracked_Python_inputs:23,actual_HIA_source_control_flow_interpreted:true,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,public_whole_call_refusal_qualification:false,legitimate_refresh_changes_may_still_change_Owner:true};
 need("entire-recomputed-tracked-summary-equals-main-and-original-gate",same(summary,M.fresh_tracked_owner_source.complete_summary)&&same(summary,Q));
 const originalMainIndex=A.indexes.find(r=>idEqual(r.fact.identity,A.main.identity)),originalTrackedIndex=A.indexes.find(r=>idEqual(r.fact.identity,A.tracked.identity));
 need("original-main-gate-and-INDEX-physical-receipts",!!originalMainIndex&&same(G.complete_report,originalMainIndex.fact)&&idEqual(G.complete_report.identity,A.main.identity));
 need("original-tracked-INDEX-and-main-physical-receipts",!!originalTrackedIndex&&same(M.fresh_tracked_owner_source.complete_report,originalTrackedIndex.fact)&&idEqual(originalTrackedIndex.fact.identity,A.tracked.identity));
 need("original-main-gate-complete-boundary-receipt",same(G.report_json_boundary_report,M.report_json_boundary_report));
 const E=A.source_path_binding,V=A.original_source_validator;
 need("exact-original-source-commit-and-tree",E && E.repository==="TrillionniumFoundation/HeptaTorch" &&
      E.commit===E.resolved_commit && E.commit==="3223a65c25a477a7e7369b398bdb614fba6d974b" &&
      E.tree===E.resolved_tree && E.tree==="841fefa62a3d9ee6d320b336562fbe47ecdd7562");
 need("exact-logical-fixture-checkout-path",
      A.logical_input.pin.path==="continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json");
 need("exact-tracked-input-checkout-path",
      A.tracked_input.pin.path==="continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json");
 need("exact-original-validator-checkout-path",V &&
      V.pin.path==="continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py" &&
      idEqual(H.identity(V.raw),V.pin));
 const wantedRoles={logical_input:A.logical_input.pin,tracked_input:A.tracked_input.pin,
                    original_source_validator:V.pin};
 for(const [role,pin] of Object.entries(wantedRoles)){
  const row=E.entries.find(r=>r.role===role);
  need("whole-original-checkout-tree-entry-"+role,E.entries.length===3 &&
       new Set(E.entries.map(r=>r.role)).size===3 && row && same(row.pin,pin) &&
       row.tree_entry.path===pin.path.split("/").pop() && row.tree_entry.type==="blob" &&
       row.tree_entry.mode==="100644" && row.tree_entry.sha===pin.blob_sha &&
       idEqual(row.complete_body_identity,pin));
 }
 need("original-producer-requires-the-exact-logical-fixture-path",
      V.raw.includes('PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/"') &&
      V.raw.includes('need(input_path == root / (PREFIX + "fixture-input.json"), "one current source fixture path")'));
 return {schema:"heptatorch.original123.checkout-bound-semantic-review.v1",status:"PASS_WHOLE_ORIGINAL123_SOURCE_REPORTS_AND_EXACT_CHECKOUT_PATH_BINDING",source_checkout_path_binding:E,check_count:checks.length,checks,source_populations:{methods:322,retained_predicates:150,logical:172,any:86,all:86,composition:18,composition_positive:4,composition_rejected:14,JSON_boundary:7,method_tuple_fields:methodTuples,all_tuple_fields:allTuples,logical_inputs:679,logical_Python:270,tracked_current:277,tracked_preserve:97,tracked_fallback:180,tracked_parent:375,tracked_inputs:144,tracked_Python:23,complete_units:64,definitions:4047,exports:4030},recomputed_complete_tracked_summary:summary,complete_original_report_bytes:4162100,physical_receipts_compared_as_reported_not_restatted:true,hosted_JS_executed:true,CPython_reexecuted_by_root:false,native_reexecuted_by_root:false,original_gates_unchanged:true,native_qualification_granted:false,full_PyTorch_qualification:false};
}
async function bindOriginal123SourceCheckout(H, IO, Git, Inputs) {
 const expected = {
  repository:"TrillionniumFoundation/HeptaTorch",
  commit:"3223a65c25a477a7e7369b398bdb614fba6d974b",
  tree:"841fefa62a3d9ee6d320b336562fbe47ecdd7562"
 };
 const paths = {
  logical_input:"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json",
  tracked_input:"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json",
  original_source_validator:"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py"
 };
 function require(ok,label){if(!ok)throw Error("original123 checkout binding: "+label);}
 require(Inputs.schema==="heptatorch.original123.checkout-bound-source-semantic-review-inputs.v1",
         "exact corrected review input schema");
 require(Inputs.source_checkout && JSON.stringify(Object.keys(Inputs.source_checkout).sort())===
         JSON.stringify(["commit","repository","tree"]), "exact original checkout declaration fields");
 for(const key of Object.keys(expected))
  require(Inputs.source_checkout[key]===expected[key], "fixed original checkout "+key);
 for(const [role,path] of Object.entries(paths)){
  const pin=Inputs[role];
  require(pin && JSON.stringify(Object.keys(pin).sort())===
          JSON.stringify(["blob_sha","bytes","path","sha256"]), "exact four-field source pin "+role);
  require(pin.path===path, "fixed original source path "+role);
 }
 require(Git && typeof Git.getJSON==="function" && typeof Git.readPath==="function",
         "complete verified immutable Git tree reader required");
 const commit=await Git.getJSON("/git/commits/"+expected.commit);
 require(commit.sha===expected.commit && commit.tree && commit.tree.sha===expected.tree,
         "actual original commit and fixed tree");
 const entries=[], bodies={};
 for(const [role,path] of Object.entries(paths)){
  const pin=Inputs[role],entry=await Git.readPath(expected.tree,path);
  require(entry && entry.path===path.split("/").pop() && entry.type==="blob" &&
          entry.mode==="100644" && entry.sha===pin.blob_sha, "whole immutable source tree entry "+role);
  const raw=await IO.read(pin),got=H.identity(raw);
  require(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),
          "whole checkout-bound source body "+role);
  entries.push({role,pin,tree_entry:entry,complete_body_identity:got});
  bodies[role]={pin,raw};
 }
 return {evidence:{schema:"heptatorch.original123.exact-original-checkout-path-binding.v1",
  repository:expected.repository,commit:expected.commit,tree:expected.tree,
  resolved_commit:commit.sha,resolved_tree:commit.tree.sha,entries,
  Git_reader_contract:"readPath verifies complete immutable Git tree objects before returning each entry",
  original_report_bytes_changed:false,original_SOURCE_gate_changed:false,
  original_CI_physical_receipts_restatted:false},bodies};
}

async function reproduceOriginal123CompleteSourceReports(H, IO, Parse, Decode, Inputs, Git) {
 const equal=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const bound=await bindOriginal123SourceCheckout(H,IO,Git,Inputs);
 const reportsManifest=JSON.parse(await IO.read(Inputs.complete_original_reports));
 const original={};for(const r of reportsManifest.reports){
  let raw="",offset=0;for(let i=0;i<r.parts.length;i++){const p=r.parts[i];if(p.ordinal!==i||p.offset!==offset)throw Error("exact original part order");const body=await IO.read(p.pin);raw+=body;offset+=p.pin.bytes;}
  if(!equal(H.identity(raw),r.identity)||offset!==r.identity.bytes)throw Error("complete original report identity");
  original[r.role]={raw,identity:r.identity,object:Parse(raw).value};
 }
 const logicalRaw=await IO.read(Inputs.logical_input),trackedRaw=await IO.read(Inputs.tracked_input);
 const terminal=await IO.read(Inputs.original_terminal),D=Decode(terminal,"OWNED_LEAF");
 const small=role=>{const r=D.rows.find(x=>x.role===role);if(!r)throw Error("complete original small role "+role);return{raw:r.raw,identity:r.identity,object:Parse(r.raw).value};};
 const marker="OWNED_LEAF-INDEX_ONLY ";
 const indexes=terminal.split("\n").filter(l=>l.includes(marker)).map(l=>Parse(l.slice(l.indexOf(marker)+marker.length)).value);
 return verifyOriginal123CompleteSourceReports(H,{
  main:original.main,tracked:original.tracked,
  source_path_binding:bound.evidence,original_source_validator:bound.bodies.original_source_validator,
  logical_input:{pin:Inputs.logical_input,raw:logicalRaw,object:Parse(logicalRaw).value},
  tracked_input:{pin:Inputs.tracked_input,raw:trackedRaw,object:Parse(trackedRaw).value},
  boundary:small("logical-tracked-report-json-boundary-controls"),
  main_gate:small("logical-tracked-source-gate"),tracked_gate:small("same-job-tracked-source-gate"),
  emitter:small("logical-tracked-original-emitter-controls"),indexes
 });
}
