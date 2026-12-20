const U=new Function(load("R1071:identity"))(),git=new Function("return ("+load("R1071:git-code")+");")(),profile=JSON.parse(load("R1071:window1-profile")),input=JSON.parse(load("R1071:window1-pending-input"));
const allowed=new Set([input.complete_profile.blob_sha,profile.complete_plan_input_map.blob_sha,...Object.values(profile.complete_sources).map(x=>x.blob_sha),
"28a2e6593cf8b142515b2807308ed8d767c56275","89ba2a5740a2ec1f2c23c5602d14766874b014da","8f155d1fa1c2bd6feae4e5d13b41f24d71789cf7","4f837facdcb1ef0083e6226dc0309d7bf85745f0","e6328d3b020f9aaf391b60ad7185879825cfdecb","a422e4c7ab53d4b51d0360ccafc2501b97a20d3f","b126d086fe39ea8e74d43c57bd5245e36a81c364","1d8dc8fb2766ce9db01e0a218a29ab889c242e51"]);
const reads=[];let stores=0;
async function read(pin){
 if(!allowed.has(pin.blob_sha)||pin.blob_sha===input.window_input.complete_official_pins.log.blob_sha)throw Error("pending preparation forbids actual log or part bytes");
 const row={ordinal:reads.length,pin,status:"STARTED"};reads.push(row);
 const response=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});store("R1071:W1_PENDING_LAST_RESPONSE",{pin,response});
 const raw=response.structuredContent?.content;if(response.isError||typeof raw!=="string"){row.status="FAILED";row.complete_response=response;throw Error("full pending source/metadata unavailable");}
 const h=U.identity(raw);if(h.bytes!==pin.bytes||h.sha256!==pin.sha256||git(raw,U)!==pin.blob_sha)throw Error("whole pending metadata/source identity");
 row.status="PASS_COMPLETE_BYTES";store("R1071:W1_PENDING_LAST_RESPONSE",{pin,response:null,verified:true});return raw;
}
const host=new Function(load("R1071:loader")+";return loadMain3908Fixed1071Host;")();
const result=await host(input,{read,load:()=>null,store:()=>{stores++;throw Error("pending must not create any actual state");}},{execute_actual_window_bytes:false});
store("R1071:window1-pending-result",JSON.stringify(result,null,2)+"\n");
store("R1071:window1-pending-read-roster",JSON.stringify({complete_reads:reads,actual_state_stores:stores,original_log_reads:0,original_part_reads:0},null,2)+"\n");
text({operation:result.operation,result:result.complete_result,reads:reads.length,actualStateStores:stores});