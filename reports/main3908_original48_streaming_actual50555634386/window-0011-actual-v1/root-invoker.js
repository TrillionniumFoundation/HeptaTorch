async function invokeRootFixed1071Window11Once(tools,state,U,gitBlob,C,notify){
"use strict";
const ns="Window11Actual24",n=11,guard="FIXED1071_ACTUAL_WINDOW:"+n,read=key=>state.get(key),write=(key,value)=>state.set(key,value);
function need(v,m){if(!v)throw Error("Root W11 once: "+m);}
const savedInput=read(ns+":ActualInput"),proof=read(ns+":GOPublication"),bank=read(ns+":SourceBank"),allowed=new Map(read(ns+":SourcePins").map(p=>[p.blob_sha,p]));
need(savedInput&&savedInput.data.window_input.window===n,"exact actual window");
need(proof?.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&proof.expected_parent_lease_verified===true&&proof.force===false,"published whole GO/input/START tree");
for(const p of [savedInput.pin,read(ns+":START").pin,read(ns+":GO").pin,read(ns+":Invoker").pin])need(proof.complete_roster.some(f=>f.blob_sha===p.blob_sha&&f.bytes===p.bytes&&f.sha256===p.sha256),"exact published actual dependency");
need(!read(ns+":one-call")&&!read(guard),"no prior actual invocation or executor guard");
need(savedInput.raw===JSON.stringify(savedInput.data,null,2)+"\n","whole saved actual input");
need(U.identity(savedInput.raw).bytes===savedInput.pin.bytes&&U.identity(savedInput.raw).sha256===savedInput.pin.sha256&&gitBlob(savedInput.raw)===savedInput.pin.blob_sha,"actual input complete identity");
const loader=read(ns+":Loader"),loaderRaw=bank[loader.blob_sha],lr=U.identity(loaderRaw);
need(lr.bytes===loader.bytes&&lr.sha256===loader.sha256&&gitBlob(loaderRaw)===loader.blob_sha,"unchanged entire host loader");
const calls=[],sourceReads=[],owned=new Set(),failures=[],throws=[],priorGuard=read("FIXED1071_ACTUAL_WINDOW:10");
function plainThrow(e){return e instanceof Error?{kind:"Error",name:e.name,message:e.message,stack:e.stack,complete_own_properties:Object.fromEntries(Object.getOwnPropertyNames(e).map(k=>[k,e[k]]))}:{kind:"thrown-non-Error",complete_value:e};}
function ownedWrite(key,value){write(key,value);owned.add(key);if(value&&typeof value==="object"&&/UNKNOWN|FAIL|PENDING_READ|PROBE_REQUIRED/.test(String(value.status??"")))failures.push({key,complete_value:value});if(key===guard&&Array.isArray(value?.completed_part_indexes)){const count=value.completed_part_indexes.length;if(count===0||count%3===0)notify({window:n,phase:value.status,complete_part_indexes:count});}}
const wrapped={};
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"])wrapped[name]=async args=>{
 const event={ordinal:calls.length,tool:name,status:"DISPATCHED",complete_request_identity:U.identity(C.render(C.pack(args))),complete_request_descriptor:name.endsWith("create_blob")?{repository_full_name:args.repository_full_name,encoding:args.encoding,complete_content:{blob_sha:gitBlob(args.content),...U.identity(args.content)}}:args};calls.push(event);write(ns+":complete-tool-calls",calls);
 try{
  const response=await tools[name](args),encoded=C.render(C.pack(response));event.complete_original_response_identity=U.identity(encoded);event.status=response?.isError?"TOOL_ERROR":"RETURNED";
  const body=response?.structuredContent?.content;
  if(name.endsWith("fetch_blob")&&!response?.isError&&typeof body==="string")event.complete_response_body={blob_sha:gitBlob(body),...U.identity(body),original_response_body_persisted_by_immutable_Git:true};
  else event.complete_original_response=response;
  if(response?.isError){event.complete_original_request=args;failures.push({call:event.ordinal,complete_response:response});}
  write(ns+":complete-tool-calls",calls);return response;
 }catch(e){const p=plainThrow(e);event.status="THROWN";event.complete_original_request=args;event.complete_original_throw=p;throws.push({ordinal:event.ordinal,tool:name,complete_original_throw:p});write(ns+":complete-tool-calls",calls);write(ns+":complete-tool-throws",throws);throw e;}
};
const io={tools:wrapped,load:read,store:ownedWrite,read:async p=>{
 const q=allowed.get(p.blob_sha),raw=bank[p.blob_sha];need(q&&q.bytes===p.bytes&&q.sha256===p.sha256&&typeof raw==="string","fixed complete SOURCE allowlist");
 const d=U.identity(raw);need(d.bytes===p.bytes&&d.sha256===p.sha256&&gitBlob(raw)===p.blob_sha,"complete original SOURCE identity");
 sourceReads.push(p);write(ns+":complete-source-reads",sourceReads);return raw;
}};
write(ns+":one-call",{status:"DISPATCHED_ONCE",window:n,actual_input:savedInput.pin,START:read(ns+":START").pin,GO:read(ns+":GO").pin,GO_publication:proof.commit});
let result,originalThrow=null,returned=false;
try{
 result=await new Function(loaderRaw+";return loadMain3908Fixed1071Host;")()(savedInput.data,io,{execute_actual_window_bytes:true});
 write(ns+":complete-return",result);returned=true;
 write(ns+":complete-return-raw",JSON.stringify(result,null,2)+"\n");
}catch(e){originalThrow=plainThrow(e);write(ns+":complete-throw",originalThrow);}
const capture={schema:"heptatorch.root.fixed1071.W11.complete-invocation-capture.v1",returned,complete_return:returned?result:undefined,complete_original_throw:originalThrow,complete_input:savedInput.pin,complete_source_reads:sourceReads,complete_tool_calls:calls,complete_original_tool_throws:throws,complete_owned_states:[...owned].map(key=>({key,complete_value:read(key)})),complete_unknown_or_failure_history:failures,old_W10_guard_before:priorGuard,old_W10_guard_after:read("FIXED1071_ACTUAL_WINDOW:10"),original_job_log_API_calls:0,actual_invocations:1,no_automatic_retry:true};
write(ns+":complete-capture",capture);
const captureRaw=C.render(C.pack(capture));write(ns+":complete-capture-raw",captureRaw);write(ns+":complete-capture-pin",{blob_sha:gitBlob(captureRaw),...U.identity(captureRaw)});
need(C.render(C.pack(priorGuard))===C.render(C.pack(read("FIXED1071_ACTUAL_WINDOW:10"))),"old W10 guard remains unchanged");
write(ns+":one-call",{...read(ns+":one-call"),status:returned?"RETURN_CAPTURED":"ORIGINAL_THROW_CAPTURED"});
const summary={status:returned?result.complete_result.status:"ORIGINAL_THROW_CAPTURED",window:n,actual_invocations:1,source_reads:sourceReads.length,actual_tool_calls:calls.length,complete_original_tool_throws:throws.length,complete_capture:read(ns+":complete-capture-pin"),complete_original_return:returned?{blob_sha:gitBlob(read(ns+":complete-return-raw")),...U.identity(read(ns+":complete-return-raw"))}:null,old_W10_guard_unchanged:true};
write(ns+":summary",summary);return summary;
}
