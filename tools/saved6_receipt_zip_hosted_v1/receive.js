async function receiveSaved6FixedReceiptPackage(packet,readBlobRawString,onEvent,onMember) {
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 need(packet&&packet.schema==="heptatorch.saved6-fixed-receipt-host.execution-inputs.v1"&&typeof readBlobRawString==="function","complete exact execution inputs and immutable raw reader");
 need(packet.actual&&packet.actual.index_origin&&packet.actual.relay_admission,"actual complete fixed relay index/context required; source-only pending cannot execute");
 need(onEvent===undefined||typeof onEvent==="function","optional complete phase observer");
 need(onMember===undefined||typeof onMember==="function","optional complete raw-member observer");
 const pins=packet.dependencies,keys=["identity","utf8","strict_json","codec","zip_reader","git_identity","intake","pair_decoder","original_bindings","profiles","writer"];
 need(pins&&JSON.stringify(Object.keys(pins))===JSON.stringify(keys),"complete ordered frozen dependency population");
 const first=await readBlobRawString(pins.identity.blob_sha),U=new Function(first)(),sources={},sourceReadbacks=[];
 for(const key of keys){
  const pin=pins[key];need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete source pin "+key);
  const raw=key==="identity"?first:await readBlobRawString(pin.blob_sha);
  need(typeof raw==="string","complete immutable UTF8 source "+key);
  const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"entire immutable dependency "+key);
  sources[key]=raw;sourceReadbacks.push({key,...pin});
 }
 const UTF8=new Function(sources.utf8+"\nreturn createStrictUtf8;")()(),parseJSON=new Function(sources.strict_json)();
 const factory=source=>new Function("return ("+source+");")();
 const codec=factory(sources.codec)(),Git=factory(sources.git_identity)(UTF8),core=factory(sources.zip_reader);
 for(const row of sourceReadbacks)need(Git.gitBlob(UTF8.encode(sources[row.key]))===row.blob_sha,"entire immutable dependency Git SHA1 "+row.key);
 const intake=factory(sources.intake)(codec,UTF8,parseJSON,Git,U),pair=factory(sources.pair_decoder)(core,codec,UTF8,U),bindingsFactory=factory(sources.original_bindings)(codec,UTF8,parseJSON,U);
 const indexRaw=await readBlobRawString(packet.actual.index_origin.blob_sha);
 const received=await intake.receive(indexRaw,packet.actual.index_origin,packet.actual.relay_admission,readBlobRawString,onEvent);
 const binding=bindingsFactory.prepare(sources.writer,sources.profiles,received.complete_JSON_payloads);
 const decoded=await pair.receive(received.zip_bytes,sources.profiles,async(receipt,bytes)=>{
  binding.onMember(receipt,bytes);
  if(onMember)await onMember(receipt,bytes);
 },onEvent);
 const original=binding.finish(decoded,received.zip_bytes);
 return{schema:"heptatorch.saved6-fixed-receipt-host.complete-execution.v1",status:"PASS_COMPLETE_FIXED_RECEIPT_ZIP_BYTES_AND_ORIGINAL_INVENTORIES_ONLY",complete_execution_dependency_readbacks:sourceReadbacks,complete_actual_index:received.complete_original_index,complete_Git_transport_receipt:received.receipt,complete_ZIP_member_receipt:decoded,complete_original_inventory_binding_receipt:original,original_ZIP_window_count:2,original_members_fully_decoded:4144,original_window2_received:false,all_original_report_windows_received:false,original_application_semantics_recomputed:false,original_qualification_recomputed:false,original_failure_reclassified:false,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"HOLD_PENDING_COMPLETE_APPLICATION_REPORT_REVIEW"};
}
