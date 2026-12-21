"use strict";
async function replayMsePublicAdapterPeer(packet,U,G,readRaw,capture){
 const rows=[],id=s=>({blob_sha:G(s,U),...U.identity(s)});
 async function read(pin){const raw=await readRaw(pin);const actual=id(raw);for(const k of ["blob_sha","bytes","sha256"])if(actual[k]!==pin[k])throw Error("whole input "+k+" "+pin.blob_sha);rows.push({pin,actual});return raw;}
 const program=await read(packet.reviewer),inputRaw=await read(packet.input),expected=await read(packet.result),input=JSON.parse(inputRaw),raw={};
 for(const[role,pin]of Object.entries(input.sources))raw[role]=await read(pin);
 const fn=new Function(program+";return reviewMsePublicAdapterPeer;")();
 let returned;
 try{returned=fn(input,raw,U,G);}catch(e){await capture("SOURCE_primary_throw",{type:typeof e,name:e===null?null:e?.name,message:e===null?null:e?.message,stack:e===null?null:e?.stack});throw e;}
 await capture("complete_original_return_before_equality",returned);
 if(returned!==expected)throw Error("entire finite peer return differs");
 return JSON.stringify({schema:"heptatorch.f64-mse.public-adapter-finite-peer-fresh.v1",status:"PASS_FULL_FRESH_SOURCE_RETURN_EQUAL",complete_read_inventory:rows,counts:{whole_callbacks:rows.length,whole_bytes:rows.reduce((n,x)=>n+x.actual.bytes,0),source_checks:JSON.parse(returned).counts.SOURCE_checks},entire_return:id(returned),full_byte_equality:true,qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,installed:false,Owner_transaction_executed:false,refs_written:false}},null,2)+"\n";
}
