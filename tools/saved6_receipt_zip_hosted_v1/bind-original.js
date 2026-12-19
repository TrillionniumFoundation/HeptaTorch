function createSaved6ReceiptOriginalBindings(codec,UTF8,parseLosslessJSON,U) {
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 const same=(a,b)=>{const c=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(c):Object.fromEntries(Object.keys(x).sort().map(k=>[k,c(x[k])])):x;return JSON.stringify(c(a))===JSON.stringify(c(b));};
 const equalBytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 const id=b=>({bytes:b.length,sha256:U.digest(b)}),parse=s=>parseLosslessJSON(s).value;
 function prepare(writerRaw,profilesRaw,JSONpayloads) {
  need(same(U.identity(writerRaw),{bytes:108283,sha256:"90ee7e9e16b4ddd8ab7aa622a41afcb06c08aa464a0b2e577a8e206fd0e7bfe3"}),"complete fixed original writer");
  need(same(U.identity(profilesRaw),{bytes:1488020,sha256:"799d2474e0443af0d7a91313cd9fbe0afddccde8e84ad9e8185a6f9c9b3941c0"}),"complete fixed two source profiles");
  const W=JSON.parse(writerRaw),C=JSON.parse(W.complete_contract),profiles=JSON.parse(profilesRaw).profiles,states=[],observations=[];
  let partChecks=0;
  function parts(raw,rows,prefix,label){
   const expected=Math.max(1,Math.ceil(raw.length/C.limits.maximum_part_bytes));need(Array.isArray(rows)&&rows.length===expected,label+" complete original part count");
   let at=0,encoded=0;
   for(let i=0;i<rows.length;i++){
    const r=rows[i],end=Math.min(raw.length,at+C.limits.maximum_part_bytes),value=raw.subarray(at,end);
    need(same(Object.keys(r).sort(),["index","start","end","member","identity","compressed_identity","chunk_count","encoded_characters"].sort()),label+" complete original part fields");
    need(r.index===i&&r.start===at&&r.end===end&&r.member===prefix+"/part-"+String(i).padStart(4,"0")+".bin",label+" exact complete original part order/path");
    need(same(id(value),r.identity)&&value.length<=C.limits.maximum_original_stream_bytes,label+" entire original raw part identity");
    need(Number.isSafeInteger(r.compressed_identity.bytes)&&r.compressed_identity.bytes>=6&&/^[0-9a-f]{64}$/.test(r.compressed_identity.sha256),label+" complete recorded original zlib identity");
    need(r.encoded_characters===4*Math.ceil(r.compressed_identity.bytes/3)&&r.chunk_count===Math.ceil(r.encoded_characters/C.limits.chunk_characters),label+" unchanged original encoded length/chunk metadata");
    encoded+=r.encoded_characters;at=end;partChecks++;
   }
   need(at===raw.length,label+" complete raw EOF");return encoded;
  }
  for(let i=0;i<2;i++){
   const prefix="window-"+i+"/",profile=profiles[i],oldWindow=C.complete_body_windows[i],raws={
    inventory:JSONpayloads[prefix+"original-inventory.json"],
    root:JSONpayloads[prefix+"original-inventory-root.json"],
    result:JSONpayloads[prefix+"original-result.json"]
   };
   need(Object.values(raws).every(x=>typeof x==="string"),"all three complete original metadata strings "+i);
   const inventory=parse(raws.inventory),root=parse(raws.root),result=parse(raws.result),expectedNames=[...profile.expected_metadata_files.slice(0,21),...profile.complete_expected_paths.slice(24)];
   need(inventory.schema==="heptatorch.saved6-native22.application-body-window.complete-export.v1"&&inventory.status==="COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT_PLAN"&&inventory.scope==="body"&&same(inventory.window,oldWindow),"complete original inventory kind and fixed window "+i);
   need(inventory.file_count===2069&&inventory.files.length===2069&&same(inventory.files.map(x=>x.path),expectedNames),"whole original2069-file export order "+i);
   need(same(inventory.selected_original_members,expectedNames.filter(x=>x.startsWith("selected/")).map(x=>x.slice(9))),"complete original selected path array "+i);
   for(const obj of [inventory,root,result]){
    for(const [key,value]of [["original_run",C.run_id],["original_job",C.job_id],["original_head",C.run_head],["original_artifact",C.artifact_id],["whole_original_manifest",C.manifest],["whole_original_selection",C.fixed_actual_selection]])need(same(obj[key],value),"original body tuple/whole identity "+i+"/"+key);
   }
   need(inventory.original_attempt===1&&inventory.original_archive_member_count===C.original_file_count&&same(inventory.whole_original_ZIP,C.zip)&&same(inventory.whole_original_XZ,C.archive)&&same(inventory.limits,C.limits),"all original inventory source/budget fields "+i);
   for(const obj of [inventory,result])for(const key of ["archived_code_executed","native_executed","Torch_executed","all_original_report_windows_received"])need(obj[key]===false,"original immutable receipt boundary "+i+"/"+key);
   need(inventory.original_reports_truncated===false&&inventory.original_bytes_changed===false&&inventory.qualification==="HOLD","original report bytes and qualification retained "+i);
   need(root.schema==="heptatorch.saved6-native22.complete-inventory-byte-root.v1"&&root.status==="COMPLETE_ORIGINAL_WINDOW_INVENTORY_BYTE_ROOT"&&root.scope==="body"&&same(root.window,oldWindow)&&same(root.inventory,U.identity(raws.inventory))&&root.complete_exported_files===2069&&root.all_original_inventory_bytes_preserved===true&&root.qualification==="HOLD","whole original inventory root "+i);
   need(root.part_count===root.parts.length,"complete original inventory part census "+i);
   const inventoryEncoded=parts(UTF8.encode(raws.inventory),root.parts,"saved6-native22-application-reports/window-"+i+"/body/inventory","window"+i+" inventory");
   need(result.schema==="heptatorch.saved6-native22.application-report-window.result.v1"&&result.status==="PASS_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW_BYTES_ONLY"&&!("failure"in result)&&result.window_index===i&&same(result.window,oldWindow),"complete actual original successful receipt result "+i);
   need(result.original_failure_reclassified===false&&result.original_qualification_recomputed===false&&result.qualification==="HOLD"&&result.actual_native_ELF_bytes_exported===false&&result.compiler_executed===false,"original failures and native qualification not reassigned "+i);
   need(result.original_XZ_decoded===true&&result.selected_original_report_bodies_received===true&&result.original_application_report_received===expectedNames.includes("selected/application/report.json")&&result.selected_file_count===2048&&result.selected_total_bytes===oldWindow.file_bytes,"only complete originally received window "+i);
   need(same(result.whole_original_ZIP,C.zip)&&same(result.whole_original_XZ,C.archive)&&result.complete_original_archive_members===C.original_file_count,"complete original archive identity and member count recorded "+i);
   const exported=result.complete_export;
   need(same(exported.inventory,U.identity(raws.inventory))&&same(exported.inventory_root,U.identity(raws.root))&&exported.inventory_parts===root.parts.length&&exported.complete_files===2069&&exported.complete_original_selected_files===2048&&exported.complete_parts===inventory.files.reduce((n,r)=>n+r.part_count,0)&&exported.scope==="body"&&same(exported.window,oldWindow),"complete original result-to-inventory binding "+i);
   need(Number.isSafeInteger(exported.encoded_characters)&&exported.encoded_characters>0&&exported.encoded_characters<=C.limits.maximum_encoded_characters,"original recorded encoded-character gate "+i);
   const records=new Map();for(let ordinal=0;ordinal<inventory.files.length;ordinal++){const row=inventory.files[ordinal];need(row.ordinal===ordinal&&row.complete_original_bytes_preserved===true&&row.byte_encoding==="raw"&&row.part_count===row.parts.length,"each whole original file descriptor "+i+"/"+ordinal);need(same(Object.keys(row.physical).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&Object.values(row.physical).every(v=>typeof v==="string"),"all historical physical fields preserved "+i+"/"+ordinal);records.set(row.path,row);}
   states.push({profile,oldWindow,raws,inventory,root,result,exported,records,seen:new Set(),observedBytes:0,originalFiles:0,encodedFromFiles:0,inventoryEncoded});
  }
  function onMember(receipt,bytes){
   need(receipt.window===0||receipt.window===1,"only exact member window");
   const state=states[receipt.window],i=receipt.window,name=receipt.name;
   need(bytes instanceof Uint8Array&&same(receipt.expanded,id(bytes)),"whole supplied expanded bytes");
   need(!state.seen.has(name)&&state.profile.complete_expected_paths.includes(name),"every original member once");state.seen.add(name);
   const row=state.records.get(name);
   let originalParts=0;
   if(row){
    need(same(receipt.expanded,row.identity),"actual entire member equals original inventory "+i+"/"+name);
    originalParts=row.parts.length;
    state.encodedFromFiles+=parts(bytes,row.parts,"saved6-native22-application-reports/window-"+i+"/body/files/"+String(row.ordinal).padStart(4,"0"),i+"/"+name);
    state.observedBytes+=bytes.length;state.originalFiles++;
   }else{
    const field={"body-export-inventory.json":"inventory","body-export-inventory-root.json":"root","result.json":"result"}[name];
    need(field&&equalBytes(bytes,UTF8.encode(state.raws[field])),"same complete original ZIP metadata and Git-relayed bytes "+i+"/"+name);
   }
   observations.push({window:i,name,expanded:receipt.expanded,crc32:receipt.crc32,complete_original_inventory_identity_matched:!!row,complete_original_raw_parts_verified:originalParts,original_physical_fields_reused:false});
  }
  function finish(host,zipBytes){
   need(host.status==="PASS_FIXED_TWO_RECEIPT_ZIPS_COMPLETE_BYTES_ONLY"&&host.complete_windows.length===2&&host.decoded_members===4144,"entire independent host ZIP decode required");
   const directoryComparisons=[],windowResults=[];
   for(let i=0;i<2;i++){
    const state=states[i],h=host.complete_windows[i],structure=h.complete_structure,raw=JSONpayloads["window-"+i+"/complete-ZIP-structure.json"],relay=parse(raw),zip=zipBytes[i];
    need(state.seen.size===2072&&state.originalFiles===2069&&state.observedBytes===state.inventory.complete_bytes&&state.observedBytes===state.root.complete_raw_report_bytes&&state.observedBytes===state.exported.complete_bytes,"complete original byte inventory consumed "+i);
    need(state.observedBytes+U.identity(state.raws.inventory).bytes+U.identity(state.raws.root).bytes<=C.limits.maximum_total_export_bytes,"original whole raw-byte bound "+i);
    const recordedRootEncoded=state.exported.encoded_characters-state.encodedFromFiles-state.inventoryEncoded;
    need(Number.isSafeInteger(recordedRootEncoded)&&recordedRootEncoded>0&&recordedRootEncoded%4===0,"recorded original root compressed stream contribution "+i);
    need(relay.schema==="heptatorch.saved6-receipt-zip-relay.complete-original-ZIP-structure.v1"&&relay.window_index===i&&relay.receipt_artifact===state.profile.artifact_id&&same(relay.whole_ZIP,structure.whole),"complete original Python ZIP readback identity "+i);
    need(relay.complete_member_count===2072&&relay.complete_expanded_bytes===structure.total_uncompressed_bytes&&relay.actual_CRC32_and_full_SHA_verified===true&&relay.all_original_name_extra_comment_and_header_bytes_preserved===true,"complete expanded ZIP readback population "+i);
    const geo=relay.geometry;
    need(geo.bytes===zip.length&&geo.entries===2072&&geo.central_offset===structure.central.offset&&geo.central_bytes===structure.central.bytes&&geo.central_end===structure.central.offset+structure.central.bytes&&geo.final_end_record===structure.EOCD.offset&&geo.final_comment_bytes===structure.EOCD.bytes-22&&geo.all_physical_ZIP_bytes_accounted_for===true,"all complete ZIP central/trailer coordinates "+i);
    need(equalBytes(codec.decodeBase64(relay.complete_final_records_base64),zip.subarray(geo.central_end)),"all original final record bytes including complete EOF "+i);
    need(relay.complete_central_order.length===2072,"complete source-reader central order "+i);
    const memberMap=new Map(h.complete_member_receipts.map(r=>[r.name,r])),methods={};
    for(let ordinal=0;ordinal<structure.entries.length;ordinal++){
     const r=relay.complete_central_order[ordinal],e=structure.entries[ordinal],m=memberMap.get(e.name);
     for(const [key,value]of Object.entries({name:e.name,central_index:e.ordinal,central_offset:e.central.offset,central_bytes:e.central.bytes,local:e.local.offset,data_start:e.data.offset,data_end:e.data.offset+e.data.bytes,complete_local_extent:e.complete_local_range.bytes,compressed:e.compressed_bytes,expanded:e.uncompressed_bytes,crc32:e.crc32,method:e.method,flags:e.flags,mode:e.external_attributes>>>16,external_attributes:e.external_attributes}))need(r[key]===value,"independent complete ZIP field "+i+"/"+ordinal+"/"+key);
     for(const [key,start,end]of [["complete_central_header_base64",e.central.offset,e.central.offset+e.central.bytes],["complete_local_header_base64",e.local.offset,e.data.offset],["complete_descriptor_base64",e.data.offset+e.data.bytes,e.local.offset+e.complete_local_range.bytes]])need(equalBytes(codec.decodeBase64(r[key]),zip.subarray(start,end)),"every original raw ZIP header/descriptor byte "+i+"/"+ordinal+"/"+key);
     need(equalBytes(codec.decodeBase64(r.original_name_bytes_base64),UTF8.encode(e.name))&&same(r.complete_uncompressed_identity,m.expanded),"every original name byte and independent expanded whole identity "+i+"/"+ordinal);
     methods[String(e.method)]=(methods[String(e.method)]||0)+1;
    }
    need(same(methods,relay.method_counts),"complete actual method population "+i);
    directoryComparisons.push({window:i,complete_relay_structure:U.identity(raw),entries:2072,all_central_fields_equal:true,all_local_central_name_header_and_descriptor_bytes_equal:true,all_final_record_bytes_equal:true,all_expanded_member_identities_equal:true,method_counts:methods});
    windowResults.push({window:i,complete_original_inventory:U.identity(state.raws.inventory),complete_original_inventory_root:U.identity(state.raws.root),complete_original_result:U.identity(state.raws.result),complete_original_files:state.originalFiles,complete_original_file_bytes:state.observedBytes,complete_original_recorded_encoded_characters:state.exported.encoded_characters,recorded_root_encoded_characters_not_independently_decompressed:recordedRootEncoded,original_limits:C.limits,original_qualification:"HOLD",original_full_log_chunk_streams_received:false});
   }
   need(observations.length===4144,"all complete original member bindings once");
   return{schema:"heptatorch.saved6-receipt-ZIPs.complete-original-file-binding-review.v1",status:"PASS_COMPLETE_ORIGINAL_RECEIPT_BYTES_AND_INVENTORY_BINDINGS_ONLY",complete_windows:windowResults,complete_directory_crosschecks:directoryComparisons,complete_member_observations:observations,complete_original_raw_part_hashes_verified:partChecks,complete_member_count:4144,original_window2_received:false,all_original_report_windows_received:false,original_global_selection_failures:["original_member_bytes","selected_file_count"],original_application_semantics_recomputed:false,original_qualification_recomputed:false,original_failure_reclassified:false,original_log_compressed_chunk_streams_received:false,original_physical_observations_reused:false,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_APPLICATION_REPORT_SEMANTICS"};
  }
  return Object.freeze({onMember,finish});
 }
 return Object.freeze({prepare});
}
