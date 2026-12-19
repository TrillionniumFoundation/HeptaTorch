function createFixedReceiptCollectionZIPAdmission(createZIPReader,codec,UTF8,parseArraySink,U){
 "use strict";
 const need=(v,l)=>{if(!v)throw Error(l);};
 const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 const fields=(x,ks,l)=>need(x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),[...ks].sort()),l);
 const id=b=>({bytes:b.length,sha256:U.digest(b)}),eqbytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 function frozenCopy(value){if(value===null||typeof value!=="object")return value;const copy=Array.isArray(value)?value.map(frozenCopy):Object.fromEntries(Object.entries(value).map(([key,item])=>[key,frozenCopy(item)]));return Object.freeze(copy);}
 async function receive(P,intake,bindings,onMember,onEvent){
  need(typeof onMember==="function"&&(onEvent===undefined||typeof onEvent==="function"),"complete member callback required before any body decode");
  const zip=intake.zip_bytes,C=P.complete_relay_contract,W=C.windows[0],reader=createZIPReader(codec,UTF8,U),structure=reader.inspect(zip,P.ZIP_profile);
  need(structure.entries.length===P.complete_expected_paths.length&&structure.directories===0&&same(structure.entries.map(x=>x.name).sort(),[...P.complete_expected_paths].sort()),"all and only exact ordinary original ZIP members");
  need(structure.total_uncompressed_bytes===intake.complete_original_receipt.complete_expanded_bytes&&structure.total_uncompressed_bytes<=C.limits.maximum_combined_expanded_bytes,"entire independent actual ZIP expansion matches producer");
  function memberLimit(name,bytes,actual){
   if(bytes<=C.limits.maximum_receipt_member_bytes)return true;
   const expected=C.fixed_receipt_member_exceptions[name],known=P.complete_known_original_member_identities[name];
   return expected&&known&&same(C.fixed_receipt_member_exceptions_manifest,P.complete_original_body_contract.manifest)&&same(expected,known)&&expected.bytes===bytes&&(!actual||same(expected,actual));
  }
  for(const e of structure.entries)need(!e.directory&&memberLimit(e.name,e.uncompressed_bytes,null),"original ordinary member bound or exact fixed exception before inflation "+e.name);
  const structureRaw=intake.complete_JSON_payloads[P.complete_metadata_payload_references.structure],declared=new Map(),methods={};
  need(typeof structureRaw==="string","whole original Python ZIP structure");
  const parsed=parseArraySink(structureRaw,{arrayPaths:[["complete_central_order"]],maximumInputCharacters:P.limits.maximum_JSON_characters,maximumElementCharacters:P.limits.maximum_JSON_element_characters},(r,ctx)=>{
   const e=structure.entries[ctx.index];need(same(ctx.array_path,["complete_central_order"])&&e&&ctx.index===declared.size,"complete typed source directory order");
   fields(r,["name","central_index","central_offset","central_bytes","local","data_start","data_end","complete_local_extent","compressed","expanded","crc32","method","flags","mode","external_attributes","original_name_bytes_base64","complete_central_header_base64","complete_local_header_base64","complete_descriptor_base64","complete_uncompressed_identity"],"entire original central record");
   for(const [k,v]of Object.entries({name:e.name,central_index:e.ordinal,central_offset:e.central.offset,central_bytes:e.central.bytes,local:e.local.offset,data_start:e.data.offset,data_end:e.data.offset+e.data.bytes,complete_local_extent:e.complete_local_range.bytes,compressed:e.compressed_bytes,expanded:e.uncompressed_bytes,crc32:e.crc32,method:e.method,flags:e.flags,mode:e.external_attributes>>>16,external_attributes:e.external_attributes}))need(r[k]===v,"independent full ZIP field "+ctx.index+"/"+k);
   for(const [k,start,end]of [["complete_central_header_base64",e.central.offset,e.central.offset+e.central.bytes],["complete_local_header_base64",e.local.offset,e.data.offset],["complete_descriptor_base64",e.data.offset+e.data.bytes,e.local.offset+e.complete_local_range.bytes]])need(eqbytes(codec.decodeBase64(r[k]),zip.subarray(start,end)),"every original central/local/extra/comment/descriptor byte "+ctx.index+"/"+k);
   need(eqbytes(codec.decodeBase64(r.original_name_bytes_base64),UTF8.encode(e.name)),"entire original name bytes "+ctx.index);
   fields(r.complete_uncompressed_identity,["bytes","sha256"],"complete declared original member identity");
   need(r.complete_uncompressed_identity.bytes===e.uncompressed_bytes&&/^[0-9a-f]{64}$/.test(r.complete_uncompressed_identity.sha256)&&!declared.has(e.name),"one whole declared original member identity");
   declared.set(e.name,r.complete_uncompressed_identity);methods[String(e.method)]=(methods[String(e.method)]||0)+1;
  });
  const source=parsed.value,geo=source.geometry;
  fields(source,["schema","window_index","receipt_artifact","whole_ZIP","geometry","complete_central_order","complete_final_records_base64","complete_member_count","complete_expanded_bytes","method_counts","actual_CRC32_and_full_SHA_verified","all_original_name_extra_comment_and_header_bytes_preserved","archived_code_executed","native_executed","Torch_executed","qualification"],"entire original Python ZIP readback schema");
  need(source.schema===P.source_schema+".complete-original-ZIP-structure.v1"&&source.window_index===W.index&&source.receipt_artifact===W.artifact_id&&same(source.whole_ZIP,W.zip)&&source.complete_central_order===null&&declared.size===structure.entries.length,"complete original Python readback identity");
  need(source.complete_member_count===structure.entries.length&&source.complete_expanded_bytes===structure.total_uncompressed_bytes&&source.actual_CRC32_and_full_SHA_verified===true&&source.all_original_name_extra_comment_and_header_bytes_preserved===true&&same(source.method_counts,methods),"entire independent directory population and method census");
  need(source.archived_code_executed===false&&source.native_executed===false&&source.Torch_executed===false&&source.qualification==="HOLD","whole source-produced structure qualification boundary");
  need(geo.bytes===zip.length&&geo.entries===structure.entries.length&&geo.central_offset===structure.central.offset&&geo.central_bytes===structure.central.bytes&&geo.central_end===structure.central.offset+structure.central.bytes&&geo.final_end_record===structure.EOCD.offset&&geo.final_comment_bytes===structure.EOCD.bytes-22&&geo.all_physical_ZIP_bytes_accounted_for===true,"entire source directory geometry matches independent original bytes");
  need(eqbytes(codec.decodeBase64(source.complete_final_records_base64),zip.subarray(geo.central_end)),"all ZIP64/EOCD/final comment bytes through exact EOF");
  const receipts=[];let total=0,preknown=0;
  for(let ordinal=0;ordinal<structure.entries.length;ordinal++){
   const value=reader.member(zip,structure,ordinal),r=value.receipt,bytes=value.bytes;
   need(same(r.expanded,declared.get(r.name))&&memberLimit(r.name,bytes.length,r.expanded),"actual entire CRC/SHA member equals original producer and exact size exception");
   const expected=P.complete_known_original_member_identities[r.name];
   if(expected){need(same(expected,r.expanded),"complete independently preknown original member "+r.name);preknown++;}
   const expectedMemberBytes=r.expanded.bytes,expectedMemberSHA256=r.expanded.sha256;
   const observed=frozenCopy({profile_id:P.profile_id,window:W.index,...r,expanded:{bytes:expectedMemberBytes,sha256:expectedMemberSHA256}});
   bindings.onMember(observed,bytes);
   await onMember(frozenCopy(observed),bytes);
   need(bytes.length===expectedMemberBytes&&U.digest(bytes)===expectedMemberSHA256,"callback preserves complete expanded original bytes "+r.name);
   total+=bytes.length;need(Number.isSafeInteger(total)&&total<=C.limits.maximum_combined_expanded_bytes,"complete decoded member total within actual384MiB");
   receipts.push({...observed,complete_bytes_delivered_to_callback:true,callback_storage_claim_independently_verified:false});
   if(onEvent)await onEvent({phase:"complete-original-member",profile:P.profile_id,ordinal,name:r.name,identity:frozenCopy(observed.expanded),complete_member_count:structure.entries.length});
  }
  need(receipts.length===P.complete_expected_paths.length&&total===structure.total_uncompressed_bytes&&preknown===Object.keys(P.complete_known_original_member_identities).length,"all exact full original members/preknown pins consumed");
  need(same(id(zip),W.zip),"entire original ZIP remains byte-identical after all decode callbacks");
  return{schema:"heptatorch.fixed-receipt-collection.independent-ZIP-admission.v1",status:"PASS_ALL_FIXED_ORIGINAL_ZIP_AND_MEMBER_BYTES_ONLY",profile_id:P.profile_id,whole_original_ZIP:W.zip,complete_member_count:receipts.length,complete_expanded_bytes:total,complete_preknown_original_identities:preknown,complete_structure:structure,complete_member_receipts:receipts,complete_original_source_structure:U.identity(structureRaw),complete_source_directory_array_sink:{receipt:parsed.array_sink,stats:parsed.stats,offset_unit:"UTF16_characters_not_bytes",complete_raw_text_preserved:true,callback_returns:"undefined"},all_original_central_local_name_extra_comment_descriptor_and_final_bytes_equal:true,all_actual_member_CRC32_and_whole_SHA256_verified:true,complete_original_body_bytes_delivered:true,callback_storage_claim_independently_verified:false,original_window1_own_receipt_received:false,original_application_semantics_recomputed:false,original_failure_reclassified:false,Python_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,qualification:"HOLD_APPLICATION_SEMANTIC_ADMISSION"};
 }
 return Object.freeze({receive});
}
