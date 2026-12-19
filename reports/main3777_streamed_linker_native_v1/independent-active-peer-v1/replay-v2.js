async function replayMain3777ActivePeer(manifest,identity,readBlobRawString){
"use strict";
const cache=new Map(),reads=[];
async function get(row,label){
 if(!row||!/^[0-9a-f]{40}$/.test(row.blob_sha||"")||!Number.isSafeInteger(row.bytes)||row.bytes<0)throw Error("fixed source locator "+label);
 let raw=cache.get(row.blob_sha);if(raw===undefined){raw=await readBlobRawString(row.blob_sha);cache.set(row.blob_sha,raw);}
 if(typeof raw!=="string")throw Error("complete string required "+label);
 const pin=identity(raw);if(pin.bytes!==row.bytes||pin.sha256!==row.sha256)throw Error("whole immutable source changed "+label);
 reads.push({label,blob_sha:row.blob_sha,...pin});return raw;
}
const program=await get(manifest.program,"complete independent source peer");
const preparation=JSON.parse(await get(manifest.preparation,"complete pending producer"));
const basis=JSON.parse(await get(manifest.basis,"complete fixed peer basis"));
const guard_repair=JSON.parse(await get(manifest.guard_repair,"whole single-guard repair"));
const qualification_bundle=JSON.parse(await get(manifest.qualification_bundle,"whole actual26-input qualification"));
const plan_raw=await get(manifest.plan,"complete actual emitted63 plan");
const active_raw={};for(const[name,row]of Object.entries(manifest.active_raw))active_raw[name]=await get(row,"actual final "+name);
const interface_clauses=JSON.parse(await get(manifest.interface_clauses,"full interface clauses"));
const actual={evidence:{},object_reports:{}},q=qualification_bundle.complete_qualification;
for(const row of qualification_bundle.complete_26_historical_inputs){
 const raw=await get(row,"original historical "+row.name),item={raw,origin:{...(row.original_report_path===null?{}:{path:row.original_report_path}),blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}};
 const container=row.qualified_path.includes("/objects/")?actual.object_reports:actual.evidence;
 if(Object.hasOwn(container,row.name))throw Error("duplicate original actual role");
 const claimed=container===actual.evidence?q.evidence[row.name]:q.object_reports[row.name];
 if(!claimed||claimed.path!==row.qualified_path||claimed.bytes!==row.bytes||claimed.sha256!==row.sha256)throw Error("whole actual role map");
 container[row.name]=item;
}
const fresh_pending={};
for(const row of preparation.complete_production_roster){
 const raw=await get({blob_sha:row.blob,bytes:row.bytes,sha256:row.sha256},"fresh whole pending "+row.path);
 if(Object.hasOwn(fresh_pending,row.path))throw Error("duplicate pending path");
 fresh_pending[row.path]=raw;
}
const input={preparation,basis,guard_repair,recovery:basis.complete_original_builder_recovery,actual,qualification_bundle,plan:JSON.parse(plan_raw),plan_raw,fresh_pending,active_raw,interface_clauses};
const expected=await get(manifest.expected_result,"complete expected peer result");
const result=new Function("return ("+program+");")()(input,identity);
const raw=JSON.stringify(result,null,2)+"\n";
if(raw!==expected)throw Error("entire independent peer output not reproduced byte for byte");
const final=JSON.parse(await get(manifest.final_author_packet,"complete final author packet"));
const roster=JSON.parse(await get(manifest.final_author_roster,"complete final author56 roster"));
const predicted=new Map(result.whole_activated_output_files.map(r=>[r.path,r]));
if(final.complete_production_roster.length!==41||predicted.size!==41||roster.production_files!==41||roster.files.length!==56)throw Error("full final publication population");
const finalChecks=[];
for(const row of final.complete_production_roster){
 const wanted=predicted.get(row.path),published=roster.files.find(x=>x.path===row.path);
 if(!wanted||!published||wanted.bytes!==row.bytes||wanted.sha256!==row.sha256||published.blob!==row.blob||published.bytes!==row.bytes||published.sha256!==row.sha256)throw Error("final published source identity "+row.path);
 const original=await get({blob_sha:row.blob,bytes:row.bytes,sha256:row.sha256},"whole final production "+row.path);
 const embedded=final.complete_current_nonhistorical_files.find(x=>x.path===row.path);
 if(embedded&&embedded.content!==original)throw Error("final embedded source byte difference "+row.path);
 finalChecks.push({path:row.path,blob_sha:row.blob,bytes:row.bytes,sha256:row.sha256,whole_byte_readback:true});
}
if(final.complete_current_nonhistorical_files.length!==15||final.complete_historical_input_roster.length!==26)throw Error("final15 source plus26 original evidence");
return {schema:"heptatorch.main3777.active-controller-peer-complete-replay.v1",
status:"PASS_ENTIRE_SOURCE_PEER_REPRODUCED",complete_result:result,
result:identity(raw),complete_final_production_readbacks:finalChecks,
complete_fixed_readbacks:reads,unique_complete_blobs:cache.size,
original_qualification_reexecuted:false,Python_executed:false,native_executed:false,Torch_executed:false,
workflow_dispatched:false,refs_modified:false};
}