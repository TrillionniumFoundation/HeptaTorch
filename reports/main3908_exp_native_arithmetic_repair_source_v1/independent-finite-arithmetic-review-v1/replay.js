async function replayExpArithmeticIndependentSource(packet,readBlobRaw,U,T,G,capture){
"use strict";if(typeof readBlobRaw!=="function"||typeof capture!=="function")throw Error("whole-pin reader and capture callback required");
const reads=[];async function read(pin,label){const raw=await readBlobRaw(pin);if(typeof raw!=="string")throw Error("complete raw source text required: "+label);const q=U.identity(raw);if(q.bytes!==pin.bytes||q.sha256!==pin.sha256||G.gitBlob(T.encode(raw))!==pin.blob_sha)throw Error("complete source identity: "+label);reads.push({label,...pin});return raw;}
const inputRaw=await read(packet.input,"input"),I=JSON.parse(inputRaw),program=await read(packet.program,"program"),parserRaw=await read(packet.parser,"parser"),expected=await read(packet.expected,"expected");
const sources={};for(const[label,pin]of Object.entries(I.sources))sources[label]=await read(pin,label);
const f=new Function("return ("+program+");")(),parse=new Function("return ("+parserRaw+");")();
const result=f(I,sources,U,raw=>G.gitBlob(T.encode(raw)),parse),raw=JSON.stringify(result,null,2)+"\n";
capture("complete_generated_result_before_comparison",raw);
if(raw!==expected){const e=new Error("complete independent SOURCE result differs");e.complete_generated_result=raw;e.complete_expected_result=expected;e.complete_read_roster=reads;throw e;}
return{schema:"heptatorch.main3908.exp-repair.independent-arithmetic-replay.v1",status:"PASS_COMPLETE_IMMUTABLE_SOURCE_RESULT_REPLAY",checks:result.checks,complete_result_identity:{...U.identity(raw),blob_sha:G.gitBlob(T.encode(raw))},complete_read_roster:reads,complete_generated_result:raw,native_or_Torch_or_payload_or_logs_executed:false,refs_written:false};
}