async function replayMain3908Resource7Ready(ready, readBlobRawString, U) {
"use strict";
if(ready.schema!=="heptatorch.main3908.original35.resource7.ready.v1")throw Error("exact resource7 Ready");
const reads=[];
async function read(pin,label){
 if(!pin||!/^[a-f0-9]{40}$/.test(pin.blob_sha)||!/^[a-f0-9]{64}$/.test(pin.sha256)||!Number.isSafeInteger(pin.bytes))throw Error("complete immutable pin "+label);
 const raw=await readBlobRawString(pin.blob_sha),got=typeof raw==="string"?U.identity(raw):null;
 if(!got||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole exact source "+label);
 reads.push({role:label,...pin});return raw;
}
const inputRaw=await read(ready.complete_input,"complete fixed review input");
const program=await read(ready.complete_reviewer,"complete source reviewer");
const expectedRaw=await read(ready.complete_expected_result,"complete author result");
const input=JSON.parse(inputRaw);
const reviewer=new Function(program+"\nreturn reviewMain3908Resource7;")();
const result=await reviewer(input,readBlobRawString,U),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==expectedRaw)throw Error("entire resource7 source result differs");
if(result.checks!==836||result.exact_source_edits!==23||result.production_files.length!==5||result.resource7_runtime_qualified!==false)throw Error("exact resource7 SOURCE scope");
return {
 schema:"heptatorch.main3908.resource7.complete-source-replay.v1",
 status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
 complete_result:ready.complete_expected_result,
 complete_source_result:result,
 fixed_entry_reads:reads,
 native_executed:false,CPython_executed:false,Torch_executed:false,
 canonical800_qualification_transferred:false
};
}
