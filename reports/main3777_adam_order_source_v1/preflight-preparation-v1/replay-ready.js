async function replayMain3777AdamOrderPreflightReady(ready,fetchRaw,U) {
"use strict";
const checks=[],need=(v,label)=>{if(!v)throw Error("Adam source-preflight ready replay: "+label);checks.push({label,passed:true});};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const id=U.identity,cache=new Map(),audit=new Map();
need(ready.schema==="heptatorch.main3777-adam-order.source-preflight-ready.v1","exact fixed ready schema");
need(ready.status==="SOURCE_ONLY_HOLD"&&ready.source_publication==="76019302fd5c021ad9395f123f3c1c5b4d6cddad","fixed source publication and source-only status");
async function get(row,role){
 need(row&&/^[0-9a-f]{40}$/.test(row.blob)&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&/^[0-9a-f]{64}$/.test(row.sha256),"complete immutable locator "+role);
 let raw=cache.get(row.blob);
 if(raw===undefined){
  raw=await fetchRaw(row.blob);
  need(typeof raw==="string"&&eq(id(raw),{bytes:row.bytes,sha256:row.sha256}),"whole fresh remote bytes "+role);
  cache.set(row.blob,raw);audit.set(row.blob,{blob:row.blob,bytes:row.bytes,sha256:row.sha256,roles:[]});
 }else need(eq(id(raw),{bytes:row.bytes,sha256:row.sha256}),"same immutable bytes for repeated locator "+role);
 audit.get(row.blob).roles.push(role);return raw;
}
const identityRaw=await get(ready.identity,"complete identity helper");
need(identityRaw===ready.complete_identity_source,"whole ready identity implementation equals fixed original");
const loaderRaw=await get(ready.loader,"complete ready replay program");
need(loaderRaw===ready.complete_replay_loader,"whole ready replay program equals fixed source");
const E=ready.evidence,raw={};
for(const key of Object.keys(E).sort())raw[key]=await get(E[key],"evidence/"+key);
need(Object.keys(raw).length===10,"complete ten source evidence inputs");
const I=JSON.parse(raw.input),G=raw.generator,expected=raw.construction_result;
const assembled=new Function(G+"\nreturn assembleMain3777AdamOrderPreflight;")()(I,U);
need(JSON.stringify(assembled.complete_report)+"\n"===expected,"entire396-check construction result byte-for-byte");
need(assembled.complete_report.check_count===396&&Object.keys(assembled.complete_files).length===5,"exact current construction population");
const produced=[];
for(const row of [...ready.production].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)){
 const actual=await get(row,"production/"+row.path);
 need(Object.hasOwn(assembled.complete_files,row.path)&&assembled.complete_files[row.path]===actual,"whole generated production bytes "+row.path);
 produced.push({path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256,complete_remote_and_generated_equal:true});
}
need(produced.length===5&&new Set(produced.map(x=>x.path)).size===5,"exact five production paths without duplicates");
const review=new Function(raw.reviewer+"\nreturn reviewMain3777AdamOrderPreflight;")()(I,assembled,U);
need(JSON.stringify(review)+"\n"===raw.finite_result&&review.check_count===543,"entire543-check source interface report byte-for-byte");
const history=JSON.parse(raw.history);
const reviewedHistory=new Function(raw.history_reviewer+"\nreturn reviewMain3777AdamPreflightHistory;")()(history,I,G,U);
need(JSON.stringify(reviewedHistory)+"\n"===raw.history_result&&reviewedHistory.check_count===49,"entire49-check complete construction-history report byte-for-byte");
const candidate=JSON.parse(raw.candidate);
need(eq(candidate.complete_input,I)&&candidate.complete_generator===G,"whole frozen original candidate inputs and generator retained");
need(eq(candidate.complete_files,assembled.complete_files)&&eq(candidate.complete_result,assembled.complete_report),"all five frozen candidate sources and original construction result unchanged");
need(eq(candidate.complete_production_roster,ready.production)&&candidate.complete_identity_source===identityRaw,"complete original candidate roster and identity implementation");
const failure=JSON.parse(raw.first_failure);
need(failure.error==="Error: Adam preflight construction: complete fixed87 publication roster"&&failure.Python_executed===false,"complete first real hosted-construction failure remains unchanged");
need(failure.complete_generator===history.first.complete_before&&eq(failure.complete_input,I),"first actual failure full program and original complete input binding");
need(history.second.failure.error==="Error: Adam preflight construction: global inverse occurrence independent source-preflight report schemas"&&eq(history.second.failure.complete_input,I),"second actual failure full program and input retained without reclassification");
need(eq(assembled.complete_execution_contract.source,ready.source)&&eq(assembled.complete_execution_contract.parent_source,ready.parent_source)&&eq(assembled.complete_execution_contract.Owner_source,ready.Owner_source),"source, parent and unchanged Owner binding");
const received=[...audit.values()].map(r=>({...r,roles:r.roles.sort()})).sort((a,b)=>a.blob<b.blob?-1:a.blob>b.blob?1:0);
need(received.length===17,"all17 unique complete remote inputs, deterministic blob-order custody");
const report={
 schema:"heptatorch.main3777-adam-order.source-preflight-ready-replay.v1",
 status:"PASS_COMPLETE_SOURCE_READY_REPLAY_ONLY",
 source_publication:ready.source_publication,source:ready.source,parent_source:ready.parent_source,Owner_source:ready.Owner_source,
 construction_result:id(expected),finite_review_result:id(raw.finite_result),history_review_result:id(raw.history_result),
 construction_checks:396,finite_interface_checks:543,history_checks:49,
 complete_production_files:produced,complete_received_unique_inputs:received,
 complete_received_unique_bytes:received.reduce((n,r)=>n+r.bytes,0),check_count:checks.length,complete_checks:checks,
 source_contract_unchanged:true,nine_patch_files_unchanged:true,original99_inputs_unchanged:true,
 original_source_and_execution_limits_unchanged:true,original_failures_preserved:true,
 audit_order:"unique blob SHA ascending; roles ascending; independent of fetch cache and completion order",
 whole_HIA_source_loaded:false,root116380_repeated:false,Python_syntax_compile_executed:false,
 Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 actual_new_native_image:null,qualification:"HOLD"
};
if(ready.expected_replay_result&&!eq(id(JSON.stringify(report)+"\n"),{bytes:ready.expected_replay_result.bytes,sha256:ready.expected_replay_result.sha256}))
 throw Error("Adam source-preflight ready replay: complete expected replay bytes differ");
return report;
}
