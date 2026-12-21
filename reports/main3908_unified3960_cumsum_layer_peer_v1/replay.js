"use strict";
async function replayUnified3960CumsumLayerPeer(P,readRaw,U,G,captureOriginal) {
 const reads=[],identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),same=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function need(x,m){if(!x)throw Error(m);}
 need(P.schema==="heptatorch.unified3960.cumsum-layer-peer-replay-input.v1","exact replay input schema");
 need(typeof readRaw==="function"&&typeof captureOriginal==="function","complete SOURCE reader and original capture");
 async function get(role,pin){const raw=await readRaw(pin);need(typeof raw==="string"&&same(identity(raw),pin),"complete fresh source identity "+role);reads.push({role,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}});return raw;}
 const inputRaw=await get("input",P.input),source=await get("review",P.review),expected=await get("expected",P.expected),I=JSON.parse(inputRaw),R={};
 for(const p of I.inputs)R[p.role]=await get(p.role,p);
 const fn=new Function(source+";return reviewUnified3960CumsumLayer;")();
 const value=fn(I,R,U,G),raw=JSON.stringify(value)+"\n";
 captureOriginal({schema:"heptatorch.unified3960.cumsum-layer-peer-original-return.v1",complete_raw:raw,identity:identity(raw),captured_before_equality:true});
 need(raw===expected,"entire independent peer return byte equality");
 return {schema:"heptatorch.unified3960.cumsum-layer-peer-fresh.v1",status:"PASS_COMPLETE_PEER_RESULT_BYTE_EQUAL",review:P.review,input:P.input,expected:P.expected,complete_return_identity:identity(raw),whole_source_reads:reads.length,whole_source_bytes:reads.reduce((n,x)=>n+x.pin.bytes,0),complete_read_roster:reads,independent_source_checks:value.check_count,complete_counts:value.counts,original_captured_before_comparison:true,full_parent_composer_replayed:false,full_parent_aggregate_read:false,full_Aux_layer_executed:false,actual_CPython:false,actual_native:false,actual_Torch:false,full_graph_qualified:false};
}
