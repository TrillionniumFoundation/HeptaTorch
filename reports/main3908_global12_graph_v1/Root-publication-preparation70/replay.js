async function replayGlobal12PreparationControls70(I,read,capture){
"use strict";
if(I?.schema!=="heptatorch.Global12.Root70.preparation-controls-replay-input.v1"||I.source_only!==true||I.actual_stage_or819_authorized!==false||typeof read!=="function"||typeof capture!=="function")throw Error("fixed SOURCE-only replay input");
const raws={},reads=[];
for(const[role,pin]of Object.entries(I.sources)){raws[role]=await read(pin,role);reads.push({role,pin});}
const U=new Function(raws.identity)(),T=new Function(raws.utf8+";return createStrictUtf8;")()(),B=new Function(raws.git+";return createReceiptGitBlobIdentity;")()(T),G=raw=>B.gitBlob(T.encode(raw)),J=new Function(raws.json+";return parseLargeLosslessJson;")(),C=new Function(raws.codec+";return createDptrMetadataCaptureCodec;")()(U,J),identity=raw=>({blob_sha:G(raw),...U.identity(raw)});
for(const[role,pin]of Object.entries(I.sources))if(JSON.stringify(identity(raws[role]))!==JSON.stringify(pin))throw Error("complete immutable source "+role);
const run=new Function(raws.controls+";return checkGlobal12Preparation70;")(),result=await run({U,T,G,Git:{gitBlob:b=>B.gitBlob(b)},J,C,graphSource:raws.graph,preparationSource:raws.preparation}),raw=JSON.stringify(result,null,2)+"\n";
await capture({schema:"heptatorch.Global12.Root70.controls-before-equality.v1",complete_original_result:result,complete_original_raw:raw,identity:identity(raw),complete_source_reads:reads,actual_stage_or819_read:false});
const expected=await read(I.expected,"expected");if(JSON.stringify(identity(expected))!==JSON.stringify(I.expected)||raw!==expected)throw Error("whole explicit NON_NATIVE result mismatch");
return{schema:"heptatorch.Global12.Root70.controls-replay.v1",status:"PASS_COMPLETE_EXPLICIT_NON_NATIVE_RESULT_BYTE_EQUAL",checks:result.checks,whole_result:identity(raw),complete_source_reads:reads,actual_Git_calls:0,actual_stage_calls:0,actual819_reads:0,actual_ref_calls:0};
}
