function createTensor188SingleMemberBoundary(deps,environment,namespace){
"use strict";
const {C,U,Git,Capture}=deps,events=[],stateEvents=[],values=[],objects=new Map(),latest=new Map(),captures=[],locals=[];
let halted=false;
const need=(v,m)=>{if(!v)throw Error("Tensor188 single member boundary: "+m);};
need(environment&&environment.tools&&environment.state&&typeof environment.state.get==="function"&&typeof environment.state.set==="function"&&typeof namespace==="string","explicit Root environment");
const limits={maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096};
function data(v,k){const d=v!==null&&(typeof v==="object"||typeof v==="function")?Object.getOwnPropertyDescriptor(v,k):null;need(!d||Object.hasOwn(d,"value"),"accessor refused before reading "+k);return d?.value;}
function ordinary(v,seen=new Set()){
 if(v===null||["undefined","string","number","boolean","bigint"].includes(typeof v))return;
 need(typeof v==="object"&&!seen.has(v)||seen.has(v),"unsupported function or symbol");
 if(seen.has(v))return;seen.add(v);
 need(!(v instanceof Error),"original Error is retained; legacy delivery is explicit data only");
 if(v instanceof Uint8Array){need(Object.getPrototypeOf(v)===Uint8Array.prototype&&Object.getOwnPropertySymbols(v).length===0,"ordinary binary only");return;}
 need(Array.isArray(v)||Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null,"ordinary tool response prototype");
 need(Object.getOwnPropertySymbols(v).length===0,"symbol property refused");
 for(const k of Object.getOwnPropertyNames(v)){const d=Object.getOwnPropertyDescriptor(v,k);need(d&&Object.hasOwn(d,"value"),"custom accessor refused before delivery");ordinary(d.value,seen);}
}
function descriptor(e){return{original_type:e===null?"null":typeof e,original_present:true};}
function facade(row,why){const v={schema:"heptatorch.public.tensor3908.single-member.legacy-delivery.v1",name:"RootSingleMemberOriginalValueRetained",message:why,stack:null,event_ordinal:row.ordinal,original_value_retained:true,not_the_original_value:true};row.complete_legacy_delivery=v;return v;}
function record(kind,args){
 need(events.length<65536,"bounded driver evidence tools; original phase4096 remains unchanged");
 const row={ordinal:events.length,kind,complete_original_arguments:args,called:false,return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined,complete_capture:null,secondary:[]};events.push(row);return row;
}
function captureOriginal(row){
 const cap=Capture(C,U,limits),entry={event_ordinal:row.ordinal,original_row:row,portable:null,raw:null,primary_capture_error:{present:false,value:undefined},instance:cap};captures.push(entry);
 try{const item=cap.record("single-member.original-event",{kind:row.kind,complete_original_arguments:row.complete_original_arguments,called:row.called,return_present:row.return_present,throw_present:row.throw_present,complete_original_return:row.complete_original_return,complete_original_throw:row.complete_original_throw});entry.portable=cap.snapshot();need(!item.capture_failed,"Root descriptor-only capture refused; complete original retained");row.complete_capture=entry.portable;return true;}
 catch(e){entry.primary_capture_error={present:true,value:e};halted=true;row.secondary.push({stage:"typed original capture",complete_original_throw:e});return false;}
}
async function callTool(name,args){
 need(!halted,"no external call after boundary failure");
 const row=record(name,args);
 try{ordinary(args);}catch(e){halted=true;row.secondary.push({stage:"request descriptors",complete_original_throw:e});captureOriginal(row);throw facade(row,"Request descriptors refused before external call");}
 row.called=true;
 try{const v=await environment.tools[name](args);row.return_present=true;row.complete_original_return=v;}
 catch(e){row.throw_present=true;row.complete_original_throw=e;}
 if(!captureOriginal(row))throw facade(row,"Root descriptor-only capture refused before legacy delivery");
 const value=row.throw_present?row.complete_original_throw:row.complete_original_return;
 try{ordinary(value);}catch(e){halted=true;row.secondary.push({stage:"legacy delivery",complete_original_throw:e});throw facade(row,"Exact original value is in the Root capture; ordinary legacy delivery refused");}
 if(row.throw_present)throw value;
 return value;
}
function valueRef(value){
 if(value!==null&&(typeof value==="object"||typeof value==="function")){if(objects.has(value))return objects.get(value);const n=values.length;objects.set(value,n);values.push(value);return n;}
 const n=values.length;values.push(value);return n;
}
function stateCall(kind,key,value){
 need(!halted,"no external state call after boundary failure");need(stateEvents.length<262144,"bounded driver state observations without cumulative copies");
 const row={ordinal:stateEvents.length,kind,key,value_reference:kind==="set"?valueRef(value):null,return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined};stateEvents.push(row);
 if(kind==="set")latest.set(key,value);
 try{const out=kind==="set"?environment.state.set(key,value):environment.state.get(key);row.return_present=true;row.complete_original_return=out;if(kind==="get")row.value_reference=valueRef(out);return out;}
 catch(e){row.throw_present=true;row.complete_original_throw=e;halted=true;
  const fail=record("state."+kind,{key,complete_pending_value:kind==="set"?value:undefined});fail.called=true;fail.throw_present=true;fail.complete_original_throw=e;row.complete_failure_event_ordinal=fail.ordinal;captureOriginal(fail);throw facade(fail,"State failed; original throw and complete pending value saved locally before delivery");
 }
}
const tools=Object.create(null);
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob","mcp__codex_apps__github_fetch","mcp__codex_apps__github_create_tree","mcp__codex_apps__github_create_commit","mcp__codex_apps__github_update_ref"]){
 need(typeof environment.tools[name]==="function","fixed tool "+name);tools[name]=args=>callTool(name,args);
}
const state=Object.freeze({get:key=>stateCall("get",key),set:(key,value)=>stateCall("set",key,value)});
function captureOperation(kind,request){const local={kind,complete_request:request,issued:false,return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined,complete_member_local_capture:null,secondary:[]};locals.push(local);return local;}
async function operation(kind,request,fn,after){
 const local=captureOperation(kind,request);local.issued=true;
 try{local.complete_original_return=await fn();local.return_present=true;}
 catch(e){local.complete_original_throw=e;local.throw_present=true;}
 if(after)try{local.complete_member_local_capture=after();}catch(e){local.secondary.push({stage:"retained wrapper capture",complete_original_throw:e});}
 if(local.throw_present)throw local.complete_original_throw;
 if(local.secondary.length)throw local.secondary[0].complete_original_throw;
 return local.complete_original_return;
}
function snapshot(){return{schema:"heptatorch.public.tensor3908.single-member.complete-local-boundary.v1",namespace,complete_tool_events:events,complete_state_events:stateEvents,complete_state_values:values,complete_latest_state_values:[...latest].map(([key,value])=>({key,value})),state_values_are_original_object_references_not_historical_array_copies:true,cumulative_state_history_copies:0,complete_operation_locals:locals,complete_capture_attempts:captures,halted,automatic_retry:false};}
function render(value){
 const local={complete_original_value:value,portable:null,raw:null,pin:null,throw_present:false,complete_original_throw:undefined,instance:null};captures.push(local);
 try{const cap=Capture(C,U,limits);local.instance=cap;const entry=cap.record("single-member.complete-packet",value);local.portable=cap.snapshot();need(!entry.capture_failed,"complete packet capture refused");local.raw=C.render(C.pack(local.portable));local.pin={blob_sha:Git.gitBlob(U.utf8(local.raw)),...U.identity(local.raw)};return{raw:local.raw,pin:local.pin};}
 catch(e){local.throw_present=true;local.complete_original_throw=e;halted=true;throw e;}
}
return Object.freeze({tools:Object.freeze(tools),state,operation,snapshot,render,descriptor,halted:()=>halted});
}
