function createFixedReceiptCollectionIntake(codec,UTF8,parseLosslessJSON,Git,U){
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 const fields=(x,ks,label)=>need(x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),[...ks].sort()),label);
 const id=b=>({bytes:b.length,sha256:U.digest(b)}),json=raw=>parseLosslessJSON(raw).value;
 function pin(p,label){fields(p,["bytes","sha256"],label+" fields");need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),label+" values");}
 const physicalKeys=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
 function physical(p,bytes,label){
  fields(p,physicalKeys,label+" fields");need(physicalKeys.every(k=>typeof p[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(p[k])),label+" complete unsigned decimal lexemes");
  need(BigInt(p.st_size)===BigInt(bytes)&&p.st_nlink==="1"&&(BigInt(p.st_mode)&61440n)===32768n,label+" ordinary one-link complete file");
 }
 function exact(raw,p,blob,label){
  need(typeof raw==="string",label+" complete UTF8 source");pin(p,label);
  const bytes=UTF8.encode(raw);need(same(id(bytes),p),label+" complete byte count and SHA256");
  need(/^[0-9a-f]{40}$/.test(blob)&&Git.gitBlob(bytes)===blob,label+" complete Git SHA1");return bytes;
 }
 function constants(value,expected,dynamic,label){
  fields(value,[...Object.keys(expected),...dynamic],label+" exact full schema");
  for(const [k,v]of Object.entries(expected))need(same(value[k],v),label+" complete fixed field "+k);
 }
 async function receive(collectionRaw,collectionOrigin,admission,P,readBlobRawString,onEvent){
  need(typeof readBlobRawString==="function"&&(onEvent===undefined||typeof onEvent==="function"),"complete immutable blob callback");
  need(P&&P.schema==="heptatorch.fixed-receipt-collection.host-profile.v1"&&["window2","bool0"].includes(P.profile_id),"one fixed source profile");
  const C=P.complete_relay_contract,W=C.windows[0],S=P.source_schema;
  fields(collectionOrigin,["blob_sha","bytes","sha256"],"whole actual collection origin");
  need(collectionOrigin.bytes<=C.limits.maximum_index_bytes,"bounded whole collection before parsing");
  exact(collectionRaw,{bytes:collectionOrigin.bytes,sha256:collectionOrigin.sha256},collectionOrigin.blob_sha,"entire actual collection");
  fields(admission,["relay_run","relay_attempt","relay_head","relay_job_key","source_lock","workflow"],"independently admitted actual relay context");
  need(Number.isSafeInteger(admission.relay_run)&&admission.relay_run>0&&Number.isSafeInteger(admission.relay_attempt)&&admission.relay_attempt>0&&/^[0-9a-f]{40}$/.test(admission.relay_head)&&typeof admission.relay_job_key==="string"&&admission.relay_job_key.length>0,"actual context cannot be null or predicted");
  pin(admission.source_lock,"actual source lock");pin(admission.workflow,"actual workflow");
  const expectedLock=P.source_pins["source-lock.json"],expectedWF=P.source_pins["workflow.yml"];
  need(same(admission.source_lock,{bytes:expectedLock.bytes,sha256:expectedLock.sha256})&&same(admission.workflow,{bytes:expectedWF.bytes,sha256:expectedWF.sha256}),"actual executing lock/workflow exactly fixed by host profile");
  const context={GITHUB_SHA:admission.relay_head,GITHUB_RUN_ID:String(admission.relay_run),GITHUB_RUN_ATTEMPT:String(admission.relay_attempt),GITHUB_JOB:admission.relay_job_key};
  function executing(v,label){need(same(v.current_context,context)&&same(v.complete_executing_source_lock,admission.source_lock)&&same(v.complete_executing_workflow,admission.workflow),label+" whole executing context/source identities");}
  const F=json(collectionRaw);
  constants(F,P.complete_collection_constant_fields,["complete_executing_source_lock","complete_executing_workflow","current_context","complete_transport_indexes","complete_combined_receipt_expanded_bytes"],"entire final collection");
  executing(F,"collection");
  need(Number.isSafeInteger(F.complete_combined_receipt_expanded_bytes)&&F.complete_combined_receipt_expanded_bytes>=0&&F.complete_combined_receipt_expanded_bytes<=C.limits.maximum_combined_expanded_bytes,"complete declared expansion bounded before ZIP allocation");
  need(Array.isArray(F.complete_transport_indexes)&&F.complete_transport_indexes.length===2,"both complete transport indexes required");
  const partitionRaw=[],partitionObjects=[],partitionOrigins=[],budgets=[],payloadRows=[],seenNames=new Set();
  let fullReceipt=null;
  for(let t=0;t<2;t++){
   const rec=F.complete_transport_indexes[t];
   fields(rec,["name","blob_sha","identity","transport_partition","complete_remote_readback","payload_text_bytes_excluding_indexes"],"entire partition reference "+t);
   pin(rec.identity,"partition whole identity "+t);
   need(rec.name==="transport-"+t+"/complete-index.json"&&rec.transport_partition===t&&rec.complete_remote_readback===true&&rec.identity.bytes<=C.limits.maximum_index_bytes,"exact full ordered partition locator "+t);
   need(Number.isSafeInteger(rec.payload_text_bytes_excluding_indexes)&&rec.payload_text_bytes_excluding_indexes>=0,"declared bounded payload sum "+t);
   const raw=await readBlobRawString(rec.blob_sha);exact(raw,rec.identity,rec.blob_sha,"whole actual partition "+t);
   const I=json(raw),plan=P.complete_partition_payload_plans[t];
   constants(I,P.complete_partition_constant_fields,["current_context","complete_executing_source_lock","complete_executing_workflow","transport_partition","complete_receipt","complete_payloads","complete_payload_count","complete_receipt_expanded_bytes","payload_text_bytes_excluding_indexes"],"complete partition "+t);
   executing(I,"partition "+t);need(same(I.transport_partition,plan.spec),"entire original transport coordinates "+t);
   need(I.complete_receipt_expanded_bytes===F.complete_combined_receipt_expanded_bytes,"consistent entire expansion across indexes "+t);
   if(t===0)fullReceipt=I.complete_receipt;else need(same(I.complete_receipt,fullReceipt),"entire repeated receipt object identical");
   need(Array.isArray(I.complete_payloads)&&I.complete_payload_count===plan.payload_names.length&&I.complete_payloads.length===plan.payload_names.length&&same(I.complete_payloads.map(x=>x.name),plan.payload_names),"all and only source-derived ordered partition payloads "+t);
   let total=0;
   for(const row of I.complete_payloads){
    fields(row,["name","blob_sha","identity","encoding","meaning","current_payload_physical"],"entire payload descriptor "+row.name);pin(row.identity,"payload identity "+row.name);
    need(!seenNames.has(row.name)&&/^[0-9a-f]{40}$/.test(row.blob_sha)&&typeof row.meaning==="string"&&row.meaning.length>0,"one full named payload with original semantics");seenNames.add(row.name);
    physical(row.current_payload_physical,row.identity.bytes,"original producer payload physical "+row.name);
    const isPart=P.complete_raw_ZIP_parts.some(x=>x.payload===row.name);
    need(row.encoding===(isPart?"canonical-base64-of-original-ZIP-binary":"utf-8-json"),"exact payload encoding "+row.name);
    need(row.identity.bytes<=(isPart?C.limits.maximum_base64_part_characters:C.limits.maximum_official_json_bytes),"finite source-defined whole payload bound");
    total+=row.identity.bytes;need(Number.isSafeInteger(total),"safe complete payload extent");
    payloadRows.push({...row,transport_partition:t});
   }
   need(total===I.payload_text_bytes_excluding_indexes&&total===rec.payload_text_bytes_excluding_indexes,"entire original declared payload sum "+t);
   const amount=total+rec.identity.bytes+(t===1?collectionOrigin.bytes:0);
   need(amount<=C.limits.maximum_total_payload_text_bytes,"every payload and whole indexes within this separate32MiB partition "+t);
   partitionRaw.push(raw);partitionObjects.push(I);partitionOrigins.push({blob_sha:rec.blob_sha,...rec.identity});
   budgets.push({partition:t,payload_text_bytes:total,complete_partition_index_bytes:rec.identity.bytes,complete_collection_index_bytes:t===1?collectionOrigin.bytes:0,complete_total_text_bytes:amount,maximum_total_text_bytes:C.limits.maximum_total_payload_text_bytes});
  }
  const receiptSpecial=P.profile_id==="bool0"?["original_global_export_failure_preserved","original_window1_received"]:["original_receipt_failure_preserved"];
  fields(fullReceipt,["window_index","artifact_id","job_id","whole_ZIP","original_download_physical_before","original_download_physical_after","complete_parts","complete_member_count","complete_expanded_bytes","complete_original_metadata","original_inventory_proof","original_member_physical_is_historical_only","qualification",...receiptSpecial],"whole complete original receipt");
  need(fullReceipt.window_index===W.index&&fullReceipt.artifact_id===W.artifact_id&&fullReceipt.job_id===W.job_id&&same(fullReceipt.whole_ZIP,W.zip),"exact original receipt whole identity and job");
  physical(fullReceipt.original_download_physical_before,W.zip.bytes,"complete original download physical");
  need(same(fullReceipt.original_download_physical_before,fullReceipt.original_download_physical_after)&&fullReceipt.original_member_physical_is_historical_only===true&&fullReceipt.qualification==="HOLD","original physical observation preserved separately");
  need(fullReceipt.complete_member_count===P.complete_expected_paths.length&&fullReceipt.complete_expanded_bytes===F.complete_combined_receipt_expanded_bytes&&same(fullReceipt.complete_original_metadata,P.complete_metadata_payload_references),"complete original members and metadata references");
  if(P.profile_id==="bool0")need(fullReceipt.original_global_export_failure_preserved===true&&fullReceipt.original_window1_received===false,"prior global failure and separate window1 unknown");
  else need(fullReceipt.original_receipt_failure_preserved===true,"original window2 failure not reclassified");
  need(Array.isArray(fullReceipt.complete_parts)&&fullReceipt.complete_parts.length===P.complete_raw_ZIP_parts.length,"all consecutive rawZIP parts");
  const rawParts=new Map(),payloadMap=new Map(payloadRows.map(r=>[r.name,r]));
  for(let i=0;i<fullReceipt.complete_parts.length;i++){
   const r=fullReceipt.complete_parts[i],expected=P.complete_raw_ZIP_parts[i],row=payloadMap.get(expected.payload);
   fields(r,["index","start","end","raw_identity","payload","blob_sha","base64_identity"],"full rawZIP part "+i);
   pin(r.raw_identity,"rawZIP part whole identity "+i);pin(r.base64_identity,"base64 whole identity "+i);
   need(r.index===expected.index&&r.start===expected.start&&r.end===expected.end&&r.payload===expected.payload&&r.raw_identity.bytes===expected.end-expected.start&&r.base64_identity.bytes===expected.base64_bytes,"entire fixed rawZIP geometry "+i);
   need(row&&r.blob_sha===row.blob_sha&&same(r.base64_identity,row.identity),"whole rawZIP part binds one complete payload "+i);
   rawParts.set(r.payload,r);
  }
  const zip=new Uint8Array(W.zip.bytes),JSONpayloads=Object.create(null),readbacks=[],actualBudget=[0,0];
  let copied=0;
  for(let ordinal=0;ordinal<payloadRows.length;ordinal++){
   const row=payloadRows[ordinal],raw=await readBlobRawString(row.blob_sha),bytes=exact(raw,row.identity,row.blob_sha,"complete payload "+row.name),part=rawParts.get(row.name);
   actualBudget[row.transport_partition]+=bytes.length;
   need(actualBudget[row.transport_partition]<=budgets[row.transport_partition].payload_text_bytes,"actual full payloads remain within preflight sum");
   if(part){
    need(raw.length===bytes.length&&bytes.length===4*Math.ceil(part.raw_identity.bytes/3)&&bytes.length<=900000,"whole canonical bounded base64 text");
    const decoded=codec.decodeBase64(raw);need(same(id(decoded),part.raw_identity),"complete rawZIP part bytes and SHA256 "+part.index);
    zip.set(decoded,part.start);copied+=decoded.length;
   }else JSONpayloads[row.name]=raw;
   readbacks.push({ordinal,name:row.name,transport_partition:row.transport_partition,blob_sha:row.blob_sha,identity:row.identity,encoding:row.encoding,complete_Git_SHA1_verified:true,complete_UTF8_SHA256_verified:true});
   if(onEvent)await onEvent({phase:"complete-payload",profile:P.profile_id,ordinal,name:row.name,identity:row.identity,payload_count:payloadRows.length});
  }
  need(actualBudget.every((n,i)=>n===budgets[i].payload_text_bytes)&&copied===W.zip.bytes&&same(id(zip),W.zip),"all rawZIP bytes reconstructed once and fixed complete SHA256");
  const source=json(JSONpayloads["relay-metadata/source-admission.json"]);
  fields(source,["schema","status","complete_sources","source_lock","complete_current_workflow","actual_context","original_ZIP_reader_unchanged","original_downloader_unchanged","archived_code_executed","native_executed","Torch_executed","qualification"],"complete actual relay source admission schema");
  need(source.schema===S+".source-admission.v1"&&source.status==="PASS_COMPLETE_RELAY_SOURCE_ONLY","complete actual source admission");
  need(same(Object.keys(source.complete_sources).sort(),Object.keys(P.complete_relay_source_lock.files).sort()),"every full source lock file appears");
  for(const [name,p]of Object.entries(P.complete_relay_source_lock.files)){
   const row=source.complete_sources[name];fields(row,["identity","physical"],"whole actual source file "+name);need(same(row.identity,p),"actual source whole bytes "+name);physical(row.physical,p.bytes,"actual source physical "+name);
  }
  for(const [row,p,label]of [[source.source_lock,admission.source_lock,"lock"],[source.complete_current_workflow,admission.workflow,"workflow"]]){
   fields(row,label==="lock"?["identity","physical"]:["path","identity","physical"],"whole source "+label);need(same(row.identity,p),"whole source "+label+" pin");physical(row.physical,p.bytes,"whole source "+label+" physical");
  }
  need(source.complete_current_workflow.path===C.workflow_path,"complete current workflow original path");
  need(same(source.actual_context,{GITHUB_REPOSITORY:C.repository,...context,GITHUB_WORKFLOW_REF:C.repository+"/"+C.workflow_path+"@refs/heads/"+C.receipt_branch}),"complete original current source execution context");
  need(source.original_ZIP_reader_unchanged===true&&source.original_downloader_unchanged===true&&source.archived_code_executed===false&&source.native_executed===false&&source.Torch_executed===false&&source.qualification==="HOLD","complete source-only execution boundaries");
  return{receipt:{schema:"heptatorch.fixed-receipt-collection.complete-Git-intake.v1",status:"PASS_COMPLETE_FIXED_ZIP_BINARY_AND_COLLECTION_BYTES_ONLY",profile_id:P.profile_id,complete_collection_origin:collectionOrigin,complete_partition_origins:partitionOrigins,actual_relay_admission:admission,complete_transport_budgets:budgets,complete_payload_readbacks:readbacks,complete_payload_count:payloadRows.length,complete_raw_ZIP_parts:fullReceipt.complete_parts.length,whole_original_ZIP:W.zip,complete_source_admission:U.identity(JSONpayloads["relay-metadata/source-admission.json"]),original_single32MiB_transport_passed:false,original_receipt_failure_reclassified:false,original_application_semantics_recomputed:false,qualification:"HOLD_INDEPENDENT_ZIP_AND_APPLICATION_ADMISSION"},complete_original_collection:F,complete_original_partitions:partitionObjects,complete_original_receipt:fullReceipt,complete_JSON_payloads:JSONpayloads,complete_payload_rows:payloadRows,zip_bytes:zip};
 }
 return Object.freeze({receive});
}
