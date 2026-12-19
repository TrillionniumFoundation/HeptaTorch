async function reviewFixedReceiptHostPendingAndSink(input,U){
 "use strict";
 const wrapper=new Function("return ("+input.complete_wrapper_source+");")(),guards=[];
 for(const key of ["window2","bool0"]){
  let reads=0,members=0,events=0,exception=null;
  try{await wrapper(input.complete_pending_execution_inputs[key],async()=>{reads++;throw Error("must not read absent actual");},()=>{events++;},()=>{members++;});}
  catch(e){exception={name:e.name,message:e.message};}
  if(!exception||exception.message!=="actual complete collection origin/context required; SOURCE_ONLY pending cannot execute"||reads||members||events)throw Error("pending source guard failed "+key);
  guards.push({profile_id:key,exception,immutable_blob_reads:reads,member_callbacks:members,event_callbacks:events,actual_receiver_started:false,pass:true});
 }
 const sink=new Function(input.complete_array_sink_source)(),priorRaw=input.complete_original_prior_inventory,prior=JSON.parse(priorRaw),callbacks=[];
 let count=0,bytes=0;
 const parsed=sink(priorRaw,{arrayPaths:[["files"]],maximumInputCharacters:priorRaw.length,maximumElementCharacters:Math.min(8388608,priorRaw.length)},(row,ctx)=>{
  if(JSON.stringify(row)!==JSON.stringify(prior.files[count])||ctx.index!==count||JSON.stringify(ctx.array_path)!=='["files"]'||ctx.start_character<0||ctx.end_character>priorRaw.length)throw Error("whole original metadata sink mismatch");
  callbacks.push({ordinal:count,path:row.path,start_character:ctx.start_character,end_character:ctx.end_character,complete_element_identity:U.identity(priorRaw.slice(ctx.start_character,ctx.end_character))});bytes+=row.identity.bytes;count++;
 });
 if(count!==206||bytes!==prior.complete_bytes||parsed.value.files!==null)throw Error("whole original metadata array sink census");
 return{schema:"heptatorch.fixed-receipt-host.limited-integration-source-review.v1",status:"PASS_SOURCE_PENDING_GUARDS_AND_ONE_EXISTING_METADATA_SINK",complete_pending_guard_results:guards,original_metadata:U.identity(priorRaw),complete_original_metadata_rows:count,complete_original_metadata_file_bytes:bytes,complete_original_metadata_callbacks:callbacks,complete_original_metadata_sink:parsed.array_sink,complete_original_metadata_stats:parsed.stats,offsets_are_UTF16_characters:true,actual_archive_decoded:false,original_generic_codec_controls_repeated:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_ACTUAL_COLLECTION"};
}
