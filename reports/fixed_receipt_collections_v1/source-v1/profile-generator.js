function deriveFixedReceiptHostProfile(input,U){
 "use strict";
 const checks=[],need=(x,label)=>{if(!x)throw Error(label);checks.push({label,pass:true});};
 const normalized=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(normalized):Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalized(x[k])])):x;
 const same=(a,b)=>JSON.stringify(normalized(a))===JSON.stringify(normalized(b));
 need(["window2","bool0"].includes(input.profile_id),"only two explicitly fixed source profiles");
 for(const [name,item]of Object.entries(input.complete_sources))need(typeof item.raw==="string"&&same(U.identity(item.raw),{bytes:item.bytes,sha256:item.sha256}),"complete fixed source "+name);
 const read=name=>input.complete_sources[name].raw;
 const C=JSON.parse(read("relay-contract.json")),B=JSON.parse(read("original-body-contract.json")),L=JSON.parse(read("source-lock.json")),W=C.windows[0],isBool=input.profile_id==="bool0";
 const S=isBool?"heptatorch.bool25-window0-receipt-zip-relay":"heptatorch.saved6-window2-receipt-zip-relay",prefix="window-"+W.index+"/";
 need(C.schema===S+".contract.v1"&&C.windows.length===1&&W.index===(isBool?0:2),"exact fixed profile schema/window");
 need(L.schema===S+".source-lock.v1"&&same(L.files["relay.py"],U.identity(read("relay.py")))&&same(L.files["relay-contract.json"],U.identity(read("relay-contract.json"))),"whole current writer/contract locked");
 for(const [name,row]of Object.entries(input.complete_sources))if(name in L.files)need(same(L.files[name],{bytes:row.bytes,sha256:row.sha256}),"fixed source lock "+name);
 need(read("relay.py").includes('SCHEMA = "'+S+'"'),"whole producer exact namespace");
 need(C.repository==="TrillionniumFoundation/HeptaTorch"&&C.receipt_attempt===1&&same(B.limits,C.original_body_limits),"same original source namespace/budgets");
 let exportNames,zipNames,known={},oldWindow,selection=null,basis=null,failedDiagnostic=null;
 if(isBool){
  basis=JSON.parse(read("original-failed-export-inventory.json"));failedDiagnostic=JSON.parse(read("original-transport-bound-diagnostic.json"));
  need(same(U.identity(read("original-failed-export-inventory.json")),C.original_failed_global_inventory)&&same(U.identity(read("original-transport-bound-diagnostic.json")),C.original_failed_global_diagnostic),"entire prior failed inventory/diagnostic");
  need(basis.files.length===206&&basis.file_count===206&&basis.selected_original_members.length===187,"complete original Bool file population");
  exportNames=basis.files.map((r,i)=>{need(r.ordinal===i,"original Bool ordinal "+i);return r.path;});
  need(same(exportNames.slice(0,19),C.expected_original_metadata)&&same(exportNames.slice(19),basis.selected_original_members.map(x=>"selected/"+x)),"all19 current plus187 original paths");
  for(const r of basis.files.slice(19)){known[r.path]=r.identity;need(r.path.startsWith("selected/")&&Number.isSafeInteger(r.identity.bytes)&&/^[0-9a-f]{64}$/.test(r.identity.sha256),"complete original Bool selected pin "+r.ordinal);}
  known["complete-original-manifest.json"]=B.manifest;known["original-checksums.json"]=B.checksums;
  oldWindow=B.two_window_export.windows[0];
  need(same(oldWindow,{index:0,start:0,end:188})&&same(W.original_selection,oldWindow),"original188-file export window");
  need(failedDiagnostic.total_encoded_characters===41244248&&failedDiagnostic.complete_bounds.encoded_characters===false&&failedDiagnostic.complete_bounds.total_export_bytes===true&&same(failedDiagnostic.failed_bounds,["encoded_characters"]),"original global encoded failure retained");
  zipNames=[...exportNames,"export-inventory.json","result.json","workflow-context.json"];
 }else{
  selection=JSON.parse(read("original-selected-files.json"));need(same(U.identity(read("original-selected-files.json")),B.fixed_actual_selection)&&same(B.fixed_actual_selection,C.original_body_source.selection),"whole fixed original selection");
  need(selection.chosen_files.length===4861&&selection.chosen_file_count===4861&&same(selection.failed_bounds,["original_member_bytes","selected_file_count"]),"original4861 global refusal remains");
  const rows=selection.chosen_files.slice(4096,4861);
  need(rows.length===765&&rows.reduce((s,r)=>s+r.identity.bytes,0)===218788371,"all765 original selected bodies");
  exportNames=[...C.expected_original_metadata,...rows.map(r=>"selected/"+r.path)];
  for(const [i,r]of rows.entries()){need(Number.isSafeInteger(r.identity.bytes)&&/^[0-9a-f]{64}$/.test(r.identity.sha256),"complete original Saved6 selected pin "+i);known["selected/"+r.path]=r.identity;}
  known["complete-original-manifest.json"]=B.manifest;known["original-checksums.json"]=B.checksums;known["complete-selection-diagnostic.json"]=B.fixed_actual_selection;
  oldWindow=B.complete_body_windows[2];need(same(Object.fromEntries(Object.keys(W.original_selection).map(k=>[k,oldWindow[k]])),W.original_selection),"exact original failed window coordinates");
  zipNames=[...exportNames,"body-export-inventory.json","body-export-inventory-root.json","result.json"];
 }
 need(new Set(zipNames).size===zipNames.length&&zipNames.length===(isBool?209:789),"entire unique exact ZIP member population");
 need(Object.keys(known).length===(isBool?189:768),"all preknown original whole identities");
 for(const [name,p]of Object.entries(known))need(p.bytes<=67108864||same(C.fixed_receipt_member_exceptions[name],p)&&same(C.fixed_receipt_member_exceptions_manifest,B.manifest),"exact original oversized exception "+name);
 const count=Math.ceil(W.zip.bytes/675000),partRows=Array.from({length:count},(_,i)=>({index:i,start:i*675000,end:Math.min(W.zip.bytes,(i+1)*675000),payload:prefix+"zip-part-"+String(i).padStart(4,"0")+".b64"}));
 need(count===(isBool?46:52),"entire original rawZIP part population");
 for(const p of partRows)p.base64_bytes=4*Math.ceil((p.end-p.start)/3);
 need(partRows.reduce((s,p)=>s+p.base64_bytes,0)===(isBool?40880140:45945296),"whole rawZIP canonical base64 exact extent");
 const refs={structure:prefix+"complete-ZIP-structure.json"};
 if(isBool)for(const name of ["original-window-inventory.json","original-result.json","original-workflow-context.json","original-failed-global-inventory.json","original-failed-global-diagnostic.json"])refs[name]=prefix+name;
 else for(const name of ["original-inventory.json","original-inventory-root.json","original-result.json"])refs[name]=prefix+name;
 refs[isBool?"inventory-proof":"failure-diagnostic"]=prefix+(isBool?"complete-receipt-inventory-proof.json":"raw-and-encoded-failure-diagnostic.json");
 const metadataNames=Object.values(refs).concat(["relay-metadata/source-admission.json","relay-metadata/complete-official-custody.json"],...["before","after"].map(p=>["run","jobs","artifacts"].map(n=>"relay-metadata/official/"+p+"/"+n+".json")));
 const partitions=C.transport_partitions.map((s,i)=>{
  const p=partRows.slice(s.first_raw_zip_part,s.end_raw_zip_part);
  need(s.index===i&&p.length===(isBool?23:26)&&p[0].start===s.raw_start&&p[p.length-1].end===s.raw_end&&p.reduce((v,r)=>v+r.base64_bytes,0)===s.base64_zip_characters,"exact complete partition "+i);
  return{spec:s,payload_names:(i===0?metadataNames:[]).concat(p.map(r=>r.payload)),raw_part_ordinals:p.map(r=>r.index)};
 });
 need(new Set(partitions.flatMap(p=>p.payload_names)).size===metadataNames.length+partRows.length,"every metadata and rawZIP payload exactly once");
 const noExecution={native_executed:false,Torch_executed:false,compiler_executed:false,archived_code_executed:false,actual_Owner_memory_observed:false,refs_written:false,commits_created:false,workflow_dispatched:false};
 const common={repository:C.repository,receipt_run:C.receipt_run,receipt_head:C.receipt_head,receipt_attempt:1};
 const partitionConst={schema:S+".complete-partition-index.v1",status:"PASS_ONE_COMPLETE_BOUNDED_TRANSPORT_PARTITION_ONLY",...common,original_source_publication:C.receipt_source_publication,complete_transport_partition_specs:C.transport_partitions,raw_zip_part_bytes:675000,maximum_base64_part_characters:900000,maximum_total_payload_text_bytes:33554432,budget_scope:"This independent transport counts all its payload text and its own full index. Transport1 also counts the final collection index. The two transports are not an original global32MiB PASS.",all_this_partition_payload_blobs_created_and_whole_remote_readback:true,whole_original_ZIP_parts_received_by_this_partition:false,complete_original_inventory_and_diagnostic_payload_partition:0,original_part_log_streams_received:false,all_original_report_windows_received:false,...noExecution,qualification:"HOLD_COMPLETE_COLLECTION_AND_INDEPENDENT_HOST_ADMISSION"};
 const collectionConst={schema:S+".complete-collection-index.v1",status:isBool?"PASS_COMPLETE_FIXED_BOOL25_WINDOW0_RECEIPT_ZIP_BLOBS_ONLY":"PASS_COMPLETE_FIXED_FAILED_WINDOW2_RECEIPT_ZIP_BLOBS_ONLY",...common,receipt_window:W.index,receipt_job:W.job_id,receipt_artifact:W.artifact_id,whole_original_receipt_ZIP:W.zip,complete_transport_partition_specs:C.transport_partitions,complete_transport_count:2,complete_original_receipt_members:zipNames.length,complete_original_ZIP_parts:count,complete_original_ZIP_base64_characters:partRows.reduce((s,p)=>s+p.base64_bytes,0),maximum_payload_text_bytes_per_transport:33554432,final_collection_index_counted_in_transport:1,original_single32MiB_transport_passed:false,all_original_ZIP_binary_bytes_preserved:true,complete_original_inventory_JSON_bytes_preserved:true,whole_original_member_content_received_by_producer:true,original_part_log_streams_received:false,all_original_report_windows_received:false,original_application_qualification_recomputed:false,...noExecution,qualification:"HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION"};
 const special=isBool?{original_receipt_success_reclassified:false,original_receipt_parent_success_reclassified:false,original_dedicated_job_log_received:false,original_window1_received:false,original_global_export_failures:["encoded_characters"]}:{original_failed_window2_receipt_reclassified:false,original_failed_parent_run_reclassified:false,original_global_selection_failures:["original_member_bytes","selected_file_count"]};
 Object.assign(partitionConst,special);Object.assign(collectionConst,special,isBool?{complete_original_result_JSON_bytes_preserved:true,complete_original_global_failure_diagnostic_preserved:true}:{complete_original_failed_result_JSON_bytes_preserved:true,complete_original_raw_and_encoded_failure_diagnostic_preserved:true});
 const sourcePins=Object.fromEntries(Object.entries(input.complete_sources).map(([n,p])=>[n,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}]));
 const profile={schema:"heptatorch.fixed-receipt-collection.host-profile.v1",profile_id:input.profile_id,source_schema:S,complete_relay_contract:C,complete_original_body_contract:B,complete_relay_source_lock:L,source_pins:sourcePins,whole_ZIP:W.zip,window_index:W.index,complete_expected_paths:zipNames,complete_export_file_order:exportNames,complete_known_original_member_identities:known,complete_original_window:oldWindow,complete_metadata_payload_references:refs,complete_metadata_payload_order:metadataNames,complete_raw_ZIP_parts:partRows,complete_partition_payload_plans:partitions,complete_partition_constant_fields:partitionConst,complete_collection_constant_fields:collectionConst,complete_original_global_inventory:basis,complete_original_global_diagnostic:failedDiagnostic,complete_original_selection_header:selection?Object.fromEntries(Object.entries(selection).filter(([k])=>k!=="chosen_files")):null,original_global_selection_failures:isBool?[]:["original_member_bytes","selected_file_count"],original_global_export_failures:isBool?["encoded_characters"]:[],limits:{...C.limits,maximum_JSON_characters:67108864,maximum_JSON_element_characters:8388608},ZIP_profile:{whole:W.zip,expected_entry_count:zipNames.length,limits:{maximum_entries:zipNames.length,maximum_member_bytes:Math.max(67108864,...Object.values(C.fixed_receipt_member_exceptions).map(p=>p.bytes)),maximum_total_expanded_bytes:402653184,allowed_opaque_extra_ids:[],allow_directory_entries:false}},actual:null,qualification:"HOLD_ACTUAL_RECEIPT_AND_APPLICATION_SEMANTICS"};
 const raw=JSON.stringify(profile,null,2)+"\n";
 return{complete_profile:raw,result:{schema:"heptatorch.fixed-receipt-host-profile.source-review.v1",status:"PASS_EXACT_FIXED_PROFILE_SOURCE_ONLY",profile_id:input.profile_id,checks:checks.length,complete_checks:checks,complete_source_pins:sourcePins,profile_identity:U.identity(raw),complete_expected_paths:zipNames,complete_known_original_member_count:Object.keys(known).length,raw_ZIP_parts:count,metadata_payloads:metadataNames.length,actual_ZIP_received:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_RECEIPT"}};
}
