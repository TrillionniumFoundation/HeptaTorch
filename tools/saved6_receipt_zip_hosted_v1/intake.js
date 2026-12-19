function createSaved6ReceiptRelayIntake(codec,UTF8,parseLosslessJSON,Git,U) {
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 const same=(a,b)=>{const c=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(c):Object.fromEntries(Object.keys(x).sort().map(k=>[k,c(x[k])])):x;return JSON.stringify(c(a))===JSON.stringify(c(b));};
 const fields=(x,expected,label)=>need(x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),[...expected].sort()),label);
 const pin=(x,label)=>{fields(x,["bytes","sha256"],label+" fields");need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[0-9a-f]{64}$/.test(x.sha256),label+" values");};
 const identity=b=>({bytes:b.length,sha256:U.digest(b)});
 const json=raw=>parseLosslessJSON(raw).value;
 const physical=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
 function payloadPhysical(value,expectedBytes,label){
  fields(value,physical,label+" complete physical fields");
  need(physical.every(k=>typeof value[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(value[k])),label+" original unsigned decimal physical lexemes");
  need(BigInt(value.st_size)===BigInt(expectedBytes)&&value.st_nlink==="1"&&(BigInt(value.st_mode)&61440n)===32768n,label+" regular independent whole payload");
 }
 function exactText(raw,expected,blob,label){
  need(typeof raw==="string",label+" whole UTF8 text");pin(expected,label+" expected identity");
  const bytes=UTF8.encode(raw);need(same(identity(bytes),expected),label+" whole bytes/SHA256");
  need(/^[0-9a-f]{40}$/.test(blob)&&Git.gitBlob(bytes)===blob,label+" original Git blob SHA1");
  return bytes;
 }
 async function receive(indexRaw,indexOrigin,admission,readBlobRawString,onPhase){
  need(typeof readBlobRawString==="function"&&(onPhase===undefined||typeof onPhase==="function"),"complete immutable blob callback and optional phase callback");
  fields(indexOrigin,["blob_sha","bytes","sha256"],"complete original index origin");
  need(indexOrigin.bytes<=900000,"bounded whole original relay index before parse");
  exactText(indexRaw,{bytes:indexOrigin.bytes,sha256:indexOrigin.sha256},indexOrigin.blob_sha,"complete original relay index");
  const I=json(indexRaw),required=["schema","status","repository","receipt_run","receipt_head","receipt_attempt","original_source_publication","current_context","complete_executing_source_lock","complete_executing_workflow","complete_windows","complete_payloads","complete_payload_count","complete_combined_expanded_bytes","payload_text_bytes_excluding_index","raw_zip_part_bytes","maximum_base64_part_characters","maximum_total_payload_text_bytes","budget_scope","all_payload_blobs_created_and_whole_remote_readback","all_original_ZIP_binary_bytes_preserved","complete_original_inventory_JSON_bytes_preserved","whole_original_member_content_received_by_producer","original_part_log_streams_received","original_global_selection_failures","original_window2_received","all_original_report_windows_received","original_failure_reclassified","original_qualification_recomputed","archived_code_executed","compiler_executed","native_executed","Torch_executed","refs_written","commits_created","workflow_dispatched","actual_Owner_memory_observed","qualification"];
  fields(I,required,"complete original relay index schema");
  need(I.schema==="heptatorch.saved6-receipt-zip-relay.complete-index.v1"&&I.status==="PASS_COMPLETE_FIXED_TWO_RECEIPT_ZIP_BLOBS_ONLY","exact successful immutable relay index");
  need(I.repository==="TrillionniumFoundation/HeptaTorch"&&I.receipt_run===50466134902&&I.receipt_attempt===1&&I.receipt_head==="db4ea7d0f3695ec7448681a309d3b50885901c42"&&I.original_source_publication===I.receipt_head,"exact original fixed receipt tuple");
  fields(admission,["relay_run","relay_attempt","relay_head","relay_job_key","source_lock","workflow"],"independently admitted current relay context");
  need(Number.isSafeInteger(admission.relay_run)&&admission.relay_run>0&&Number.isSafeInteger(admission.relay_attempt)&&admission.relay_attempt>0&&/^[0-9a-f]{40}$/.test(admission.relay_head)&&typeof admission.relay_job_key==="string"&&admission.relay_job_key.length>0,"explicit actual relay identity; no placeholder");
  fields(I.current_context,["GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB"],"full executing relay context");
  need(same(I.current_context,{GITHUB_SHA:admission.relay_head,GITHUB_RUN_ID:String(admission.relay_run),GITHUB_RUN_ATTEMPT:String(admission.relay_attempt),GITHUB_JOB:admission.relay_job_key}),"original index belongs to independently admitted actual relay");
  pin(admission.source_lock,"complete admitted relay source lock");pin(admission.workflow,"complete admitted relay workflow");
  need(same(I.complete_executing_source_lock,admission.source_lock)&&same(I.complete_executing_workflow,admission.workflow),"actual executing source lock/workflow bound");
  need(I.raw_zip_part_bytes===675000&&I.maximum_base64_part_characters===900000&&I.maximum_total_payload_text_bytes===33554432,"all exact relay transport limits");
  for(const k of ["all_payload_blobs_created_and_whole_remote_readback","all_original_ZIP_binary_bytes_preserved","complete_original_inventory_JSON_bytes_preserved","whole_original_member_content_received_by_producer"])need(I[k]===true,"actual producer whole byte statement "+k);
  for(const k of ["original_part_log_streams_received","original_window2_received","all_original_report_windows_received","original_failure_reclassified","original_qualification_recomputed","archived_code_executed","compiler_executed","native_executed","Torch_executed","refs_written","commits_created","workflow_dispatched","actual_Owner_memory_observed"])need(I[k]===false,"original source/execution boundary "+k);
  need(same(I.original_global_selection_failures,["original_member_bytes","selected_file_count"])&&I.qualification==="HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION","original global failures and application hold preserved");
  const fixed=[
   {window:0,artifact_id:17301292183,job_id:155716596900,whole:{bytes:9209235,sha256:"e334c8daab0c1ca3e920225d0da01c3bf966ae02ec128f4a98bdb3ff1cb01c9c"}},
   {window:1,artifact_id:17301208625,job_id:155716597158,whole:{bytes:7706927,sha256:"027ea34b42f648ac387721b7e0662927a7cafc1fcc702460fd049a71d9f6027b"}}
  ];
  const expectedNames=[],partByPayload=new Map(),zipBytes=fixed.map(w=>new Uint8Array(w.whole.bytes));
  need(Array.isArray(I.complete_windows)&&I.complete_windows.length===2,"only both complete fixed windows");
  let declaredExpanded=0;
  for(let i=0;i<2;i++){
   const window=I.complete_windows[i],f=fixed[i],prefix="window-"+i+"/",count=Math.ceil(f.whole.bytes/675000);
   fields(window,["window_index","artifact_id","job_id","whole_ZIP","original_download_physical_before","original_download_physical_after","complete_parts","complete_member_count","complete_expanded_bytes","complete_original_metadata","original_inventory_proof","original_member_physical_is_historical_only","qualification"],"complete original window receipt "+i);
   need(window.window_index===i&&window.artifact_id===f.artifact_id&&window.job_id===f.job_id&&same(window.whole_ZIP,f.whole),"entire fixed original receipt window "+i);
   payloadPhysical(window.original_download_physical_before,f.whole.bytes,"original download physical "+i);
   need(same(window.original_download_physical_before,window.original_download_physical_after)&&window.original_member_physical_is_historical_only===true&&window.qualification==="HOLD","historical physical identity kept separate "+i);
   need(window.complete_member_count===2072&&Number.isSafeInteger(window.complete_expanded_bytes)&&window.complete_expanded_bytes>=0,"explicit actual original directory population "+i);
   declaredExpanded+=window.complete_expanded_bytes;need(declaredExpanded<=402653184,"both declared directories within combined expansion bound");
   fields(window.complete_original_metadata,["structure","original-inventory.json","original-inventory-root.json","original-result.json"],"all complete original metadata references "+i);
   for(const [field,name]of [["structure","complete-ZIP-structure.json"],["original-inventory.json","original-inventory.json"],["original-inventory-root.json","original-inventory-root.json"],["original-result.json","original-result.json"]]){
    need(window.complete_original_metadata[field]===prefix+name,"exact original metadata payload path "+i+"/"+field);expectedNames.push(prefix+name);
   }
   need(Array.isArray(window.complete_parts)&&window.complete_parts.length===count,"all raw original ZIP parts "+i);
   for(let j=0;j<count;j++){
    const row=window.complete_parts[j],start=j*675000,end=Math.min(f.whole.bytes,start+675000),name=prefix+"zip-part-"+String(j).padStart(4,"0")+".b64";
    fields(row,["index","start","end","raw_identity","payload","blob_sha","base64_identity"],"complete original raw ZIP part fields "+i+"/"+j);
    pin(row.raw_identity,"whole raw ZIP part "+i+"/"+j);pin(row.base64_identity,"whole base64 ZIP part "+i+"/"+j);
    need(row.index===j&&row.start===start&&row.end===end&&row.raw_identity.bytes===end-start&&row.payload===name&&row.base64_identity.bytes===4*Math.ceil((end-start)/3)&&row.base64_identity.bytes<=900000,"exact whole raw/base64 part geometry "+i+"/"+j);
    need(/^[0-9a-f]{40}$/.test(row.blob_sha),"complete original base64 Git blob address");
    partByPayload.set(name,{window:i,row});expectedNames.push(name);
   }
  }
  need(declaredExpanded===I.complete_combined_expanded_bytes,"complete declared directory total");
  expectedNames.push("relay-metadata/source-admission.json","relay-metadata/complete-official-custody.json");
  for(const phase of ["before","after"])for(const name of ["run","jobs","artifacts"])expectedNames.push("relay-metadata/official/"+phase+"/"+name+".json");
  need(expectedNames.length===42&&new Set(expectedNames).size===42,"complete source-derived42 relay payload population");
  need(Array.isArray(I.complete_payloads)&&I.complete_payloads.length===42&&I.complete_payload_count===42&&same(I.complete_payloads.map(r=>r.name),expectedNames),"all and only complete ordered payloads");
  let planned=0;
  for(const row of I.complete_payloads){
   fields(row,["name","blob_sha","identity","encoding","meaning","current_payload_physical"],"complete original payload descriptor "+row.name);
   pin(row.identity,"whole payload "+row.name);payloadPhysical(row.current_payload_physical,row.identity.bytes,"original payload "+row.name);
   need(typeof row.meaning==="string"&&row.meaning.length>0&&/^[0-9a-f]{40}$/.test(row.blob_sha),"complete original payload semantics/address");
   planned+=row.identity.bytes;need(Number.isSafeInteger(planned)&&planned+indexOrigin.bytes<=33554432,"complete index plus all payload text budget");
   const part=partByPayload.get(row.name);
   need(row.encoding===(part?"canonical-base64-of-original-ZIP-binary":"utf-8-json"),"exact source payload encoding "+row.name);
   if(part)need(row.blob_sha===part.row.blob_sha&&same(row.identity,part.row.base64_identity),"part references exact full base64 payload");
  }
  need(planned===I.payload_text_bytes_excluding_index,"whole declared original payload byte sum");
  const jsonPayloads=Object.create(null),readbacks=[];let actualBytes=0,rawPartBytes=0;
  for(let ordinal=0;ordinal<I.complete_payloads.length;ordinal++){
   const row=I.complete_payloads[ordinal],raw=await readBlobRawString(row.blob_sha),bytes=exactText(raw,row.identity,row.blob_sha,"payload "+row.name);
   actualBytes+=bytes.length;need(actualBytes+indexOrigin.bytes<=33554432,"complete actual Git text byte bound");
   const part=partByPayload.get(row.name);
   if(part){
    need(raw.length===bytes.length&&raw.length<=900000&&raw.length===4*Math.ceil(part.row.raw_identity.bytes/3),"bounded complete canonical base64 text");
    const decoded=codec.decodeBase64(raw);
    need(same(identity(decoded),part.row.raw_identity)&&decoded.length===part.row.end-part.row.start,"each entire consecutive raw ZIP part identity");
    zipBytes[part.window].set(decoded,part.row.start);rawPartBytes+=decoded.length;
   }else{
    json(raw);jsonPayloads[row.name]=raw;
   }
   readbacks.push({ordinal,name:row.name,blob_sha:row.blob_sha,identity:row.identity,encoding:row.encoding,complete_original_UTF8_bytes_received:true,complete_Git_SHA1_verified:true});
   if(onPhase)await onPhase({phase:"whole-payload-received",ordinal,name:row.name,bytes:row.identity.bytes,payload_count:42});
  }
  need(actualBytes===planned&&readbacks.length===42,"all complete actual Git payload bytes read");
  for(let i=0;i<2;i++)need(same(identity(zipBytes[i]),fixed[i].whole),"all original reconstructed ZIP bytes and SHA256 "+i);
  need(rawPartBytes===fixed.reduce((n,w)=>n+w.whole.bytes,0),"entire two raw ZIP byte population");
  const source=json(jsonPayloads["relay-metadata/source-admission.json"]);
  need(source.schema==="heptatorch.saved6-receipt-zip-relay.source-admission.v1"&&source.status==="PASS_COMPLETE_RELAY_SOURCE_ONLY","complete actual relay source admission report");
  need(same(source.source_lock.identity,admission.source_lock)&&same(source.complete_current_workflow.identity,admission.workflow),"whole actual source admission binds executing lock/workflow");
  need(source.actual_context.GITHUB_SHA===admission.relay_head&&source.actual_context.GITHUB_RUN_ID===String(admission.relay_run)&&source.actual_context.GITHUB_RUN_ATTEMPT===String(admission.relay_attempt)&&source.actual_context.GITHUB_JOB===admission.relay_job_key,"complete source report belongs to exact actual relay");
  const result={schema:"heptatorch.saved6-fixed-receipt-ZIP.complete-Git-intake.v1",status:"PASS_COMPLETE_TWO_FIXED_ORIGINAL_ZIP_BYTES_INTAKE_ONLY",complete_original_index_origin:indexOrigin,actual_relay_admission:admission,complete_payload_readbacks:readbacks,complete_payload_count:42,raw_ZIP_parts:26,raw_ZIP_bytes:rawPartBytes,complete_payload_UTF8_bytes:actualBytes,complete_index_UTF8_bytes:indexOrigin.bytes,all_payload_Git_SHA1_verified:true,all_payload_SHA256_verified:true,all_raw_part_SHA256_verified:true,both_whole_original_ZIP_SHA256_verified:true,original_member_bodies_decoded:false,actual_relay_declared_expanded_bytes:declaredExpanded,original_window2_received:false,original_application_reexecuted:false,archived_code_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_PENDING_INDEPENDENT_ZIP_DECODE"};
  return{receipt:result,complete_original_index:I,zip_bytes:zipBytes,complete_JSON_payloads:jsonPayloads};
 }
 return Object.freeze({receive});
}
