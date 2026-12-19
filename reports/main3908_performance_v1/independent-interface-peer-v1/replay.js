async function replayMain3908PerformancePeer(recipe,io){
 const U=new Function(recipe.complete_identity_source)();
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 if(recipe.schema!=="heptatorch.main3908.performance.independent-peer-replay.v1")throw Error("exact peer recipe schema");
 const items=[{role:"program",pin:recipe.program},{role:"complete_original_input",pin:recipe.original_complete_input},
 ...recipe.complete_production_files.map(p=>({role:p.path,pin:p})),{role:"expected_complete_result",pin:recipe.expected_complete_result}];
 const received=await Promise.allSettled(items.map(async row=>{const raw=await io.readBlob(row.pin);if(typeof raw!=="string"||!same(U.identity(raw),row.pin))throw Error("whole peer input "+row.role);return raw;}));
 const raws={},read_roster=[];
 for(let i=0;i<items.length;i++){const v=received[i];if(v.status!=="fulfilled")throw v.reason;raws[items[i].role]=v.value;read_roster.push({ordinal:i,role:items[i].role,blob_sha:items[i].pin.blob_sha,identity:U.identity(v.value),complete_read:true});}
 const review=new Function(raws.program+";return reviewMain3908PerformanceInterfaces;")();
 const subject={complete_assembly_input_raw:raws.complete_original_input,complete_production_files:Object.fromEntries(recipe.complete_production_files.map(p=>[p.path,raws[p.path]]))};
 const result=review(subject,U),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==raws.expected_complete_result)throw Error("entire independent peer result differs byte for byte");
 return {schema:"heptatorch.main3908.performance.independent-peer-fresh-replay.v1",status:"PASS_ENTIRE_FINITE_SOURCE_PEER_REPLAY",
 complete_result:result,complete_result_identity:U.identity(raw),complete_read_roster:read_roster,
 complete_input_bytes:read_roster.reduce((n,r)=>n+r.identity.bytes,0),check_count:result.check_count,
 expected_output_byte_equal:true,Python_executed:false,native_executed:false,application_executed:false,archive_executed:false,performance_measured:false};
}
