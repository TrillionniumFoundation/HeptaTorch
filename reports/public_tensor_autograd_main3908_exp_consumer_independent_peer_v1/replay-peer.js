function createExp42IndependentPeerReplay(U,T,G){
"use strict";let last=null;
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)});
async function replay(fixed,readRaw,capture){
const reads=[];async function read(pin,label){const raw=await readRaw(pin,label),got=typeof raw==="string"?identity(raw):null;if(!got||got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("complete peer replay input "+label);reads.push({label,expected:pin,actual:got});return raw;}
if(fixed.schema!=="heptatorch.exp42.independent-peer-replay-input.v1"||fixed.actual_execution!==false||typeof capture!=="function")throw Error("SOURCE replay input and full capture");
const code=await read(fixed.loader,"complete independent loader"),input=JSON.parse(await read(fixed.input,"complete independent fixed source map"));
const prepared=await(new Function(code+";return prepareExp42IndependentPeer;")())(input,read,U,T,G);
const result=prepared.review(prepared.input,U,T,G),raw=JSON.stringify(result,null,2)+"\n";
last={schema:"heptatorch.exp42.independent-peer-complete-replay-capture.v1",status:"CAPTURED_BEFORE_EXPECTED_COMPARISON",complete_raw:raw,identity:identity(raw),actual_execution:false};
await capture(last);
if(result.status!=="PASS_COMPLETE_FROZEN_EXP42_CONSUMER_SOURCE_ONLY"||result.check_count!==fixed.source_checks||!result.complete_checks.every(x=>x.passed===true))throw Error("all independent SOURCE checks");
const manifest=JSON.parse(await read(fixed.expected_storage,"complete result storage")),pieces=[];let bytes=0,chars=0;
for(let i=0;i<manifest.complete_parts.length;i++){const p=manifest.complete_parts[i];if(p.index!==i||p.byte_offset!==bytes||p.character_offset!==chars||p.bytes>800000)throw Error("complete SOURCE result storage extent");const piece=await read(p,"whole expected result part "+i);pieces.push(piece);bytes+=p.bytes;chars+=piece.length;}
const expected=pieces.join(""),eid=identity(expected),rid=identity(raw),wanted=manifest.complete_identity;
if(bytes!==wanted.bytes||chars!==manifest.complete_characters||eid.blob_sha!==wanted.blob_sha||eid.bytes!==wanted.bytes||eid.sha256!==wanted.sha256||expected!==raw)throw Error("entire independent result byte equality");
const wrapper={schema:"heptatorch.exp42.independent-peer-exact-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",independent_source_checks:result.check_count,preparation_checks:prepared.complete_preparation_checks.length,complete_output_identity:rid,complete_expected_storage:fixed.expected_storage,complete_preparation_checks:prepared.complete_preparation_checks,complete_read_roster:reads,complete_source_read_roster:prepared.complete_read_roster,complete_result_captured_before_comparison:true,actual_CPython:false,actual_native:false,actual_Torch:false,log_or_payload_read:false,START:false,refs_changed:false};
last={...last,status:wrapper.status,complete_wrapper:wrapper};return wrapper;
}
return {replay,snapshot:()=>last};
}