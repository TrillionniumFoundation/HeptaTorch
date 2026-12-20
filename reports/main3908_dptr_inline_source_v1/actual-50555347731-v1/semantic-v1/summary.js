function summarizeDptr3908ActualSourceSemanticReview(packet, completed, U) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("semantic summary: "+m);};
const id=x=>({bytes:x.bytes,sha256:x.sha256});
need(packet.schema==="heptatorch.main3908.dptr-inline.actual-source-semantic-replay-input.v1","fixed replay input");
need(completed.length===6&&packet.stages.length===6,"all six complete stages");
let total=0;
const rows=packet.stages.map((stage,index)=>{
 const row=completed[index], expected=stage.expected.whole||id(stage.expected);
 need(row.name===stage.name&&row.checks===stage.checks,"ordered complete stage and count");
 need(row.status===(stage.name==="ranges"?"PASS_COMPLETE17_ORIGINAL_SOURCE_REPORT_RANGES_ONLY":"PASS_ACTUAL_CPYTHON_SOURCE_STAGE_ONLY"),"source stage status");
 need(row.whole.bytes===expected.bytes&&row.whole.sha256===expected.sha256,"whole stage result");
 total+=row.checks;
 return {name:row.name,status:row.status,checks:row.checks,whole:row.whole,
         complete_result:stage.expected,complete_input_roles:stage.roles};
});
need(total===510479&&total===packet.expected_total_semantic_checks,"all actual semantic checks");
need(packet.complete_original_reports.length===17&&packet.complete_original_reports.reduce((n,r)=>n+r.bytes,0)===16398643,"all original reports");
return {
 schema:"heptatorch.main3908.dptr-inline.complete-actual-source-semantic-receipt.v1",
 status:"PASS_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_SEMANTICS_ONLY",
 run_id:50555347731,job_id:155993416928,attempt:1,
 head_sha:packet.source_publication,
 source:packet.source,parent:packet.parent,Owner_source:packet.Owner_source,RNG_source:packet.RNG_source,
 checks:total,complete_stage_results:rows,reviewer:packet.reviewer,
 complete_semantic_input_bindings:packet.documents,
 complete_original_reports:packet.complete_original_reports,
 complete_report_storage_roster:packet.storage_roster,
 complete_original_producer_sources:packet.producer_sources,
 complete_original_job_log:packet.official_whole_log,
 complete_reader_failure_history:packet.history,
 actual_source_scope:{
  actual_CPython_source_preflight:true,source_only:true,
  complete_original_report_count:17,complete_original_report_bytes:16398643,
  complete_original_input_custody_count:294,complete_original_input_custody_bytes:144788780,
  Python_sources_compiled_in_original_job:26,original_physical_fields:7,
  original_physical_integers:"Exact original decimal strings; never converted through Number.",
  original_transport_parts:31,original_transport_chunks:168,original_transport_encoded_characters:2434456,
  new_plaintext_storage_parts:31,maximum_new_plaintext_storage_part_bytes:900000,
  storage_parts_are_not_relabelled_transport_streams:true,
  original_producer_sidecar_indexes:3,original_producer_sidecar_parts:14,
  complete_original_report_bytes_and_ranges_independently_verified:true,
  producer_sidecar_file_bytes_independently_downloaded:false,
  original_compiler_or_linker_children:0
 },
 complete_source_relations:{
  original_functions:3908,unchanged_original_bodies:3266,changed_original_bodies:642,
  complete_model_body_edit_rows:642,complete_inline_sites:1061,existing_forwarders_unchanged:24,
  new_core_functions:0,new_objects:0,duplicate_core_definitions_added:0,
  complete_scoped_definitions_and_SSA_rows:3936,maximum_numeric_SSA_slot:1504,SSA_slot_bound:2047,
  global_exports:3919,complete_import_ABIs:6070,Owner_imports:21,
  complete_source_calls:43583,remaining_original_dptr_calls:1995,removed_dptr_call_sites:1061,
  added_instructions:10610,current_blocks:42392,current_instructions:189342,
  current_source_prediction:31671,parent_source_prediction:32732,strict_global_source_limit:32768,
  current_source_prediction_accepted:true,parent_source_prediction_accepted:true,
  historical3884_source_prediction:40265,historical3884_source_prediction_accepted:false,
  complete_source_units:64,core_units:62,support_units:2,changed_units:23,unchanged_units:41,
  packing_limits:{functions:65,instructions:3600,blocks:1000},
  whole_unchanged_original_builder_limits_retained:true,
  every_current_unit_full_identity_in_plan_partition_and_independent_report_bound:true,
  current_full_call_DAG_and_all_scoped_call_rows_verified:true,
  current_body_ABIs_and_every_edit_coordinate_and_before_after_instruction_verified:true,
  exact_parent_and_current_facts_and_model_bound:true,
  original_unit_pins_reproduced:false,
  original_unit_pins_reproduced_reason:"The original partition invocation omitted --expected-build. Original Python computes this field as bool(args.expected_build); complete current plan/partition/check-only unit bindings are independently checked.",
  parent_to_current_DFS_order:"Current full DAG is recomputed; all current topological edges and the complete fixed current order are checked. Eleven parent/current DFS positions differ.",
  full_HIA_source_or_64_unit_bodies_independently_downloaded_by_host:false,
  full_original_294_input_bodies_independently_downloaded_by_host:false,
  full_body_parent_reconstruction:"Original CPython reports complete coordinate/global inverse. Host binds the entire actual ledger to the fixed model and checks every instruction edit, ABI, original/candidate whole-body identity and source coordinate; no separate whole-HIA execution is claimed."
 },
 original_missing_reports:["prepared/failure.json"],
 original_missing_report_interpretation:"Original successful source path did not create its failure report. The complete original missing declaration is retained.",
 original_workflow_context_source_publication:null,
 actual_result_source_publication:packet.source_publication,
 actual_CPython_source_report_qualification:true,
 complete_reports_independently_received:true,
 native_executed:false,Torch_executed:false,HIA_VM_executed:false,
 archive_ZIP_received:false,compressed_source_transport_redecoded:false,
 actual_ELF_relocation_rows_received:false,actual_stack_or_performance_checked:false,
 current_native_image:null,old_image_qualification_transferred:false,
 numerical_qualification:"HOLD",native_qualification:"HOLD"
};
}
