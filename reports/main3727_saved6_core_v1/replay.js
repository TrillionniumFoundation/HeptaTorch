function replayMainSaved6Core(packet,parents,onProgress) {
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error(m);};
need(packet.schema==="heptatorch.main3727-saved6.complete-reproduction-packet.v1","fixed packet schema");
const files=packet.complete_files;
const U=new Function(files["identity.js"])();
need(U.identity(files["identity.js"]).sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565","original identity implementation");
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(Object.keys(files).sort().join("\n")===packet.production_roster.map(x=>x.name).sort().join("\n"),"complete nine-file production population");
for(const row of packet.production_roster)need(equal(U.identity(files[row.name]),{bytes:row.bytes,sha256:row.sha256}),"full production bytes "+row.name);
const small=JSON.parse(files["source-inputs.json"]),lock=JSON.parse(files["source-lock.json"]);
need(equal(U.identity(parents.main_source),lock.main.source)&&equal(U.identity(parents.donor_source),lock.donor.source),"two complete immutable parents");
need(files["owners.hepta"]===small.complete_Owner,"exact complete Owner literal");
const input={main_source:parents.main_source,donor_source:parents.donor_source,Owner:small.complete_Owner,rng:small.complete_rng,helpers:small.complete_helpers,scoped_parser:small.complete_original_scoped_reviewer};
const built=new Function(files["compose.js"])()(input,U);
const compositionRaw=JSON.stringify(built.report,null,2)+"\n";
need(equal(U.identity(compositionRaw),packet.expected.complete_composition_report),"whole actual composition report equals frozen report");
need(built.fragment===files["added-functions.hepta"],"all fifty emitted full bodies equal production fragment");
need(equal(U.identity(built.source),lock.candidate),"actual whole derived candidate identity");
if(onProgress)onProgress({stage:"complete-source-composed",source:U.identity(built.source),functions:built.report.candidate_functions});
const review=new Function(files["source-review.js"])()(input,built,U);
const reviewRaw=JSON.stringify(review,null,2)+"\n";
need(equal(U.identity(reviewRaw),packet.expected.complete_source_review),"whole actual ABI/CFG/source report equals frozen report");
need(review.counts.explicit_checks===502325&&review.counts.aggregate_functions===3777&&review.counts.Owner_imports===21,"actual complete review population");
return {receipt:{schema:"heptatorch.main3727-saved6.complete-reproduction-receipt.v1",status:"PASS_EXACT_SOURCE_COMPOSITION_AND_SCOPED_REVIEW_ONLY",explicit_reproduction_checks:checks,complete_composition_report:U.identity(compositionRaw),complete_source_review:U.identity(reviewRaw),source:U.identity(built.source),Owner:U.identity(input.Owner),source_check_count:review.counts.explicit_checks,source_call_sites:review.counts.call_sites,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"},complete_composition_report:built.report,complete_source_review:review};
}
return replayMainSaved6Core;