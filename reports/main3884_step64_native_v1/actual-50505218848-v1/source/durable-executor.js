async function executeMain3884OriginalInlineOnce(input,identitySource,receiverSource,gitSHA1Source,IO){
"use strict";
const U=new Function(identitySource)(),gitSHA1=new Function("return ("+gitSHA1Source+");")();
const need=(v,m)=>{if(!v)throw Error("fixed3884 original receipt persistence: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(same(U.identity(receiverSource),{bytes:18415,sha256:"6c8c24f3d13dab1ced05514bb8e0ccdd039f1df01039cb6243945b51a1327409"}),"complete exact admitted original receiver");
need(typeof IO.createBlob==="function"&&typeof IO.readBlobRawString==="function","explicit complete immutable storage callbacks");
const records=[],checkpoints=[];
async function saveRaw(label,raw,expected){
 need(typeof raw==="string"&&same(U.identity(raw),expected),"whole original text before durable save");
 const sha=gitSHA1(raw,U.utf8);let createError=null;
 try{const made=await IO.createBlob(raw);need(made===sha,"exact Git whole-byte address after creation");}
 catch(error){createError=String(error.stack||error);}
 const back=await IO.readBlobRawString(sha);
 need(typeof back==="string"&&back===raw&&same(U.identity(back),expected)&&same(U.identity(raw),expected),"full remote readback and unchanged original bytes");
 const record={label,blob_sha:sha,...expected,whole_readback:true,create_call_error:createError};records.push(record);return record;
}
async function savePart(member,raw,expected){const p=await saveRaw(member,raw,{bytes:expected.bytes,sha256:expected.sha256});return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,whole_readback:true};}
async function progress(event){
 need(event.phase==="complete_original_file"&&event.completed===checkpoints.length+1&&event.total===80,"one complete original report checkpoint");
 const raw=JSON.stringify({schema:"heptatorch.main3884.actual50505218848.original-file-checkpoint.v1",status:"IN_PROGRESS_NO_FULL_RECEIPT_CLAIM",receiver:U.identity(receiverSource),complete_progress:event,previous_checkpoint:checkpoints.at(-1)||null,native_or_Torch_reexecuted:false},null,2)+"\n";
 const row=await saveRaw("checkpoint-"+String(event.completed).padStart(3,"0"),raw,U.identity(raw));checkpoints.push({completed:event.completed,path:event.file.path,...row});
 if(IO.onCheckpoint)await IO.onCheckpoint(checkpoints.at(-1));
}
const receiver=new Function("return ("+receiverSource+");")();
const result=await receiver(input,U.identity,savePart,progress);
need(checkpoints.length===80&&result.received_original_file_count===80&&result.received_stream_count===92&&result.received_chunk_count===226&&result.status==="PASS_COMPLETE_80_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY","one full exact completed original report population");
const raw=JSON.stringify(result,null,2)+"\n",resultRow=await saveRaw("complete-original-inline-receipt.json",raw,U.identity(raw));
const durable={schema:"heptatorch.main3884.actual50505218848.original-durable-execution.v1",status:"PASS_COMPLETE_ORIGINAL80_INLINE_REPORTS_PERSISTED_ONLY",complete_result:resultRow,complete_checkpoints:checkpoints,complete_storage_records:records,actual_receive_invocations:2,current_complete_receive_invocations:1,prior_failed_receive_blob:"ed8c6b9485238d17bee5d38a208aa6357829a734",whole_archive_received:false,application_full_reports_received:false,original_ELF_or_stack_bytes_received:false,no_new_native_or_Torch_execution:true};
const durableRaw=JSON.stringify(durable,null,2)+"\n",durableRow=await saveRaw("complete-durable-execution.json",durableRaw,U.identity(durableRaw));
return{complete_result:resultRow,complete_execution:durableRow,complete_checkpoints:checkpoints,actual_receive_invocations:2,current_complete_receive_invocations:1,prior_failed_receive_blob:"ed8c6b9485238d17bee5d38a208aa6357829a734",original_file_count:80,original_bytes:13264051,whole_archive_or_application_qualification:false};
}