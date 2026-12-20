function assembleDptrIndependentPeer(input,core,nested,delta,U,G){
 const checks=[],need=(v,m)=>{if(!v)throw Error("Dptr peer delivery: "+m);checks.push(m);},rows=Object.fromEntries(input.complete_sources.map(r=>[r.role,r]));
 for(const role of ["ready","roster"]){const row=input.source_delivery[role],id=U.identity(row.raw);need(id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&G(row.raw,U)===row.pin.blob_sha,"whole author "+role);}
 const ready=JSON.parse(input.source_delivery.ready.raw),roster=JSON.parse(input.source_delivery.roster.raw);
 need(ready.complete_publication_roster.blob_sha===input.source_delivery.roster.pin.blob_sha,"final author Ready links exact42 roster");
 need(roster.file_count===42&&roster.files.length===42&&new Set(roster.files.map(r=>r.path)).size===42,"42 distinct final author publication paths");
 need(ready.source_manifest.blob_sha===rows.manifest.pin.blob_sha&&ready.complete_durable_adapter.blob_sha===rows.adapter.pin.blob_sha,"latest corrected adapter and source manifest");
 need(ready.complete_Root_loader.blob_sha===rows.bootstrap.pin.blob_sha&&ready.complete_Root_runner.blob_sha===rows.runner.pin.blob_sha,"unchanged caller/runner exact bindings");
 need(ready.complete_original35_source_read_roster.blob_sha===rows.source_roster.pin.blob_sha&&ready.complete_fixed_configuration.blob_sha===rows.configuration.pin.blob_sha,"unchanged35 source and publication-plan inputs");
 const byPath=new Map(roster.files.map(row=>[row.path,row])),matched=[];
 for(const row of input.complete_sources){const publication=byPath.get(row.pin.path);if(!publication)continue;need(publication.blob_sha===row.pin.blob_sha&&publication.bytes===row.pin.bytes&&publication.sha256===row.pin.sha256,"entire final publication identity "+row.role);matched.push({role:row.role,publication});}
 const extra=byPath.get("tools/host_receivers/main3908_dptr_metadata_durable_v1/check-tool-throws.js");
 need(extra.blob_sha===rows["tool-throw-controls"].pin.blob_sha,"additional final tool-throw control complete identity");
 need(ready.actual_START===null&&ready.actual_Root_authorization===null&&ready.actual_runner_START===null&&ready.actual_metadata_receipt===null,"final package still has no actual control or receipt");
 need(ready.actual_original_log_reads===0&&ready.actual_metadata_decoder_calls===0&&ready.native_qualified===false&&ready.numeric_qualified===false,"author does not transfer SOURCE/fake results into actual qualification");
 need(core.check_count===377&&nested.check_count===38&&delta.check_count===200,"complete independent source and finite control populations");
 need(core.original_frozen_log_reads===0&&nested.actual_original_log_reads===0&&delta.scope.original_frozen_log_reads===0,"all peer stages zero actual log reads");
 need(core.actual_START_publications===0&&nested.actual_START_publications===0&&delta.scope.actual_STARTs===0,"all peer stages zero actual START");
 return {schema:"heptatorch.main3908.dptr-durable-complete-independent-peer.v1",
 status:"PASS_FINITE_SOURCE_AND_NON_NATIVE_IO_REVIEW_ONLY",
 author_final_ready:input.source_delivery.ready.pin,author_final_roster:input.source_delivery.roster.pin,
 corrected_adapter:rows.adapter.pin,complete_source_manifest:rows.manifest.pin,
 complete_delivery_checks:checks,delivery_check_count:checks.length,
 total_check_count:core.check_count+nested.check_count+delta.check_count+checks.length,
 complete_final_publication_bindings:matched,
 complete_source_interface_result:core,complete_nested_binary_result:nested,complete_tool_throw_correction_result:delta,
 original_nullish_source_failure_preserved:input.independent_original_failure,
 full_previous_review_and_eight_failure_observations:input.independent_prior_review,
 reviewed_complete_source_files:input.complete_sources.length,reviewed_complete_source_bytes:input.complete_sources.reduce((n,r)=>n+r.pin.bytes,0),
 independent_fake_scenarios:{nested_binary:2,nullish_tools:12,all_are_explicit_non_native:true},
 actual_source_originals_and_base_IO_changed:false,author_132_binary_and96_tool_controls_not_reexecuted:true,
 runtime_guards_remain_local:true,Root_source_bound_GO_and_single_attempt_custody_required:true,
 persistent_state_failure_stops_before_optional_recovery_read_in_two_extra_cases:true,
 arbitrary_nonserializable_thrown_objects_not_qualified:true,
 README_pointer_followup:"Root identified the prose example still names f223a087; a separate Root-owned README-only pointer correction to5a5f78c8 is pending. The actual source manifest/runner bindings reviewed here already use5a5f78c8.",
 actual_original_log_reads:0,actual_metadata_decoders:0,actual_START_publications:0,native_executed:false,Torch_executed:false,refs_changed:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false};
}