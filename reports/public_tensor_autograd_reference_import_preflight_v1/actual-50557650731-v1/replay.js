async function replayActualAutogradImporterPreflight(packet, readBlobRawString) {
 const U=new Function(packet.complete_identity_source)(),cache=new Map(),reads=[];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function identity(raw,pin,label){if(typeof raw!=="string")throw Error(label+" entire raw string");const got=U.identity(raw);if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error(label+" whole bytes/SHA");}
 identity(packet.complete_identity_source,packet.identity,"complete identity source");
 async function read(pin,label){if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);identity(raw,pin,label);return raw;}const raw=await readBlobRawString(pin.blob_sha);identity(raw,pin,label);cache.set(pin.blob_sha,raw);reads.push({label,...pin});return raw;}
 const input={};
 for(const [key,pin] of Object.entries(packet.official))input[key]=await read(pin,"official "+key);
 for(const [key,pin] of Object.entries(packet.source_files))input[key]=await read(pin,"source "+key);
 const code=await read(packet.review_program,"complete actual reviewer");
 const parseSource=await read(packet.strict_json,"strict exact JSON parser");
 await read(packet.identity,"complete identity source");
 const original=await read(packet.expected_original_report,"complete original CPython report");
 const expected=await read(packet.expected_complete_admission,"complete original host admission");
 const repair=JSON.parse(await read(packet.source_repair_ready,"complete source repair Ready"));
 const deferred=JSON.parse(await read(packet.original_deferred_roster,"exact deferred source roster"));
 const review=new Function(code+"\nreturn reviewAutogradImporterActualReceipt;")(),parse=new Function(parseSource)();
 const value=review(input,U,parse),raw=JSON.stringify(value,null,2)+"\n";
 if(value.complete_original_report_raw!==original||raw!==expected||value.checks!==521||value.status!=="PASS_COMPLETE_ACTUAL_CPYTHON_IMPORTERS_ONLY")throw Error("whole actual result differs");
 identity(raw,packet.expected_complete_admission,"whole actual admission replay");
 if(!same(value.seven_exact_production_candidates,repair.deferred_seven_production.exact_after_sources)||!same(repair.deferred_seven_production.roster,packet.original_deferred_roster))throw Error("all seven original formal candidates");
 if(!Array.isArray(deferred)||deferred.length!==7)throw Error("complete seven-row deferred roster");
 for(let i=0;i<7;i++){const target=value.seven_exact_production_candidates[i],row=deferred[i];if(row.path!==target.path||row.blob_sha!==target.blob_sha||row.bytes!==target.bytes||row.sha256!==target.sha256)throw Error("deferred source identity "+i);}
 return {schema:"heptatorch.autograd-import-preflight.actual-replay.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_IMPORTERS_REPLAY_ONLY",source_checks:521,original_report:packet.expected_original_report,complete_admission:packet.expected_complete_admission,seven_formal_candidates:value.seven_exact_production_candidates,complete_input_reads:reads,unique_blobs:reads.length,complete_bytes:reads.reduce((n,x)=>n+x.bytes,0),original_log_fetched_again:false,new_Python_or_native_or_Torch_executed:false,refs_written:false,artifact_ZIP_received:false};
}
