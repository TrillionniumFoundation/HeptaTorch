function createFixedReceiptOriginalBodyBindings(codec,UTF8,parseLosslessJSON,parseArraySink,U){
 "use strict";
 const need=(v,l)=>{if(!v)throw Error(l);};
 const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 const fields=(x,ks,l)=>need(x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),[...ks].sort()),l);
 const id=b=>({bytes:b.length,sha256:U.digest(b)}),parse=s=>parseLosslessJSON(s).value;
 const equalBytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 const physicalKeys=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
 function physical(p,n,l){fields(p,physicalKeys,l+" complete historical fields");need(physicalKeys.every(k=>typeof p[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(p[k])),l+" historical unsigned strings");need(BigInt(p.st_size)===BigInt(n)&&p.st_nlink==="1"&&(BigInt(p.st_mode)&61440n)===32768n,l+" original regular independent whole file");}
 function prepare(P,intake){
  need(P&&["window2","bool0"].includes(P.profile_id),"fixed original binding profile");
  const C=P.complete_relay_contract,B=P.complete_original_body_contract,W=C.windows[0],isBool=P.profile_id==="bool0",prefix="window-"+W.index+"/",JSONpayloads=intake.complete_JSON_payloads;
  const inventoryKey=isBool?"original-window-inventory.json":"original-inventory.json",inventoryRaw=JSONpayloads[prefix+inventoryKey],resultRaw=JSONpayloads[prefix+"original-result.json"],rootRaw=isBool?null:JSONpayloads[prefix+"original-inventory-root.json"],contextRaw=isBool?JSONpayloads[prefix+"original-workflow-context.json"]:null;
  need(typeof inventoryRaw==="string"&&typeof resultRaw==="string"&&(isBool?typeof contextRaw==="string":typeof rootRaw==="string"),"complete original inventory/result/root-or-context strings");
  const files=new Map(),ordered=[],partObservations=[],memberObservations=[],seen=new Set(),memberFacts=new Map(),selectedJSON=Object.create(null),sinks=[];
  const expectedFiles=P.complete_export_file_order.slice(0,isBool?188:786);
  const parsedInventory=parseArraySink(inventoryRaw,{arrayPaths:[["files"]],maximumInputCharacters:P.limits.maximum_JSON_characters,maximumElementCharacters:P.limits.maximum_JSON_element_characters},(row,ctx)=>{
   fields(row,["ordinal","path","identity","physical","part_count","parts","complete_original_bytes_preserved","byte_encoding"],"complete original inventory row");
   need(same(ctx.array_path,["files"])&&ctx.index===ordered.length&&row.ordinal===ctx.index&&row.path===expectedFiles[ctx.index]&&!files.has(row.path),"complete original row order and typed sink path");
   fields(row.identity,["bytes","sha256"],"original row identity");need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256),"entire original row identity values");
   physical(row.physical,row.identity.bytes,"original inventory physical "+row.path);
   need(row.complete_original_bytes_preserved===true&&row.byte_encoding==="raw"&&Array.isArray(row.parts)&&row.part_count===row.parts.length,"all original per-file parts and preservation flags");
   files.set(row.path,row);ordered.push(row.path);
  });
  const inventory=parsedInventory.value,result=parse(resultRaw),root=isBool?null:parse(rootRaw),context=isBool?parse(contextRaw):null;
  sinks.push({name:inventoryKey,whole:U.identity(inventoryRaw),complete_parse:parsedInventory.stats,array_sink:parsedInventory.array_sink,offset_unit:"UTF16_characters_not_bytes",callback_returns:"undefined",complete_raw_text_preserved:true});
  need(inventory.files===null&&same(ordered,expectedFiles)&&inventory.file_count===expectedFiles.length,"every complete inventory row consumed through explicit typed array path");
  function bodyTuple(obj,withZip,label){
   for(const [k,v]of [["original_run",B.run_id],["original_job",B.job_id],["original_head",B.run_head],["original_artifact",B.artifact_id],["whole_original_manifest",B.manifest],...(withZip?[["whole_original_ZIP",B.zip],["whole_original_XZ",B.archive]]:[])])need(same(obj[k],v),label+" original complete tuple "+k);
  }
  bodyTuple(inventory,true,"inventory");
  need(inventory.original_attempt===1&&inventory.original_archive_member_count===B.original_file_count&&same(inventory.limits,B.limits)&&inventory.original_reports_truncated===false&&inventory.original_bytes_changed===false&&inventory.qualification==="HOLD","complete original inventory provenance/budgets and no rewriting");
  for(const obj of [inventory,result])for(const k of ["native_executed","Torch_executed","archived_code_executed"])need(obj[k]===false,"original application not reexecuted by receipt "+k);
  let rootEncoded=0,partChecks=0,originalFiles=0,observedBytes=0,encodedFromFiles=0;
  function parts(bytes,rows,partPrefix,label){
   const count=Math.max(1,Math.ceil(bytes.length/B.limits.maximum_part_bytes));
   need(Array.isArray(rows)&&rows.length===count,label+" entire original part census");
   let at=0,encoded=0;
   for(let i=0;i<rows.length;i++){
    const r=rows[i],end=Math.min(bytes.length,at+B.limits.maximum_part_bytes),value=bytes.subarray(at,end);
    fields(r,["index","start","end","member","identity","compressed_identity","chunk_count","encoded_characters"],label+" complete original part fields");
    need(r.index===i&&r.start===at&&r.end===end&&r.member===partPrefix+"/part-"+String(i).padStart(4,"0")+".bin"&&same(id(value),r.identity),label+" full original raw part interval/path/SHA");
    fields(r.compressed_identity,["bytes","sha256"],label+" recorded compressed identity");need(Number.isSafeInteger(r.compressed_identity.bytes)&&r.compressed_identity.bytes>=6&&/^[0-9a-f]{64}$/.test(r.compressed_identity.sha256),label+" original compressed identity values");
    need(value.length<=B.limits.maximum_original_stream_bytes&&r.encoded_characters===4*Math.ceil(r.compressed_identity.bytes/3)&&r.chunk_count===Math.ceil(r.encoded_characters/B.limits.chunk_characters),label+" unchanged recorded encoded metadata");
    encoded+=r.encoded_characters;at=end;partChecks++;
   }
   need(at===bytes.length&&Number.isSafeInteger(encoded),label+" complete original raw EOF and encoded sum");
   return encoded;
  }
  if(isBool){
   const priorRaw=JSONpayloads[prefix+"original-failed-global-inventory.json"],priorDiagRaw=JSONpayloads[prefix+"original-failed-global-diagnostic.json"];
   need(typeof priorRaw==="string"&&typeof priorDiagRaw==="string"&&same(U.identity(priorRaw),C.original_failed_global_inventory)&&same(U.identity(priorDiagRaw),C.original_failed_global_diagnostic),"complete prior global failure inventory/diagnostic original bytes");
   const basis=parse(priorRaw),diag=parse(priorDiagRaw);
   need(same(basis,P.complete_original_global_inventory)&&same(diag,P.complete_original_global_diagnostic),"complete fixed prior global objects retained exactly");
   need(inventory.schema==="heptatorch.bool25.application-archive-receive.window-export.v1"&&inventory.status==="COMPLETE_BOOL25_APPLICATION_REPORT_WINDOW_BYTE_EXPORT_PLAN"&&inventory.window_index===0&&same(inventory.window,P.complete_original_window)&&inventory.window_count===2&&inventory.whole_file_count===206,"exact whole current Bool0 export inventory");
   need(same(inventory.original_failed_global_inventory,C.original_failed_global_inventory)&&same(inventory.original_failed_global_diagnostic,C.original_failed_global_diagnostic)&&inventory.original_global_failure_reclassified===false&&inventory.all187_original_files_revalidated===true&&inventory.current_window_inventory_measured===true&&same(inventory.complete_original_order,P.complete_export_file_order),"all206 exact source-derived paths and original failed global boundary");
   need(same(inventory.selected_original_members,basis.selected_original_members)&&inventory.selected_original_members.length===187&&inventory.compiler_executed===false,"complete all187 original selection preserved");
   bodyTuple(result,true,"original Bool result");
   need(result.schema==="heptatorch.bool25.application-archive-receive.result.v1"&&result.status==="PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY"&&result.window_index===0&&result.whole_report_windows_required===2&&!("failure"in result),"complete actual Bool0 original success result");
   for(const k of ["original_global_failure_reclassified","original_failure_reclassified","original_qualification_recomputed","actual_native_ELF_bytes_exported","compiler_executed"])need(result[k]===false,"original Bool boundary "+k);
   need(result.qualification==="HOLD"&&result.original_reported_application_status===B.original_bounded_status&&result.original_reported_bounded_qualification===B.original_bounded_qualification&&result.complete_original_archive_members===B.original_file_count&&result.complete_original_archive_file_bytes===B.original_file_bytes,"entire bounded result and archive population");
   const exported=result.complete_export;
   need(same(exported.inventory,U.identity(inventoryRaw))&&exported.window_index===0&&same(exported.window,P.complete_original_window)&&exported.whole_file_count===206&&exported.window_count===2&&exported.original_global_failure_reclassified===false&&exported.complete_files===188&&exported.complete_original_selected_files===187,"whole original Bool result/inventory binding");
   need(U.identity(inventoryRaw).bytes<=B.limits.maximum_part_bytes,"entire original Bool inventory in original one-stream bound");
  }else{
   need(inventory.schema==="heptatorch.saved6-native22.application-body-window.complete-export.v1"&&inventory.status==="COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT_PLAN"&&inventory.scope==="body"&&same(inventory.window,P.complete_original_window),"exact original failed window inventory kind");
   need(same(inventory.whole_original_selection,B.fixed_actual_selection)&&same(inventory.selected_original_members,P.complete_export_file_order.filter(n=>n.startsWith("selected/")).map(n=>n.slice(9)))&&inventory.all_original_report_windows_received===false,"entire original Saved6 selection and all-window boundary");
   bodyTuple(root,false,"original root");need(same(root.whole_original_selection,B.fixed_actual_selection),"root whole selection identity");
   need(root.schema==="heptatorch.saved6-native22.complete-inventory-byte-root.v1"&&root.status==="COMPLETE_ORIGINAL_WINDOW_INVENTORY_BYTE_ROOT"&&root.scope==="body"&&same(root.window,P.complete_original_window)&&same(root.inventory,U.identity(inventoryRaw))&&root.part_count===root.parts.length&&root.complete_exported_files===786&&root.all_original_inventory_bytes_preserved===true&&root.qualification==="HOLD","complete original root/inventory binding");
   physical(root.physical,U.identity(inventoryRaw).bytes,"original inventory root physical");
   need(U.identity(rootRaw).bytes<=B.limits.maximum_part_bytes,"complete original inventory-root byte bound");
   rootEncoded=parts(UTF8.encode(inventoryRaw),root.parts,"saved6-native22-application-reports/window-2/body/inventory","whole original inventory");
   need(same(result,C.complete_original_failure_result),"entire original failure object equal fixed original official log result");
   need(result.status==="FAIL_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW"&&result.window_index===2&&result.failure.type==="ValueError"&&result.failure.message==="fixed Saved6 native22 report-window receipt: all raw and encoded bytes planned within unchanged total limits before emission","exact original failed combined-bound predicate");
   need(!("complete_export"in result)&&!("window"in result)&&result.original_XZ_decoded===false&&result.selected_original_report_bodies_received===false&&result.original_application_report_received===false&&result.all_original_report_windows_received===false&&result.original_failure_reclassified===false&&result.original_qualification_recomputed===false&&result.qualification==="HOLD","all before-update original failure flags unchanged");
  }
  const expectedMetadataBytes=isBool?{"export-inventory.json":inventoryRaw,"result.json":resultRaw,"workflow-context.json":contextRaw}:{"body-export-inventory.json":inventoryRaw,"body-export-inventory-root.json":rootRaw,"result.json":resultRaw};
  const parseNames=new Set(isBool?["complete-selected-file-readback.json","complete-XZ-readback.json","source-admission/report.json","source-admission/controls.json"]:["complete-window-selection.json"]);
  function onMember(receipt,bytes){
   need(bytes instanceof Uint8Array&&same(id(bytes),receipt.expanded),"entire independently decoded member bytes");
   need(P.complete_expected_paths.includes(receipt.name)&&!seen.has(receipt.name),"every exact original member once");seen.add(receipt.name);memberFacts.set(receipt.name,receipt.expanded);
   const row=files.get(receipt.name);let count=0;
   if(row){
    need(same(receipt.expanded,row.identity),"whole original inventory identity "+receipt.name);
    const partPrefix=(isBool?"bool25-application-report-receive/window-0":"saved6-native22-application-reports/window-2/body")+"/files/"+String(row.ordinal).padStart(4,"0");
    encodedFromFiles+=parts(bytes,row.parts,partPrefix,receipt.name);count=row.parts.length;originalFiles++;observedBytes+=bytes.length;
   }else if(receipt.name in expectedMetadataBytes)need(equalBytes(bytes,UTF8.encode(expectedMetadataBytes[receipt.name])),"complete original ZIP metadata equals full Git-relayed bytes "+receipt.name);
   else need(isBool&&P.complete_export_file_order.slice(188).includes(receipt.name)&&same(receipt.expanded,P.complete_known_original_member_identities[receipt.name]),"all18 complete originals outside first emitted window preserved");
   if(parseNames.has(receipt.name)){
    const raw=UTF8.decode(bytes);need(raw.length<=P.limits.maximum_JSON_characters,"finite complete metadata JSON bound");
    selectedJSON[receipt.name]=parse(raw);
   }
   memberObservations.push({name:receipt.name,expanded:receipt.expanded,crc32:receipt.crc32,complete_current_inventory_identity_matched:!!row,complete_original_raw_parts_verified:count,complete_preknown_original_identity_matched:receipt.name in P.complete_known_original_member_identities,historical_physical_rows_reused_as_current:false});
  }
  function currentRootReconstruction(diag){
   const R=diag.current_root_encoding_reconstruction,rows=R.complete_fixed_codec_chunks,expected=UTF8.encode(rootRaw),whole=id(expected);
   need(Array.isArray(rows)&&rows.length>0&&rows.length<=Math.ceil(B.limits.maximum_encoded_characters/B.limits.chunk_characters),"bounded complete current reconstructed root chunks");
   let encoded="",compressed=null;
   for(let i=0;i<rows.length;i++){
    const r=rows[i];fields(r,["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"],"complete current root reconstruction chunk");
    need(r.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&r.original_member==="saved6-native22-application-reports/window-2/body/export-inventory-root.json"&&r.role==="saved6-native22-body-complete-inventory-root"&&same(r.complete_identity,whole)&&r.encoding==="base64-zlib"&&r.chunk_index===i&&r.chunk_count===rows.length&&r.text_offset===i*B.limits.chunk_characters&&r.complete_zlib_EOF_and_byte_roundtrip===true,"complete current reconstruction coordinates and source role");
    need(typeof r.encoded==="string"&&r.encoded.length>0&&r.encoded.length<=B.limits.chunk_characters&&(i===rows.length-1||r.encoded.length===B.limits.chunk_characters)&&U.identity(r.encoded).bytes===r.encoded.length&&U.identity(r.encoded).sha256===r.chunk_text_sha256,"whole current root chunk text hash");
    if(i===0)compressed=r.compressed_identity;else need(same(compressed,r.compressed_identity),"same complete current reconstructed compressed stream");
    encoded+=r.encoded;
   }
   need(encoded.length<=B.limits.maximum_encoded_characters&&same(id(codec.decodeBase64(encoded)),compressed),"whole reconstructed compressed root identity");
   const bytes=codec.inflateZlib(codec.decodeBase64(encoded),expected.length);need(equalBytes(bytes,expected),"complete reconstructed zlib EOF/adler/raw root equality");
   need(R.encoded_characters===encoded.length&&same(R.root,whole)&&R.reconstructed_total_encoded_characters===encodedFromFiles+rootEncoded+encoded.length&&R.original_historical_compressed_root_bytes_observed===false&&R.current_reconstruction_not_claimed_original_encoding===true,"current reconstruction explicitly not historical compressed encoding");
   return{root:whole,current_encoded_characters:encoded.length,whole_current_zlib_roundtrip_verified:true,original_historical_compressed_root_bytes_observed:false};
  }
  function finishInventory(){
   need(seen.size===P.complete_expected_paths.length&&originalFiles===(isBool?188:786)&&observedBytes===inventory.complete_bytes,"all complete original files and exact raw census");
   let proof,diagnostic=null,rootReconstruction=null;
   if(isBool){
    const e=result.complete_export,partCount=[...files.values()].reduce((n,r)=>n+r.part_count,0);
    need(e.complete_bytes===observedBytes&&e.complete_parts===partCount&&observedBytes+U.identity(inventoryRaw).bytes<=B.limits.maximum_total_export_bytes&&Number.isSafeInteger(e.encoded_characters)&&e.encoded_characters>encodedFromFiles&&e.encoded_characters<=B.limits.maximum_encoded_characters&&(e.encoded_characters-encodedFromFiles)%4===0,"entire original successful first-window raw/encoded counts");
    const selected=P.complete_original_global_inventory.selected_original_members,saved=selectedJSON["complete-selected-file-readback.json"];
    need(saved&&same(Object.keys(saved).sort(),[...selected].sort()),"complete187 original saved-file binding map");
    for(const n of selected){const row=saved[n],actual=memberFacts.get("selected/"+n);need(actual&&same(row.identity,actual)&&row.entire_original_TAR_member_bytes_equal===true,"entire original saved member "+n);physical(row.current_transport_physical,actual.bytes,"historical saved-file physical "+n);}
    need(same(result.whole_decoded_original_TAR,selectedJSON["complete-XZ-readback.json"].expanded),"whole original decoded TAR/result binding");
    const source=selectedJSON["source-admission/report.json"],controls=selectedJSON["source-admission/controls.json"];
    need(source.schema==="heptatorch.bool25.application-archive-receive.source-admission.v1"&&source.status==="PASS_FIXED_BOOL25_APPLICATION_RECEIVER_SOURCE_ONLY"&&same(source.source_lock,C.original_source_lock)&&source.current_head===C.receipt_head&&source.current_run===C.receipt_run&&source.current_attempt===1&&same(source.complete_parser_controls,controls),"whole original source controls and receipt context");
    need(same(Object.keys(source.complete_fixed_inputs).sort(),Object.keys(C.complete_original_locked_inputs).sort()),"all15 original whole source pins");
    for(const [name,p]of Object.entries(C.complete_original_locked_inputs)){const row=source.complete_fixed_inputs[name];need(same(row.identity,p),"original source complete identity "+name);physical(row.physical,p.bytes,"historical original source physical "+name);}
    for(const [k,v]of [["original_run",B.run_id],["original_job",B.job_id],["original_head",B.run_head],["original_attempt",1]])need(source[k]===v,"entire original source tuple "+k);
    need(source.native_executed===false&&source.Torch_executed===false&&source.archived_code_executed===false&&source.qualification==="HOLD","original source-only admission not numerical qualification");
    const ec={GITHUB_REPOSITORY:C.repository,GITHUB_SHA:C.receipt_head,GITHUB_REF:"refs/heads/"+C.receipt_branch,GITHUB_RUN_ID:String(C.receipt_run),GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:C.original_workflow_job_key,GITHUB_WORKFLOW_REF:C.repository+"/"+C.receipt_workflow_path+"@refs/heads/"+C.receipt_branch};
    need(context.schema==="heptatorch.bool25.application-report-receiver.workflow-context.v1"&&context.window_index===0&&context.whole_report_windows_required===2&&same(context.official_context,ec)&&context.result_exists===true&&context.original_global_failure_reclassified===false&&context.native_executed===false&&context.Torch_executed===false&&context.archived_code_executed===false&&context.qualification==="HOLD","entire always-produced original workflow context");
    proof={schema:P.source_schema+".complete-original-receipt-inventory-proof.v1",status:"PASS_ALL209_ORIGINAL_RECEIPT_MEMBER_BYTES_AND_RECORDED_EXPORT_BINDINGS",receipt_window:0,receipt_artifact:W.artifact_id,whole_receipt_ZIP:W.zip,current_original_window_inventory:U.identity(inventoryRaw),current_original_result:U.identity(resultRaw),current_original_workflow_context:U.identity(contextRaw),complete_original_report_file_count:206,complete_original_selected_report_count:187,original_emitted_window_file_count:188,remaining_original_whole_files_received:18,complete_actual_window_raw_bytes:observedBytes,complete_actual_window_encoded_characters:e.encoded_characters,original_global_encoded_characters:41244248,original_global_encoded_limit:33554432,original_global_failure_reclassified:false,historical_physical_rows_not_reused_as_current:true,original_dedicated_job_log_received:false,original_window1_received:false,original_application_qualification_recomputed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,qualification:"HOLD_COMPLETE_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION"};
    need(same(proof,parse(JSONpayloads[prefix+"complete-receipt-inventory-proof.json"]))&&same(proof,intake.complete_original_receipt.original_inventory_proof),"entire current Bool producer proof independently reconstructed");
   }else{
    need(root.complete_raw_report_bytes===observedBytes,"whole original root raw census");
    const choice=selectedJSON["complete-window-selection.json"];need(same(choice.window,P.complete_original_window)&&same(choice.failed_bounds,[])&&Object.values(choice.complete_bounds).every(v=>v===true),"original per-window selection passed before export failure");
    const rawTotal=observedBytes+U.identity(inventoryRaw).bytes+U.identity(rootRaw).bytes,lower=encodedFromFiles+rootEncoded,rawPass=rawTotal<=B.limits.maximum_total_export_bytes,encodedFailure=rawPass||lower>B.limits.maximum_encoded_characters;
    diagnostic=parse(JSONpayloads[prefix+"raw-and-encoded-failure-diagnostic.json"]);
    const expected={schema:P.source_schema+".original-combined-bound-diagnostic.v1",status:"COMPLETE_ORIGINAL_FAILURE_AND_EXACT_BYTE_COUNTS",original_receipt_run:C.receipt_run,original_failed_job:W.job_id,original_failed_artifact:W.artifact_id,whole_receipt_ZIP:W.zip,original_failure_result:U.identity(resultRaw),original_complete_failure:result,original_inventory:U.identity(inventoryRaw),original_inventory_root:U.identity(rootRaw),complete_original_report_files:786,complete_original_report_bytes:observedBytes,complete_inventory_bytes:U.identity(inventoryRaw).bytes,complete_root_bytes:U.identity(rootRaw).bytes,exact_original_raw_total:rawTotal,original_raw_limit:B.limits.maximum_total_export_bytes,raw_bound_outcome:rawPass?"PASS":"FAIL",recorded_original_encoded_characters_without_root:lower,original_encoded_limit:B.limits.maximum_encoded_characters,encoded_bound_outcome:encodedFailure?"FAIL":"UNKNOWN",proved_failed_bounds:[...(rawPass?[]:["maximum_total_export_bytes"]),...(encodedFailure?["maximum_encoded_characters"]:[])],encoded_failure_proved_by_recorded_lower_bound:lower>B.limits.maximum_encoded_characters,encoded_failure_proved_by_original_failure_and_exact_raw_pass:rawPass,exact_original_root_encoded_characters:null,exact_original_total_encoded_characters:null,current_root_encoding_reconstruction:diagnostic.current_root_encoding_reconstruction,all_original_result_flags_preserved:true,original_failure_reclassified:false,original_single_window_bound_accepted:false,current_complete_receipt_member_bytes_received:true,native_executed:false,Torch_executed:false,archived_code_executed:false,qualification:"HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION"};
    need(same(diagnostic,expected),"entire actual original raw/encoded failure diagnostic independently reconstructed");
    rootReconstruction=currentRootReconstruction(diagnostic);
    proof={window_index:2,original_inventory:U.identity(inventoryRaw),original_inventory_root:U.identity(rootRaw),original_result:U.identity(resultRaw),complete_original_export_files:786,complete_original_export_bytes:observedBytes,old_physical_observations_preserved_not_reused:true,original_failed_receipt_result_preserved:true,all_original_report_windows_received:false,original_global_selection_failures:C.original_failed_global_selection_bounds,qualification:"HOLD"};
    need(same(proof,intake.complete_original_receipt.original_inventory_proof),"entire current Saved6 producer inventory proof independently reconstructed");
   }
   return{schema:"heptatorch.fixed-receipt-collection.complete-original-body-bindings.v1",status:"PASS_COMPLETE_ORIGINAL_BODY_BYTES_AND_INVENTORY_BINDINGS_ONLY",profile_id:P.profile_id,complete_original_inventory:U.identity(inventoryRaw),complete_original_result:U.identity(resultRaw),complete_original_root:rootRaw===null?null:U.identity(rootRaw),complete_array_sink_receipts:sinks,complete_current_inventory_files:originalFiles,complete_current_inventory_bytes:observedBytes,complete_member_count:seen.size,complete_member_observations:memberObservations,complete_original_raw_part_hashes_verified:partChecks,complete_reconstructed_producer_inventory_proof:proof,complete_original_combined_bound_diagnostic:diagnostic,complete_current_root_reconstruction_review:rootReconstruction,complete_original_result_preserved:result,all_original_application_selected_files_received:isBool?187:null,original_Bool_window1_own_receipt_received:false,original_compressed_log_streams_received:false,original_single32MiB_transport_passed:false,original_application_semantics_recomputed:false,original_failure_reclassified:false,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_APPLICATION_SEMANTIC_ADMISSION"};
  }
  return Object.freeze({onMember,finishInventory});
 }
 return Object.freeze({prepare});
}
