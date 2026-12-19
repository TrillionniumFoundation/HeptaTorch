async function receiveSaved6ManifestActual(packet, completeSources, official, adapters) {
 "use strict";
 const need=(ok,why)=>{if(!ok)throw Error("Saved6 actual persistence: "+why);};
 need(typeof adapters.createTextBlob==="function"&&typeof adapters.readTextBlob==="function","only immutable blob create/read capabilities");
 const U=new Function(completeSources["primitives/identity.js"])();
 const identity=x=>typeof x==="string"?U.identity(x):{bytes:x.length,sha256:U.digest(x)};
 const withoutIdentity={...completeSources};delete withoutIdentity["primitives/identity.js"];
 need(U.identity(completeSources["primitives/identity.js"]).sha256===packet.identity_provider.sha256
  &&U.identity(completeSources["primitives/identity.js"]).bytes===packet.identity_provider.bytes,"complete fixed identity provider");
 const parse=new Function(completeSources["primitives/strict-json.js"])();
 const codec=new Function(completeSources["primitives/codec.js"])();
 const utf8=new Function(completeSources["primitives/strict-utf8.js"]+"\nreturn createStrictUtf8;")()();
 const chunks=new Function(completeSources["primitives/original-chunk-receiver.js"]+"\nreturn createShort32FailureReceiver;")()(identity,codec,parse,null);
 const host=new Function(packet.complete_transport_source+"\nreturn createSaved6ManifestTransport;")()(identity,chunks,parse,utf8,packet.complete_profile);
 const audit=new Function(packet.complete_metadata_audit_source+"\nreturn auditSaved6ManifestMetadata;")();
 const source=host.admitSources(withoutIdentity);
 function b64(bytes){
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];let text="";
  for(let n=0;n<bytes.length;n+=3){const left=bytes.length-n,a=bytes[n],b=left>1?bytes[n+1]:0,c=left>2?bytes[n+2]:0;
   text+=alphabet[a>>>2]+alphabet[((a&3)<<4)|(b>>>4)]+(left>1?alphabet[((b&15)<<2)|(c>>>6)]:"=")+(left>2?alphabet[c&63]:"=");
   if(text.length>=16384){out.push(text);text="";}
  }if(text)out.push(text);return out.join("");
 }
 async function freeze(path,raw){
  const sha=await adapters.createTextBlob(raw);need(typeof sha==="string"&&/^[0-9a-f]{40}$/.test(sha),"real immutable Git blob locator");
  const back=await adapters.readTextBlob(sha);need(typeof back==="string"&&back===raw,"entire remote byte-for-byte UTF-8 envelope readback");
  return {path,blob_sha:sha,...identity(raw),encoding:"utf-8",whole_remote_readback_equal:true};
 }
 const prefix="reports/saved6_native22_application_manifest_receive_v1/actual-50458661266/resume-attempt2/";
 const priorRaw=packet.complete_resume_checkpoint_raw,priorPin=packet.resume_checkpoint_pin;
 need(typeof priorRaw==="string"&&identity(priorRaw).bytes===priorPin.bytes&&identity(priorRaw).sha256===priorPin.sha256&&priorPin.blob_sha==="e6b5ee5262c75bb01866add140d66f5488257445","whole fixed original checkpoint received after its first tool read failure");
 const prior=parse(priorRaw).value;
 need(prior.schema==="heptatorch.saved6.manifest-actual-persistence-checkpoint.v1"&&prior.status==="RECEIVING_COMPLETE_ORIGINAL_METADATA"&&JSON.stringify(prior.receiving)===JSON.stringify(packet.complete_profile.receiving)&&JSON.stringify(prior.complete_source_admission)===JSON.stringify(source),"same original receiving and complete unchanged source admission");
 need(JSON.stringify(prior.official_input_identities)===JSON.stringify(Object.fromEntries(Object.entries(official).map(([k,v])=>[k,v.identity]))),"same complete official and whole log inputs");
 need(Array.isArray(prior.completed_original_parts)&&prior.completed_original_parts.length===37,"exactly37 original complete remotely read-back parts");
 const reused=new Map();for(const row of prior.completed_original_parts){const key=row.ordinal+":"+row.index;need(!reused.has(key)&&row.whole_remote_readback_equal===true&&row.envelope.whole_remote_readback_equal===true&&/^[0-9a-f]{40}$/.test(row.envelope.blob_sha),"unique actual prior whole-byte receipt");reused.set(key,row);}
 let reusedCount=0;
 const stored=[],checkpoints=[];let latest=null;
 const state={schema:"heptatorch.saved6.manifest-actual-persistence-checkpoint.v1",
  receiving:packet.complete_profile.receiving,status:"RECEIVING_COMPLETE_ORIGINAL_METADATA",
  complete_source_admission:source,official_input_identities:Object.fromEntries(Object.entries(official).map(([k,v])=>[k,v.identity])),
  completed_original_parts:stored,transport_result:null,source_or_transport_failure:null,
  original_application_rerun:false,native_rerun:false,Torch_rerun:false,qualification:"HOLD"};
 async function checkpoint(event){
  state.last_completed_event=event;
  const raw=JSON.stringify(state,null,2)+"\n";
  latest=await freeze(prefix+"checkpoints/checkpoint-"+String(checkpoints.length).padStart(4,"0")+".json",raw);
  checkpoints.push(latest);
  if(adapters.onCheckpoint)await adapters.onCheckpoint({event,checkpoint:latest,completed_parts:stored.length});
 }
 async function persistPart(meta,bytes){
  need(identity(bytes).bytes===meta.identity.bytes&&identity(bytes).sha256===meta.identity.sha256,"whole accepted original payload identity before write");
  const encoded=b64(bytes),decoded=codec.decodeBase64(encoded);
  need(identity(decoded).bytes===meta.identity.bytes&&identity(decoded).sha256===meta.identity.sha256,"complete original part base64 custody roundtrip");
  const envelope={schema:"heptatorch.saved6.complete-original-metadata-byte-envelope.v1",
   original_file:meta.file,original_file_ordinal:meta.ordinal,original_part_index:meta.index,
   original_start:meta.start,original_end:meta.end,complete_identity:meta.identity,encoding:"base64",base64:encoded};
  const path=prefix+"raw-parts/"+(meta.ordinal<0?"inventory":String(meta.ordinal).padStart(4,"0"))+"/part-"+String(meta.index).padStart(4,"0")+".base64.json";
  const raw=JSON.stringify(envelope,null,2)+"\n",oldRow=reused.get(meta.ordinal+":"+meta.index);
  if(oldRow){
   need(oldRow.file===meta.file&&oldRow.ordinal===meta.ordinal&&oldRow.index===meta.index&&oldRow.start===meta.start&&oldRow.end===meta.end&&oldRow.identity.bytes===meta.identity.bytes&&oldRow.identity.sha256===meta.identity.sha256,"same decoded original byte interval as prior successful receipt");
   const encodedIdentity=identity(raw);need(encodedIdentity.bytes===oldRow.envelope.bytes&&encodedIdentity.sha256===oldRow.envelope.sha256,"entire rederived envelope equals previously remote-read-back immutable envelope");
   const record={...oldRow,reused_prior_complete_remote_readback:true};stored.push(record);reusedCount++;return record;
  }
  const pin=await freeze(path,raw);
  const record={file:meta.file,ordinal:meta.ordinal,index:meta.index,start:meta.start,end:meta.end,identity:meta.identity,
   envelope:pin,whole_remote_readback_equal:true};
  stored.push(record);await checkpoint({status:"RAW_ORIGINAL_PART_FULLY_SAVED_AND_READ_BACK",ordinal:meta.ordinal,index:meta.index,identity:meta.identity,envelope:pin});
  return record;
 }
 let result;
 try{
  await checkpoint({status:"COMPLETE_SOURCE_ADMITTED_RECEIVE_NOT_YET_CALLED"});
  result=await host.receive(official,persistPart,audit);
  need(reusedCount===37,"every prior complete original part revalidated exactly once");
  state.transport_result={status:result.status,file_count:result.file_count,
   complete_original_bytes:result.complete_original_bytes,complete_part_count:result.complete_part_count,
   original_chunk_count:result.original_chunk_count,original_encoded_characters:result.original_encoded_characters};
  state.status="PASS_COMPLETE_ORIGINAL_MANIFEST_METADATA_ONLY";
  const raw=JSON.stringify(result,null,2)+"\n",bytes=utf8.encode(raw),receiptParts=[];
  for(let index=0,start=0;start<bytes.length;index++,start+=900000){
   const part=bytes.subarray(start,Math.min(bytes.length,start+900000));
   receiptParts.push(await persistPart({file:"complete-host-receipt.json",ordinal:17,index,start,end:start+part.length,identity:identity(part)},part));
  }
  const receiptIndex={schema:"heptatorch.saved6.complete-host-receipt-index.v1",identity:identity(bytes),parts:receiptParts};
  const receiptIndexPin=await freeze(prefix+"complete-host-receipt-index.json",JSON.stringify(receiptIndex,null,2)+"\n");
  state.complete_host_receipt_index=receiptIndexPin;
  await checkpoint({status:"COMPLETE_STRICT_HOST_RECEIPT_FROZEN",identity:identity(bytes),index:receiptIndexPin});
  const custody={schema:"heptatorch.saved6.manifest-actual-whole-custody.v1",status:"PASS_COMPLETE_ORIGINAL_MANIFEST_METADATA_ONLY",
   receiving:packet.complete_profile.receiving,complete_host_receipt:receiptIndex,complete_host_receipt_index:receiptIndexPin,
   complete_original_file_count:result.file_count,complete_original_bytes:result.complete_original_bytes,
   resume_from_complete_checkpoint:priorPin,reused_original_parts_with_prior_complete_remote_readback:reusedCount,
   prior_tool_storage_failure_preserved:packet.prior_tool_storage_failure_pin,strict_transport_and_metadata_audit_unchanged:true,
   complete_original_part_count:result.complete_part_count,complete_raw_parts:stored,
   complete_final_checkpoint:latest,complete_checkpoints:checkpoints,
   all_original_metadata_saved:true,all_original_parts_remote_readback_equal:true,
   original_XZ_decoded:false,original_application_report_bodies_received:false,
   native_executed:false,Torch_executed:false,qualification:"HOLD"};
  const custodyPin=await freeze(prefix+"complete-custody.json",JSON.stringify(custody,null,2)+"\n");
  return {custody,custody_pin:custodyPin,summary:{status:custody.status,files:result.file_count,
   original_bytes:result.complete_original_bytes,manifest:result.complete_metadata_audit.whole_original_manifest,
   selection:result.complete_metadata_audit.complete_actual_selection,qualification:"HOLD"}};
 }catch(error){
  state.status=state.transport_result!==null?"STRICT_MANIFEST_RECEIPT_PASSED_FINAL_PERSISTENCE_FAILURE":"RECEIVING_OR_PART_PERSISTENCE_FAILURE_PRESERVED";
  state.source_or_transport_failure={type:error?.name||"Error",message:String(error),stack:error?.stack||null};
  await checkpoint({status:"ACTUAL_FAILURE_PRESERVED_AFTER_LAST_COMPLETE_PART"});
  const raw=JSON.stringify(state,null,2)+"\n",failurePin=await freeze(prefix+"failure.json",raw);
  return {status:state.status,failure_pin:failurePin,complete_error:state.source_or_transport_failure,
   complete_parts:stored,last_complete_checkpoint:latest,original_application_rerun:false,qualification:"HOLD"};
 }
}
