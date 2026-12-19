async function replayBool25OriginalSemanticSourceStudy(ready,readBlobRawString,U){
"use strict";
const readbacks=[],need=(v,m)=>{if(!v)throw Error("Bool25 source-study replay: "+m);};
async function get(pin,label){need(pin&&/^[a-f0-9]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete pin "+label);const raw=await readBlobRawString(pin.blob);need(typeof raw==="string"&&JSON.stringify(U.identity(raw))===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),"whole input "+label);readbacks.push({role:label,...pin});return raw;}
need(ready.schema==="heptatorch.bool25.original-application-semantic-source-study.ready.v1"&&ready.actual_semantic_reception_executed===false&&ready.qualification==="HOLD","source-only ready");
const inputRaw=await get(ready.input,"complete27 original sources and source assertions"),program=await get(ready.reviewer,"complete pure reviewer"),expected=await get(ready.result,"complete expected source result");
const result=new Function("return ("+program+");")()(JSON.parse(inputRaw),U);
const resultRaw=JSON.stringify(result,null,2)+"\n";need(resultRaw===expected&&result.check_count===286&&result.status==="PASS_LIMITED_SOURCE_INTERFACES_AND_FIXTURE_MATH_ONLY","whole286 output equals");
const plan=JSON.parse(await get(ready.reader_plan,"complete future reception interface"));need(plan.actual_receipt_boundary.actual_semantics_executed===false&&plan.actual_receipt_boundary.qualification==="HOLD"&&plan.code_object_binding.remaining_independent_source_compilation_association.length===4,"open actual/code scope");
const commit=JSON.parse(await get(ready.original_oracle_commit,"whole cited original Git commit metadata"));need(commit.sha==="87155e3e6210676606fc163ba5db15d97e6f23c3"&&commit.files.length===8,"exact eight-file lookup");
await get(ready.README,"complete scope documentation");
return{schema:"heptatorch.bool25.original-application-semantic-source-study.replay.v1",status:"PASS_COMPLETE_SOURCE_STUDY_REPLAY_ONLY",checks:result.check_count,complete_result:U.identity(resultRaw),complete_readbacks:readbacks,actual_reports_received:false,actual_semantic_reception_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,refs_written:false,qualification:"HOLD"};
}
