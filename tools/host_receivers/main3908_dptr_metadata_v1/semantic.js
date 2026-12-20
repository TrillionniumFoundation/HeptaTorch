function createDptrMetadataSemanticReview(S,U,UTF8,fixed,Archive,Windows,SourceZip) {
  "use strict";
  function review(received,admission,raws) {
    const bytes=received.fileBytes,inventory=received.inventory,C=admission.contract;
    S.keys(bytes,fixed.expected_files.map(r=>r.path),"all22 complete original metadata files");
    const values=Object.create(null),identities=Object.create(null),stats=[];
    for(const row of inventory.files) {
      S.whole(bytes[row.path],row.complete_identity,"unchanged complete original before semantic use "+row.path);
      identities[row.path]=row.complete_identity;
      if(fixed.expected_json_paths.includes(row.path)) {
        const raw=UTF8.decode(bytes[row.path]),parsed=S.parse(raw,"entire original "+row.path);
        values[row.path]=parsed.value;stats.push({path:row.path,identity:row.complete_identity,complete_parse_stats:parsed.stats});
      }else S.need(row.path==="original-original-inline.stdout"||row.path==="original-original-inline.stderr","only the two original binary streams bypass JSON");
    }
    S.need(stats.length===20,"all20 JSON originals losslessly parsed; both binary originals remain bytes");
    const sourceProof=SourceZip.sources(values,bytes,admission,raws);
    const metadataValues=Object.create(null),metadataIDs=Object.create(null);
    let selectedBytes=0;
    for(const[name,cap]of Object.entries(C.metadata_members)) {
      const file="original-"+name.replaceAll("/","__"),pin=identities[file];
      S.fact(pin,cap,"fixed original metadata member "+name);
      selectedBytes+=pin.bytes;metadataIDs[name]=pin;
      if(name.endsWith(".json"))metadataValues[name]=values[file];
      else S.need(bytes[file].length===0,"whole original binary empty stream "+name);
    }
    S.need(selectedBytes===3023783&&selectedBytes<=67108864,"all eight original metadata bytes and fixed total");
    const archived=metadataValues["complete-archive.json"],plan=metadataValues["complete-export-plan.json"];
    const archive=Archive.review(archived,plan,C);
    const windows=Windows.review(metadataValues,metadataIDs,archive,admission);
    const originalSourceInputs=Archive.sourceInputs(archived,metadataValues["complete-window-collection.json"],admission,raws);
    const zip=SourceZip.zip(values["complete-ZIP-readback.json"],windows.known,C);
    const result=values["result.json"],final=result.complete_original_ZIP_final_readback;
    S.keys(final,["identity","physical","complete_EOF"],"whole final original ZIP readback");
    S.same(final.identity,C.zip,"final full original ZIP identity");
    S.physical(final.physical,C.zip.bytes,"final unchanged original ZIP physical",true);
    S.need(final.complete_EOF===true,"producer complete original ZIP final EOF");
    const expected={
      schema:"heptatorch.main3908.dptr-inline.original48.complete-report-metadata-receipt.v1",
      status:"PASS_COMPLETE_ORIGINAL_ZIP_AND_REPORT_METADATA_ONLY",
      original_run:C.original,complete_ZIP:C.zip,
      complete_original_window_metadata:windows.expectedSummary,
      original_application_prefix:archive.summary.original_application_prefix,
      application_manifest_groups:archive.summary.application_manifest_groups,
      original_TAR_payload_bytes_declared:archive.summary.original_TAR_payload_bytes_declared,
      application_manifest_count:archive.summary.application_manifest_count,
      actual_application_case_files_received:false,
      complete_original_archive_manifest:metadataIDs["complete-archive.json"],
      complete_original_export_plan:metadataIDs["complete-export-plan.json"],
      complete_original_archive:C.original_gzip,archive_roster_files:4616,
      proposed_report_files:archive.summary.proposed_report_files,
      proposed_report_parts:archive.summary.proposed_report_parts,
      proposed_report_raw_bytes:archive.summary.proposed_report_raw_bytes,
      proposed_report_encoded_characters_without_plan:archive.summary.proposed_report_encoded_characters_without_plan,
      complete_original_ZIP_final_readback:final,original_failure_reclassified:false,
      actual_TAR_payload_reports_received:false,actual_ELF_stack_or_behavior_recomputed:false,
      archived_code_executed:false,native_reexecuted:false,Torch_reexecuted:false,
      full_original_qualification:false,complete_selected_file_count:8,
      complete_selected_bytes:selectedBytes,runtime_qualified:false
    };
    S.same(result,expected,"every complete original result field independently reconstructed");
    S.same(fixed.expected_ordinary_records[1].value,{status:result.status,files:8,bytes:selectedBytes,original_failure_reclassified:false,native_reexecuted:false,runtime_qualified:false},"actual complete metadata producer stdout joined to full original result");
    return {
      schema:"heptatorch.main3908.dptr-inline.complete-metadata-host-semantic.v1",
      status:"PASS_COMPLETE22_ORIGINAL_METADATA_AND4616_MEMBER_ROSTER_ONLY",
      metadata_run:fixed.metadata_run,
      original_native_run:C.original,
      complete_current_source_custody:sourceProof,
      original_archive_and_window_source_metadata:originalSourceInputs,
      complete_original_metadata_members:Object.entries(metadataIDs).map(([name,identity])=>({name,identity})),
      complete_original_metadata_bytes:selectedBytes,
      complete_original_result_identity:identities["result.json"],
      complete_original_result:result,
      complete_archive_manifest_identity:metadataIDs["complete-archive.json"],
      complete_original_native_plan_identity:metadataIDs["complete-export-plan.json"],
      complete_original_archive_and_plan_summary:archive.summary,
      complete_original_window_metadata:windows.complete_window_metadata,
      complete_original_ZIP_metadata:zip,
      complete_JSON_parse_statistics:stats,
      complete_unsafe_integer_tokens_preserved:stats.reduce((n,r)=>n+r.complete_parse_stats.exact_unsafe_integer_tokens,0),
      original_inline_outcome:"FAIL",
      original_global_encoded_characters:7376856,
      original_global_encoded_cap:4194304,
      original_global_refusal_preserved:true,
      original_failure_reclassified:false,
      host_received_all22_original_metadata_files:true,
      host_received_native_report_payloads:false,
      host_received_application_case_payloads:false,
      host_received_original_ZIP_or_TAR_bytes:false,
      ELF_or_stack_or_behavior_recomputed:false,
      source_image_qualified:false,
      native_qualified:false,
      full_original_qualification:false,
      qualification:"HOLD_NATIVE_AND_APPLICATION_PAYLOADS_NOT_RECEIVED",
      source_only_stage_claimed_actual:false,
      native_or_Torch_executed:false,
      checks:S.snapshot()
    };
  }
  return Object.freeze({review});
}
