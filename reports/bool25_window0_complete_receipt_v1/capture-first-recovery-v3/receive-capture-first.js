async function receiveBoolWindow0Actual(api,packet,entrySource,utf8Source,recovery){
"use strict";
const U=api.identity,UTF8=new Function(utf8Source+"\nreturn createStrictUtf8;")()(),entry=new Function("return ("+entrySource+");")(),base="reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v3";
const rows=[],members=[],events=[],storedSmall=[],smallBodies=[],inputs=[],cache=new Map(),preloaded=[];
const state={schema:"heptatorch.bool25.window0.root-host-reception.v3",completed:false,entry_returned:false,storage_complete:false,original_member_count:0,complete_original_bytes:0,small_original_UTF8_bytes:0};
const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
function need(ok,label){if(!ok)throw Error("fixed Bool0 captured recovery: "+label);}
function capture(name,value){const out=api.capture(base+"/memory/"+name,value);need(!out||typeof out.then!=="function","session capture must be synchronous");return value;}
need(api&&typeof api.capture==="function"&&typeof api.read==="function"&&typeof api.freeze==="function","explicit capture/read/persistence APIs");
need(recovery&&recovery.schema==="heptatorch.bool25.window0.capture-first-recovery-inputs.v1","fixed recovery evidence schema");
need(same(U.identity(entrySource),{bytes:8447,sha256:"06624a608d6a28af932e8494533b58f2f12593db8bf7dbc5e1e2cf00d45714dc"}),"entire original entry unchanged");
need(same(U.identity(utf8Source),{bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"}),"entire original UTF8 dependency unchanged");
need(same(U.identity(JSON.stringify(packet,null,2)+"\n"),{bytes:3496,sha256:"4e2ec4989b932002afcacf9154a494c49386d3be5f9559f6393b46c1d591f86a"}),"whole original attempt1 execution packet unchanged");
need(same(U.identity(recovery.complete_checkpoint_raw),{bytes:159926,sha256:"eef992bc123b354c933ea22ed0b07807808b8d7b2c9af40d8f2ccb3cdbaa2327"}),"whole durable125 checkpoint");
const prior=JSON.parse(recovery.complete_checkpoint_raw);
need(prior.original_member_count===125&&prior.whole_members.length===125&&prior.complete_input_reads.length===76&&prior.complete_original_bytes===44200196,"complete fixed prior census");
capture("recovery-evidence",{recovery,packet,entry_identity:U.identity(entrySource),utf8_identity:U.identity(utf8Source)});
for(const expected of prior.complete_input_reads){
 need(/^[a-f0-9]{40}$/.test(expected.blob)&&Number.isSafeInteger(expected.bytes)&&/^[a-f0-9]{64}$/.test(expected.sha256),"exact prior immutable input pin");
 let raw=cache.get(expected.blob);
 if(raw===undefined){raw=await api.read(expected.blob);need(typeof raw==="string"&&same(U.identity(raw),expected),"complete immutable source/payload preload "+expected.blob);cache.set(expected.blob,raw);}
 need(same(U.identity(raw),expected),"consistent repeated complete immutable pin");
 preloaded.push({blob:expected.blob,...U.identity(raw)});
 capture("preload/"+String(preloaded.length-1).padStart(3,"0"),preloaded[preloaded.length-1]);
}
capture("complete-verified-input-cache",{complete_input_rows:preloaded,unique_blobs:cache.size,remote_reads_complete_before_decode:true});
function captureState(){capture("current-state",{...state,complete_input_read_count:inputs.length,complete_event_count:events.length});}
async function read(blob){need(cache.has(blob),"original entry requested only a fully verified fixed input "+blob);const raw=cache.get(blob);inputs.push({blob,...U.identity(raw)});capture("input-read/"+String(inputs.length-1).padStart(3,"0"),inputs[inputs.length-1]);return raw;}
async function checkpoint(label){capture("checkpoints/"+label,{...state,whole_members:members,complete_small_originals:storedSmall,complete_input_reads:inputs,complete_progress_events:events});api.progress({phase:"captured-host-checkpoint",label,members:members.length,bytes:state.complete_original_bytes,remote_persisted:false});}
capture("entry-call-started",{original_entry_invocations:1,new_native_or_CI_execution:false});
const result=await entry(packet,read,async e=>{
 events.push(e);capture("events/"+String(events.length-1).padStart(3,"0"),e);
 if(e.phase==="complete-original-member"){
  if((e.ordinal+1)%10===0||e.ordinal+1===e.complete_member_count)await api.progress({phase:e.phase,ordinal:e.ordinal,name:e.name,complete_member_count:e.complete_member_count,bytes:state.complete_original_bytes});
 }else await api.progress(e);
},async(observed,bytes)=>{
 capture("members/"+String(members.length).padStart(3,"0"),observed);
 need(observed.ordinal===members.length,"complete original member callback order");
 members.push(observed);state.original_member_count=members.length;state.complete_original_bytes+=bytes.length;captureState();
 if(observed.ordinal<125)need(canon(observed)===canon(prior.whole_members[observed.ordinal]),"complete original prior125 member metadata unchanged "+observed.ordinal);
 if(bytes.length<=131072&&state.small_original_UTF8_bytes+bytes.length<=8*1024*1024&&/\.(json|jsonl|log|txt|py|hia)$/.test(observed.name)){
  const raw=UTF8.decode(bytes),id=U.identity(raw);
  if(id.bytes!==observed.expanded.bytes||id.sha256!==observed.expanded.sha256)throw Error("complete small original UTF8 round trip");
  const memory_key="small-originals/"+String(observed.ordinal).padStart(3,"0");
  capture(memory_key,raw);smallBodies.push({original_name:observed.name,original_identity:observed.expanded,raw,memory_key});
  storedSmall.push({original_name:observed.name,original_identity:observed.expanded,memory_key,remote_persisted:false});state.small_original_UTF8_bytes+=bytes.length;captureState();
 }
 if(members.length%25===0)await checkpoint("member-"+String(members.length).padStart(3,"0"));
});
capture("complete-entry-result",result);
state.entry_returned=true;state.completed=result.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY";state.result_status=result.status;
captureState();
const captured={schema:"heptatorch.bool25.window0.complete-decoded-capture.v1",base,state:{...state},result,complete_member_callbacks:members,complete_progress_events:events,complete_small_originals:storedSmall,small_bodies:smallBodies,complete_input_reads:inputs,complete_preloaded_inputs:preloaded,prior_checkpoint_identity:U.identity(recovery.complete_checkpoint_raw),input_packet_identity:U.identity(JSON.stringify(packet,null,2)+"\n"),entry_identity:U.identity(entrySource),original_application_semantics_recomputed:false,archived_code_executed:false,new_native_or_Torch_execution:false};
capture("complete-callback-metadata",{...captured,small_bodies:smallBodies.map(x=>({original_name:x.original_name,original_identity:x.original_identity,memory_key:x.memory_key}))});
capture("complete-decoded-capture",captured);
cache.clear();
if(state.completed){need(members.length===209&&state.complete_original_bytes===225830476,"complete209 original member census after successful unchanged entry");need(canon(inputs)===canon(prior.complete_input_reads),"all76 original entry input reads preserved");}
return await persistBoolWindow0ActualCapture(api,captured,utf8Source);
}

async function persistBoolWindow0ActualCapture(api,captured,utf8Source){
"use strict";
const U=api.identity,UTF8=new Function(utf8Source+"\nreturn createStrictUtf8;")()(),base="reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v3",rows=[],documents=[];
function need(ok,label){if(!ok)throw Error("fixed Bool0 captured persistence: "+label);}
function capture(name,value){const out=api.capture(base+"/memory/"+name,value);need(!out||typeof out.then!=="function","synchronous session capture");}
const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
need(captured&&captured.schema==="heptatorch.bool25.window0.complete-decoded-capture.v1"&&captured.base===base,"exact existing decoded capture");
need(captured.entry_identity.bytes===8447&&captured.entry_identity.sha256==="06624a608d6a28af932e8494533b58f2f12593db8bf7dbc5e1e2cf00d45714dc","unchanged original entry captured");
need(same(U.identity(utf8Source),{bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"}),"exact UTF8 source");
capture("complete-decoded-capture",captured);
async function save(name,raw){
 const path=base+"/"+name,identity=U.identity(raw);
 need(identity.bytes<=675000,"fixed maximum675000-byte stored piece");
 capture("before-save/"+name,{path,raw,identity,remote_completion:"NOT_ATTEMPTED"});
 const row=await api.freeze(path,raw);
 need(row&&row.path===path&&/^[a-f0-9]{40}$/.test(row.blob||row.blob_sha||"")&&same(row,identity)&&row.whole_readback===true,"complete saved piece full readback");
 rows.push(row);capture("verified-save/"+name,row);capture("complete-verified-save-rows",rows);return row;
}
async function document(name,value){
 const raw=typeof value==="string"?value:JSON.stringify(value,null,2)+"\n",whole=U.identity(raw);
 capture("complete-document/"+name,{name,raw,whole});
 if(whole.bytes<=675000){const row=await save(name,raw),out={schema:"heptatorch.bool25.complete-UTF8-document.v1",name,whole,storage:"whole",row};documents.push(out);capture("complete-persisted-documents",documents);return out;}
 const bytes=UTF8.encode(raw),parts=[];
 let offset=0,ordinal=0;
 while(offset<bytes.length){
  let end=Math.min(offset+675000,bytes.length);
  if(end<bytes.length)while(end>offset&&(bytes[end]&0xc0)===0x80)end--;
  need(end>offset,"complete UTF8 boundary makes progress");
  const piece=UTF8.decode(bytes.subarray(offset,end)),identity=U.identity(piece);
  need(identity.bytes===end-offset&&identity.bytes<=675000,"whole UTF8 piece byte range");
  const row=await save(name+".parts/part-"+String(ordinal).padStart(4,"0")+".txt",piece);
  parts.push({ordinal,offset,...identity,row});offset=end;ordinal++;
  capture("document-progress/"+name,{name,whole,parts,completed_bytes:offset,complete:offset===bytes.length});
 }
 const index={schema:"heptatorch.bool25.ordered-complete-UTF8-parts.v1",name,whole,part_maximum_bytes:675000,part_count:parts.length,complete_byte_count:offset,parts,whole_text_not_truncated:true};
 need(offset===whole.bytes&&parts.every((x,i)=>x.ordinal===i&&x.offset===(i===0?0:parts[i-1].offset+parts[i-1].bytes)),"complete contiguous whole document");
 const indexRaw=JSON.stringify(index,null,2)+"\n",indexRow=await save(name+".index.json",indexRaw);
 const out={schema:"heptatorch.bool25.complete-UTF8-document.v1",name,whole,storage:"ordered-parts",index:indexRow,parts};documents.push(out);capture("complete-persisted-documents",documents);return out;
}
try{
 const resultDocument=await document("complete-host-result.json",captured.result);
 const callbackMetadata={...captured};
 delete callbackMetadata.result;delete callbackMetadata.small_bodies;
 callbackMetadata.complete_result=resultDocument;callbackMetadata.complete_small_originals=captured.complete_small_originals;
 const callbackDocument=await document("complete-callback-metadata.json",callbackMetadata);
 const completeSmall=[];
 for(const body of captured.small_bodies){
  need(same(U.identity(body.raw),body.original_identity),"complete captured original UTF8 identity before persistence");
  const saved=await document("complete-small-originals/"+body.original_name,body.raw);
  completeSmall.push({original_name:body.original_name,original_identity:body.original_identity,complete_document:saved});
 }
 const summary={schema:"heptatorch.bool25.window0.capture-first-final-receipt.v1",status:captured.result.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY"?"PASS_COMPLETE_CAPTURED_BOOL0_ORIGINAL_RECEIPT_PERSISTED_ONLY":"FAIL_ORIGINAL_HOST_RESULT_PRESERVED",state:{...captured.state,storage_complete:true},original_entry_result_status:captured.result.status,complete_result:resultDocument,complete_callback_metadata:callbackDocument,complete_small_originals:completeSmall,original_member_count:captured.complete_member_callbacks.length,complete_original_bytes:captured.state.complete_original_bytes,original_prior_checkpoint_reclassified:false,original_application_semantics_recomputed:false,all_original_report_windows_received:false,new_native_or_Torch_execution:false,automatic_unknown_IO_retries:0};
 const finalDocument=await document("complete-storage-receipt.json",summary);
 const final={...summary,final_document:finalDocument,complete_storage_rows:rows};
 capture("FINAL",final);return final;
}catch(error){
 capture("storage-failure",{schema:"heptatorch.bool25.window0.captured-storage-failure.v1",status:"HOLD_REMOTE_STORAGE_UNKNOWN_OR_FAILED",complete_error:String(error),complete_stack:String(error&&error.stack||""),original_entry_result_status:captured.result.status,complete_entry_result_already_captured:true,complete_callback_metadata_already_captured:true,complete_verified_rows:rows,complete_persisted_documents:documents,automatic_retries:0,decoder_retry_required:false});
 throw error;
}
}
