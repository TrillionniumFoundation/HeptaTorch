async function replayAutograd3908GetwSourceRepair(packet,readBlobRawString,U){
"use strict";
const rows=[],seen=new Map(),checks=[];let G=null,T=null;
function need(ok,label){if(!ok)throw new Error("getw source replay: "+label);checks.push({label,pass:true});}
const J=x=>JSON.stringify(x,null,2)+"\n";
async function read(pin,label){
 need(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"exact locator "+label);
 if(seen.has(pin.blob_sha)){
  const prev=seen.get(pin.blob_sha);need(prev.pin.bytes===pin.bytes&&prev.pin.sha256===pin.sha256,"consistent repeated whole pin "+label);return prev.raw;
 }
 const raw=await readBlobRawString(pin.blob_sha);
 need(typeof raw==="string","complete raw string "+label);
 need(JSON.stringify(U.identity(raw))===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),"complete source identity "+label);
 if(G)need(G.gitBlob(T.encode(raw))===pin.blob_sha,"complete Git blob identity "+label);
 seen.set(pin.blob_sha,{pin,raw});rows.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
 return raw;
}
need(packet.schema==="heptatorch.public.autograd.main3908-getw-replay-input.v1","fixed replay input schema");
const utf=await read(packet.dependencies.utf8,"strict UTF8"),git=await read(packet.dependencies.git,"original Git identity");
T=new Function(utf+";return createStrictUtf8;")()();
G=new Function("return ("+git+");")()(T);
for(const row of rows)need(G.gitBlob(T.encode(seen.get(row.blob_sha).raw))===row.blob_sha,"whole initial helper Git identity "+row.label);
const fixedRaw=await read(packet.fixed_input,"complete fixed original input map"),fixed=JSON.parse(fixedRaw);
const genRaw=await read(packet.generator,"complete source generator"),revRaw=await read(packet.reviewer,"complete independent source reviewer");
need(JSON.stringify(fixed.generator)===JSON.stringify(packet.generator),"one complete generator binding");
const input={schema:"heptatorch.public.autograd.main3908-getw-source-repair-input.v1",source_pins:fixed.source_pins,complete_sources:{}};
need(fixed.source_order.length===14&&new Set(fixed.source_order).size===14,"all14 original inputs once");
for(const role of fixed.source_order)input.complete_sources[role]=await read(fixed.source_pins[role],"original "+role);
input.complete_helpers_source=await read(fixed.authored_helpers,"complete authored provider helpers");
input.complete_controls_source=await read(fixed.authored_controls,"complete authored CPython regression");
const generation=new Function("return ("+genRaw+");")()(input,U);
const reviewed=new Function("return ("+revRaw+");")()(input,generation,U);
const rosterRaw=await read(packet.production_roster,"complete production roster"),roster=JSON.parse(rosterRaw);
need(roster.files.length===7&&new Set(roster.files.map(x=>x.path)).size===7,"exact seven whole production paths");
for(const row of roster.files){
 const raw=await read(row,"complete current production "+row.path);
 need(raw===generation.complete_production_files[row.path],"every whole generated file equals frozen production "+row.path);
}
const originalExpected=await read(packet.expected_generation,"complete original source generation result");
const generationReport={...generation};delete generationReport.complete_production_files;
generationReport.complete_production_roster=roster.files;
generationReport.complete_production_bodies_stored_separately=true;
need(J(generationReport)===originalExpected,"whole generated result byte equality");
const expectedReview=await read(packet.expected_review,"complete original independent source result");
need(J(reviewed)===expectedReview,"whole independent source result byte equality");
const historyRaw=await read(packet.review_history,"complete original reviewer order failure and correction");
const history=JSON.parse(historyRaw),e=history.edit;
need(history.complete_before.slice(e.offset,e.offset+e.before.length)===e.before,"original reader correction before coordinate");
need(history.complete_before.slice(0,e.offset)+e.after+history.complete_before.slice(e.offset+e.before.length)===history.complete_after,"entire reader correction forward");
need(history.complete_after.slice(0,e.offset)+e.before+history.complete_after.slice(e.offset+e.after.length)===history.complete_before,"entire reader correction inverse");
need(history.complete_after===revRaw,"final reviewer is exact corrected source");
return{schema:"heptatorch.public.autograd.main3908-getw-fresh-replay-result.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
 source_generation_checks:generation.checks,independent_source_checks:reviewed.checks,replay_checks:checks.length,
 complete_replay_checks:checks,complete_unique_inputs:rows,
 complete_production:roster.files,whole_generation_result:U.identity(originalExpected),
 whole_independent_review:U.identity(expectedReview),original_failed_run:50575879140,
 original_failure_reclassified:false,actual_CPython_controls_executed:false,actual_HIA_executed:false,
 actual_Tensor_executed:false,actual_Torch_executed:false,full_frontend_qualified:false};
}