async function readSourceCold70(pin,label,tools,state,U,G){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
if(!pin||!(/^[0-9a-f]{40}$/).test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||pin.bytes>16777216||!(/^[0-9a-f]{64}$/).test(pin.sha256))throw Error("Cold70 bounded complete SOURCE pin");
const forbidden=["1fad490edb97c22e8ef2a64b1567a27fa24910b1","c9524ed3a622ea546ef6f0f1388fa8bdac17e171","e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b","7470982e9cc28ea5ee68c757c9688bf6a02d53de"];
if(forbidden.includes(pin.blob_sha))throw Error("Cold70 forbidden payload or logical aggregate");
const key="Recovery41:raw:"+repo+":"+pin.blob_sha,old=state.get(key),rows=state.get("Cold70:SourceReadLedger")||[],row={ordinal:rows.length,label,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},origin:old===undefined?"fresh complete immutable Git GET":"previous complete immutable body in this fresh runtime",status:"PENDING"};rows.push(row);state.set("Cold70:SourceReadLedger",rows);
let raw=old;
if(raw===undefined){
 const guard="Cold70:issued:"+pin.blob_sha;if(state.get(guard)!==undefined)throw Error("Cold70 previous read incomplete; inspect without automatic retry");state.set(guard,{pin,label});
 const request={repository_full_name:repo,blob_sha:pin.blob_sha};
 let response;try{response=await tools.mcp__codex_apps__github_fetch_blob(request);}catch(error){row.status="READ_THROW";state.set("Cold70:SourceReadFailure:"+row.ordinal,{request,original_throw_type:typeof error,name:error?.name??null,message:error?.message??null,stack:error?.stack??null});state.set("Cold70:SourceReadLedger",rows);throw error;}
 if(response?.isError||typeof response?.structuredContent?.content!=="string"){row.status="READ_TOOL_ERROR";state.set("Cold70:SourceReadFailure:"+row.ordinal,{request,complete_response:response});state.set("Cold70:SourceReadLedger",rows);throw Error("Cold70 complete SOURCE unavailable "+label);}
 raw=response.structuredContent.content;row.complete_request=request;row.complete_SDK_JSON_identity=U.identity(JSON.stringify(response));
}
if(typeof raw!=="string"||!same(U.identity(raw),pin)||G(raw)!==pin.blob_sha){row.status="IDENTITY_MISMATCH";state.set("Cold70:SourceReadLedger",rows);throw Error("Cold70 full SOURCE identity "+label);}
if(old===undefined)state.set(key,raw);row.status="WHOLE_VERIFIED";state.set("Cold70:SourceReadLedger",rows);return raw;
}