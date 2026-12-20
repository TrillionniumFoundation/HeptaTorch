function createTensor3908WholeTextIO(U,UTF8,gitBlobSha,tools,load,store){
"use strict";
const repository="TrillionniumFoundation/HeptaTorch",prefix="T3908TW:BLOB:",events=[];
function record(event){if(event.durable_event_key===undefined){const n=load("T3908TW:IO_SEQUENCE")??0;need(Number.isSafeInteger(n)&&n>=0,"durable IO sequence");store("T3908TW:IO_SEQUENCE",n+1);event.durable_event_key="T3908TW:IO_EVENT:"+n;}store(event.durable_event_key,JSON.parse(JSON.stringify(event)));}
function need(v,s){if(!v)throw Error("Tensor3908 immutable IO: "+s);}
function fact(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete text pin within16MiB");}
function shape(r){return r?.structuredContent?.structuredContent??r?.structuredContent;}
function errorRecord(e){return{name:e?.name||"Error",message:String(e?.message??e),stack:typeof e?.stack==="string"?e.stack:null};}
async function read(pin){
 fact(pin);const event={ordinal:events.length,operation:"whole_read",pin,status:"STARTED"};events.push(event);record(event);
 let result;
 try{result=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repository,blob_sha:pin.blob_sha});}
 catch(e){event.status="FAILED_TOOL_CALL";event.complete_error=errorRecord(e);record(event);throw e;}
 try{const raw=shape(result)?.content;need(typeof raw==="string","complete original response content");const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&gitBlobSha(raw)===pin.blob_sha,"whole original text and both identities");event.status="PASS_COMPLETE_RAW";record(event);return raw;}
 catch(e){event.status="FAILED_WHOLE_READBACK";event.complete_tool_response=result;event.complete_error=errorRecord(e);record(event);throw e;}
}
async function publish(raw,label){
 need(typeof raw==="string"&&typeof label==="string"&&label.length>0&&label.length<=1024,"complete text and bounded label");
 const pin={blob_sha:gitBlobSha(raw),...U.identity(raw)};fact(pin);
 const key=prefix+pin.blob_sha,previous=load(key),event={ordinal:events.length,operation:"whole_publish",label,pin,status:"CAPTURED_BEFORE_CREATE"};events.push(event);record(event);
 if(previous){
  event.prior_state=previous.status;event.status="READ_ONLY_PREVIOUS_OUTCOME_PROBE";
  const returned=await read(pin);need(returned===raw,"exact prior whole bytes before reuse");const done={...pin,whole_readback:true};
  store(key,{status:"COMPLETE",pin:done,label,complete_raw:null,read_only_recovered_from:previous.status});event.status="PASS_ENTIRE_REUSED_BYTES";record(event);return done;
 }
 store(key,{status:"CAPTURED_BEFORE_CREATE",label,pin,complete_raw:raw});
 let result;
 try{result=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repository,content:raw,encoding:"utf-8"});}
 catch(e){const capture={status:"UNKNOWN_CREATE_STOP",label,pin,complete_raw:raw,complete_error:errorRecord(e)};store(key,capture);event.status="UNKNOWN_CREATE_STOP";event.complete_error=capture.complete_error;record(event);throw e;}
 if(shape(result)?.sha!==pin.blob_sha){store(key,{status:"UNKNOWN_CREATE_RESPONSE_STOP",label,pin,complete_raw:raw,complete_tool_response:result});event.status="UNKNOWN_CREATE_RESPONSE_STOP";event.complete_tool_response=result;record(event);throw Error("unknown create outcome; exact expected identity requires a read-only probe");}
 store(key,{status:"CREATED_READBACK_PENDING",label,pin,complete_raw:raw,complete_create_response:result});
 try{const returned=await read(pin);need(returned===raw,"entire newly published bytes independently read back");}
 catch(e){const saved=load(key);store(key,{...saved,status:"READBACK_FAILED_STOP",complete_error:errorRecord(e),complete_IO_snapshot:snapshot()});event.status="READBACK_FAILED_STOP";record(event);throw e;}
 const done={...pin,whole_readback:true};store(key,{status:"COMPLETE",label,pin:done,complete_raw:null});event.status="PASS_COMPLETE_CREATE_AND_READBACK";record(event);return done;
}
function snapshot(){return JSON.parse(JSON.stringify(events));}
return{read,publish,snapshot,gitBlobSha};
}
