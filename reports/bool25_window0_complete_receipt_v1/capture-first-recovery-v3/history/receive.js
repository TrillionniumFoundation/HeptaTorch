async function receiveBoolWindow0Actual(api,packet,entrySource,utf8Source){
"use strict";
const U=api.identity,UTF8=new Function(utf8Source+"\nreturn createStrictUtf8;")()(),entry=new Function("return ("+entrySource+");")(),base="reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v2";
const rows=[],members=[],events=[],storedSmall=[],inputs=[],state={schema:"heptatorch.bool25.window0.root-host-reception.v1",completed:false,original_member_count:0,complete_original_bytes:0,small_original_UTF8_bytes:0};
async function freeze(name,value){const raw=typeof value==="string"?value:JSON.stringify(value,null,2)+"\n",row=await api.freeze(base+"/"+name,raw);rows.push(row);return row;}
async function read(blob){const raw=await api.read(blob);if(typeof raw!=="string")throw Error("whole original Git raw string");inputs.push({blob,...U.identity(raw)});return raw;}
async function checkpoint(label){const row=await freeze("checkpoints/"+label+".json",{...state,whole_members:members,complete_small_originals:storedSmall,complete_input_reads:inputs});await api.progress({phase:"durable-host-checkpoint",label,row,members:members.length,bytes:state.complete_original_bytes});}
const result=await entry(packet,read,async e=>{
 events.push(e);
 if(e.phase==="complete-original-member"){
  if((e.ordinal+1)%10===0||e.ordinal+1===e.complete_member_count)await api.progress({phase:e.phase,ordinal:e.ordinal,name:e.name,complete_member_count:e.complete_member_count,bytes:state.complete_original_bytes});
 }else await api.progress(e);
},async(observed,bytes)=>{
 members.push(observed);state.original_member_count=members.length;state.complete_original_bytes+=bytes.length;
 if(bytes.length<=131072&&state.small_original_UTF8_bytes+bytes.length<=8*1024*1024&&/\.(json|jsonl|log|txt|py|hia)$/.test(observed.name)){
  const raw=UTF8.decode(bytes),id=U.identity(raw);
  if(id.bytes!==observed.expanded.bytes||id.sha256!==observed.expanded.sha256)throw Error("complete small original UTF8 round trip");
  const row=await freeze("complete-small-originals/"+observed.name,raw);storedSmall.push({original_name:observed.name,original_identity:observed.expanded,row});state.small_original_UTF8_bytes+=bytes.length;
 }
 if(members.length%25===0)await checkpoint("member-"+String(members.length).padStart(3,"0"));
});
state.completed=result.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY";state.result_status=result.status;
const resultRow=await freeze("complete-host-result.json",result);
const callbackRow=await freeze("complete-callback-receipt.json",{...state,complete_member_callbacks:members,complete_small_originals:storedSmall,small_original_storage_policy:"Complete UTF8 members up to131072 bytes, aggregate at most8MiB; these convenience copies do not replace the complete immutable original ZIP and every authenticated member. All209 full original member bytes must pass the unmodified receiver.",complete_input_reads:inputs,complete_result:resultRow,original_application_semantics_recomputed:false,archived_code_executed:false,new_native_or_Torch_execution:false});
return{state,result,resultRow,callbackRow,rows,complete_input_reads:inputs,storedSmall};
}