async function replay3908DptrInlineWholeSource(packet,readBlob,onEvent){
"use strict";
const U=new Function(packet.complete_identity_source)(),id=p=>({bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),receipts=[];
async function get(p){const raw=await readBlob(p.blob||p.blob_sha);if(typeof raw!=="string"||!same(U.identity(raw),id(p)))throw Error("whole source replay input "+(p.blob||p.blob_sha));return raw;}
const firstCode=await get(packet.whole_program),firstInput=JSON.parse(await get(packet.whole_input)),secondCode=await get(packet.packing_program),secondInput=JSON.parse(await get(packet.packing_input));
function sinkFor(rows,stage){return async function(file){const p=rows.find(x=>x.path===file.path);if(!p||!same(U.identity(file.raw),id(p)))throw Error("whole generated output "+stage+" "+file.path);const frozen=await get(p);if(frozen!==file.raw)throw Error("full raw source mismatch "+file.path);receipts.push({stage,path:file.path,blob:p.blob||p.blob_sha,...id(p),whole_generated_bytes_equal:true});return{blob:p.blob||p.blob_sha,...id(p),whole_readback:true};};}
const first=await new Function("return ("+firstCode+");")()(firstInput,U,readBlob,sinkFor(packet.lowered_outputs,"expression-lowering"),onEvent);
const second=await new Function("return ("+secondCode+");")()(secondInput,U,readBlob,sinkFor(packet.packing_outputs,"unit-order"),onEvent);
const raw=JSON.stringify(second,null,2)+"\n",expected=await get(packet.packing_result);
if(raw!==expected)throw Error("whole final packing result");
return{schema:"heptatorch.main3908.dptr-inline.whole-source-independent-replay.v1",status:"PASS_SOURCE_ONLY",source:packet.source,complete_emitted_output_receipts:receipts,complete_first_stage:first,complete_packing_result:second,complete_original_failure_preserved:packet.original_stream_failure,actual_Python_executed:false,actual_native_executed:false,actual_ELF_or_stack_verified:false,actual_original48x2_behavior_verified:false,qualification:"HOLD"};
}