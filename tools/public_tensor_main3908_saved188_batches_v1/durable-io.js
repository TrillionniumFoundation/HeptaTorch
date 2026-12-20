function createTensor3908IndependentBatchGithubIO(U,git,parseJSON,C,tools,state,namespace){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",records=[],unknown=[],stateFailures=[],savedRows=new Map();let quarantined=false;
const permittedSchemas=new Set(["heptatorch.public.tensor3908.independent-saved188-part.v1","heptatorch.public.tensor3908.independent-saved188-intent.v1","heptatorch.public.tensor3908.independent-saved188-index.v1","heptatorch.public.tensor3908.independent-saved188-root-checkpoint.v1"]);
function need(v,m){if(!v)throw Error("main3908 complete-global durable IO: "+m);}
need(state&&typeof state.get==="function"&&typeof state.set==="function"&&typeof namespace==="string"&&namespace.startsWith("tensor3908-independent188:")&&/^[A-Za-z0-9:._/-]{1,240}$/.test(namespace),"explicit synchronous durable-capture namespace");
need(typeof tools.mcp__codex_apps__github_fetch_blob==="function"&&typeof tools.mcp__codex_apps__github_create_blob==="function","only immutable Git blob read/create API");
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
function fullError(e){if(e===null||e===undefined)return{name:"NonErrorThrow",message:String(e),complete_stack:null,complete_thrown_value:e===null?{type:"null",value:null}:{type:"undefined"}};return{name:String(e.name||"Error"),message:String(e.message||e),complete_stack:typeof e.stack==="string"?e.stack:null};}
function put(key,value){
try{return state.set(key,C.unpack(C.pack(value)));}catch(original){
 const record={ordinal:stateFailures.length,key,complete_value:value,complete_original_exception:fullError(original)};stateFailures.push(record);
 const e=Error("main3908 complete-global durable IO: durable state write failed; complete value retained in local audit");
 e.complete_state_failure=record;e.detail={complete_state_failure:record,all_IO:records.slice(),unknown_creates:unknown.slice(),quarantined};throw e;
}
}
function putIO(){
 need(records.length<=128,"one member bounded complete IO ledger");
 for(const row of records){const encoded=C.render(C.pack(row)),prior=savedRows.get(row.ordinal);if(prior!==encoded){put(namespace+":IO:"+row.ordinal,row);savedRows.set(row.ordinal,encoded);}}
}
function capture(label,value){need(typeof label==="string"&&label.length<=200,"bounded complete capture label");put(namespace+":capture:"+label,value);return true;}
function fail(message,response,row,originalException=null){const e=Error("main3908 complete-global durable IO: "+message);e.complete_tool_response=response;e.detail={complete_IO_record:row,complete_original_exception:originalException,all_IO:records.slice(),unknown_creates:unknown.slice(),quarantined};capture("failure-"+records.length,{complete_tool_response:response,complete_error:fullError(e),complete_detail:e.detail});throw e;}
function explicit404(r){return r?.isError===true&&r.structuredContent?.error_code==="NOT_FOUND"&&String(r.structuredContent?.error_data?.status)==="404";}
function rawContent(r){return !r?.isError&&typeof r?.structuredContent?.content==="string"?r.structuredContent.content:null;}
async function get(sha,label){
const row={ordinal:records.length,operation:"GET_GIT_BLOB",label,blob_sha:sha,status:"DISPATCHED"};records.push(row);putIO();let response;
try{response=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:sha});}
catch(e){row.status="THROWN_READ";row.complete_exception=fullError(e);putIO();fail("complete read threw",null,row,row.complete_exception);}
capture("tool-response-"+row.ordinal,{complete_response:response});row.complete_tool_response_JSON_identity=U.identity(JSON.stringify(response));row.explicit_not_found=explicit404(response);
const raw=rawContent(response);
if(raw!==null){row.status="BODY_RECEIVED";row.complete_body_identity=U.identity(raw);row.complete_tool_response_body_is_recoverable_by_immutable_blob=true;capture("tool-response-"+row.ordinal,{verified_response_body_identity:row.complete_body_identity,blob_sha:sha,complete_tool_response_JSON_identity:row.complete_tool_response_JSON_identity,full_success_body_not_duplicated_in_memory:true});}
else{row.status=row.explicit_not_found?"EXPLICIT404":"MISSING_COMPLETE_BODY";row.complete_tool_response=response;}
putIO();return{response,raw,row};
}
async function read(pin,label){
need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=16777216&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete bounded immutable read pin");
const g=await get(pin.blob_sha,label);if(g.raw===null)fail("whole requested blob body unavailable",g.response,g.row);
if(!same(U.identity(g.raw),pin)||git(g.raw)!==pin.blob_sha)fail("entire requested blob identity mismatch",g.response,g.row);
g.row.status="WHOLE_VERIFIED";g.row.expected=pin;putIO();return g.raw;
}
async function publish(label,raw,expected){
need(typeof raw==="string"&&U.identity(raw).bytes<=16777216&&expected&&same(U.identity(raw),expected)&&git(raw)===expected.blob_sha,"complete captured immutable publication bytes");
const parsed=parseJSON(raw);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved&&permittedSchemas.has(parsed.value.schema)&&U.identity(raw).bytes<=1048576,"only new provenance containers/index/intent/checkpoint within1MiB; never old raw or member receipt");
need(!quarantined,"unknown mutation quarantines this publisher");
const key=namespace+":publication:"+label,old=state.get(key);if(old){need(old.expected.blob_sha===expected.blob_sha&&same(old.expected,expected),"same complete publication label");need(old.phase==="VERIFIED","a prior dispatched/unknown mutation is read-only evidence, never a publish retry");}
capture(label,{complete_raw:raw,expected});const probe=await get(expected.blob_sha,"publication-probe/"+label);
function verify(g){if(g.raw===null)return false;if(g.raw!==raw||!same(U.identity(g.raw),expected)||git(g.raw)!==expected.blob_sha)fail("entire immutable publication mismatch",g.response,g.row);g.row.status="WHOLE_PUBLICATION_VERIFIED";return true;}
if(verify(probe)){putIO();const result={...expected,complete_remote_readback_verified:true,existed_before:true,creation_status:"PREEXISTING_VERIFIED"};put(key,{phase:"VERIFIED",expected,result});capture(label,{complete_raw:null,expected,result,complete_bytes_saved_as_immutable_blob:true});return result;}
if(!probe.row.explicit_not_found)fail("unknown initial publication read",probe.response,probe.row);
if(quarantined||old?.phase==="CREATE_DISPATCHED"||old?.phase==="UNKNOWN_CREATE_OUTCOME")fail("read-only recovery required; do not recreate unknown mutation",probe.response,probe.row);
const row={ordinal:records.length,operation:"CREATE_GIT_BLOB",label,expected,status:"DISPATCHED"};records.push(row);put(key,{phase:"CREATE_DISPATCHED",expected,complete_raw:raw});putIO();let response,thrown,didThrow=false;
try{response=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,encoding:"utf-8",content:raw});}
catch(e){didThrow=true;thrown=e;response=null;}
row.complete_tool_response=response;if(didThrow)row.complete_exception=fullError(thrown);
const known=!didThrow&&!response?.isError&&response?.structuredContent?.sha===expected.blob_sha;
if(!known){row.status="UNKNOWN_CREATE_OUTCOME";quarantined=true;unknown.push({expected,label,complete_tool_response:response,complete_exception:didThrow?row.complete_exception:null});put(key,{phase:"UNKNOWN_CREATE_OUTCOME",expected,complete_raw:raw,complete_tool_response:response});putIO();capture("unknown-create-"+row.ordinal,{complete_raw:raw,expected,complete_tool_response:response,complete_exception:didThrow?row.complete_exception:null});const recovery=await get(expected.blob_sha,"readonly-unknown-create-recovery/"+label);const found=verify(recovery);row.readonly_recovery={whole_found:found,complete_tool_response:found?null:recovery.response};fail("unknown create retained; execution stopped after one read-only probe",response,row,didThrow?row.complete_exception:null);}
row.status="CREATED";put(key,{phase:"CREATED",expected,complete_raw:raw,complete_tool_response:response});putIO();const back=await get(expected.blob_sha,"complete-readback/"+label);
if(!verify(back))fail("created blob complete readback unavailable",back.response,back.row);
const result={...expected,complete_remote_readback_verified:true,existed_before:false,creation_status:"CREATED_AND_VERIFIED"};put(key,{phase:"VERIFIED",expected,result});capture(label,{complete_raw:null,expected,result,complete_bytes_saved_as_immutable_blob:true});putIO();return result;
}
async function claim(name){need(typeof name==="string"&&name.startsWith("tensor3908-independent188:")&&name.length<=200,"one explicit new independent batch guard; no old guard reuse");const key=namespace+":GUARD:"+name,old=state.get(key);if(old!==undefined&&old!==null)return old;put(key,{status:"CLAIMED_ONCE_IN_THIS_RUNTIME",name});return null;}
return Object.freeze({read,publish,capture,claim,audit:()=>({complete_IO:records.slice(),unknown_creates:unknown.slice(),complete_state_failures:stateFailures.slice(),quarantined,full_failure_tool_responses_preserved:true,successful_body_storage:"the requested immutable blob; complete response JSON identity is retained, duplicate success bodies are released",global_guard_is_runtime_local:true,Root_durable_one_attempt_START_required:true,new_independent_batch_namespace:true,maximum_IO_records:128,cumulative_IO_arrays_written_to_state:false,no_ref_operations:true})});
}
