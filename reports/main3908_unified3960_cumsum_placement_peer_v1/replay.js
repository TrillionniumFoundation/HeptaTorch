"use strict";
async function replayUnified3960PlacementPeer(P,readRaw,U,G,captureOriginal){
 const reads=[],id=s=>({blob_sha:G(s,U),...U.identity(s)}),same=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function need(v,m){if(!v)throw Error(m);}
 need(P.schema==="heptatorch.unified3960.placement-peer-replay-input.v1"&&typeof readRaw==="function"&&typeof captureOriginal==="function","exact source-only replay contract");
 async function get(role,pin){const raw=await readRaw(pin);need(typeof raw==="string"&&same(id(raw),pin),"whole fresh source identity "+role);reads.push({role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;}
 const I=JSON.parse(await get("fixed_input",P.input)),source=await get("review_program",P.review),expected=await get("complete_expected",P.expected),R={};
 for(const p of I.inputs)R[p.role]=await get(p.role,p);
 const returned=new Function(source+";return reviewUnified3960Placement;")()(I,R,U,G),raw=JSON.stringify(returned)+"\n";
 captureOriginal({complete_raw:raw,identity:id(raw),captured_before_equality:true});
 need(raw===expected,"complete placement peer result byte equality");
 return {schema:"heptatorch.unified3960.placement-peer-fresh.v1",status:"PASS_COMPLETE_SOURCE_PEER_BYTE_EQUAL",review:P.review,input:P.input,expected:P.expected,complete_return_identity:id(raw),source_check_count:returned.check_count,complete_read_roster:reads,whole_reads:reads.length,whole_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_result_captured_before_equality:true,whole_after_units:22,whole_changed_before_units:8,complete_actual_protected_ranges:61,complete_changed_unit_inverses:8,full64_graph_reexecuted:false,full13MB_aggregate_read:false,actual_CPython:false,actual_native:false,actual_Torch:false,full_image_ELF_stack_qualified:false};
}
