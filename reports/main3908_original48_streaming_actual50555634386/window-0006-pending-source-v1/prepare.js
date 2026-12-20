async function prepareFixed1071Window6Pending(input,readBlobRaw,U,gitBlobSha){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("fixed1071 window6 pending preparation: "+s);checks.push(s);};
need(input.schema==="heptatorch.main3908.fixed1071.window6-pending-preparation-input.v1","fixed preparation input");
need(typeof readBlobRaw==="function"&&typeof U.identity==="function"&&typeof gitBlobSha==="function","complete immutable read and identity interfaces");
const id=(raw,pin)=>typeof raw==="string"&&U.identity(raw).bytes===pin.bytes&&U.identity(raw).sha256===pin.sha256&&gitBlobSha(raw)===pin.blob_sha;
need(id(input.complete_host_input_raw,input.complete_host_input),"entire original host input text and Git identity");
const hostInput=JSON.parse(input.complete_host_input_raw);
need(hostInput.window_input.window===6&&!Object.hasOwn(hostInput.window_input,"execution_start"),"window6 and no actual execution START");
need(Object.keys(hostInput.window_input.prior_part_receipt_pins).length===0,"no previous part supplied");
const entries=input.complete_allowed_source_and_metadata_inputs;
need(Array.isArray(entries)&&entries.length===23,"exact loader plus22 source and metadata inputs");
const bySha=new Map(entries.map(r=>[r.pin.blob_sha,r]));
need(bySha.size===23,"unique immutable preparation inputs");
need(JSON.stringify(Object.keys(hostInput.window_input.complete_official_pins).sort())===JSON.stringify(["artifacts","jobs","log","run"])&&Object.values(hostInput.window_input.complete_official_pins).every(p=>p===null),"all four W6 official inputs explicitly pending; no inherited log or fabricated identity");
const reads=[],captured={};let stateLoads=0,stateStores=0;
async function read(pin){
 const allowed=bySha.get(pin.blob_sha);
 need(allowed&&pin.bytes===allowed.pin.bytes&&pin.sha256===allowed.pin.sha256,"allowlisted complete input "+pin.blob_sha);
 const row={ordinal:reads.length,role:allowed.role,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},status:"STARTED"};reads.push(row);
 let raw;
 try{raw=await readBlobRaw(row.pin);need(id(raw,pin),"whole exact source or metadata "+allowed.role);row.status="PASS_COMPLETE_BYTES";}
 catch(error){row.status="FAILED";row.error={name:error.name,message:error.message,stack:error.stack??null};throw error;}
 if(["metadata:plan","metadata:collection","profile","plan-input-map","source:json"].includes(allowed.role))captured[allowed.role]=raw;
 return raw;
}
const loaderRaw=await read(input.complete_loader);
const loader=new Function(loaderRaw+";return loadMain3908Fixed1071Host;")();
const result=await loader(hostInput,{read,load:()=>{stateLoads++;return null;},store:()=>{stateStores++;throw Error("pending mode must not write actual state");}},{execute_actual_window_bytes:false});
need(result.operation==="pending-no-window-read","unchanged original loader remained pending");
need(result.complete_result.status==="HOLD_EXPLICIT_ACTUAL_WINDOW_EXECUTION_REQUIRED","actual execution remains HOLD");
need(result.complete_result.window===6&&result.complete_result.actual_START_created===false,"window6 has no actual START");
need(stateLoads===0&&stateStores===0,"no actual state load or store");
for(const key of ["original_log_reads","original_stream_decodes","original_byte_publications","originalZIP_reads"])need(result.complete_result[key]===0,"zero "+key);
need(result.originalZIP_read===false&&result.native_or_Torch_executed===false&&result.numerical_semantics_executed===false,"original payload and runtime boundary unchanged");
need(reads.length===23&&reads.every(r=>r.status==="PASS_COMPLETE_BYTES"),"all23 whole source and metadata reads completed");
const profile=JSON.parse(captured.profile),map=JSON.parse(captured["plan-input-map"]);
const expected=[["loader",input.complete_loader],["profile",hostInput.complete_profile],...Object.entries(profile.complete_sources).map(([n,p])=>["source:"+n,p]),["plan-input-map",profile.complete_plan_input_map],...Object.entries(map.complete_originals).map(([n,p])=>["metadata:"+n,p])];
need(expected.length===23&&expected.every(([role,p])=>entries.some(e=>e.role===role&&e.pin.blob_sha===p.blob_sha&&e.pin.bytes===p.bytes&&e.pin.sha256===p.sha256)),"allowed registry exactly reproduces original profile and metadata map");
const parseExact=new Function(captured["source:json"])(),parsedPlan=parseExact(captured["metadata:plan"]),parsedCollection=parseExact(captured["metadata:collection"]);
need([parsedPlan,parsedCollection].every(v=>v.stats.complete_parse&&v.stats.duplicate_keys_rejected&&v.stats.all_unsafe_numeric_lexemes_preserved),"lossless complete projection including all original physical integer lexemes");
const plan=parsedPlan.value,collection=parsedCollection.value,w=plan.complete_windows[6];
const refs=w.file_ordinals.map(o=>plan.complete_files[o]);
const finishing=refs.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))===6);
const deferred=refs.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))>6);
const prior=[...new Set(finishing.flatMap(f=>f.complete_parts.filter(p=>p.window<6).map(p=>p.ordinal)))].sort((a,b)=>a-b);
const ordinal=f=>plan.complete_files.indexOf(f);
need(JSON.stringify(finishing.map(ordinal))===JSON.stringify(result.complete_result.expected_finishing_file_ordinals),"original executor exact finishing set");
need(JSON.stringify(prior)===JSON.stringify(result.complete_result.required_prior_part_ordinals),"original executor exact prior part set");
const projection={
 schema:"heptatorch.main3908.fixed1071.window6-complete-source-plan-projection.v1",
 complete_plan_identity:map.complete_originals.plan,complete_collection_identity:map.complete_originals.collection,
 complete_window_plan:w,complete_window_collection:collection.complete_windows[6],
 complete_referenced_files:refs,complete_finishing_file_ordinals:finishing.map(ordinal),
 complete_deferred_file_ordinals:deferred.map(ordinal),complete_required_prior_part_ordinals:prior,
 actual_original_bytes_received:0,actual_START_created:false,
 note:"Complete prepared metadata only. A referenced file whose last part belongs to a later window is not a completed whole file in window6."
};
return{
 schema:"heptatorch.main3908.fixed1071.window6-pending-preparation-replay.v1",
 status:"PASS_SOURCE_METADATA_PREPARATION_ACTUAL_WINDOW6_HOLD",
 complete_original_pending_output:result,
 complete_read_ledger:{complete_reads:reads,actual_state_loads:stateLoads,actual_state_stores:stateStores,original_log_reads_during_pending:0,original_part_reads:0,original_stream_decodes:0,original_byte_publications:0,actual_START_created:false},
 complete_plan_projection:projection,
 complete_checks:checks.slice().sort()
};
}
