function createTensor3908RootPhaseCapture(deps,environment,binding){
"use strict";
const {U,Git,C,Capture}=deps,ns="RootTensor188TwoPhase:"+binding.scope_id+":"+String(binding.member_ordinal).padStart(3,"0");
const need=(v,s)=>{if(!v)throw Error("Tensor188 Root phase wrapper: "+s);};
need(environment&&environment.tools&&environment.state&&typeof environment.state.get==="function"&&typeof environment.state.set==="function","explicit Root tools and synchronous state");
need(Number.isSafeInteger(binding.member_ordinal)&&binding.member_ordinal>=1&&binding.member_ordinal<=187&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(binding.scope_id),"one remaining member in existing independent scope");
const calls={A:false,B:false},locals={A:null,B:null};let active=null,batch=null,sessionBlocked=false;
function id(raw){return{blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
function data(v,key){let p=v,seen=new Set();while(p!==null&&(typeof p==="object"||typeof p==="function")){need(!seen.has(p),"no descriptor prototype cycle");seen.add(p);const d=Object.getOwnPropertyDescriptor(p,key);if(d)return Object.hasOwn(d,"value")?d.value:undefined;p=Object.getPrototypeOf(p);}return undefined;}
function strictBinary(value){
 need(Object.getPrototypeOf(value)===Uint8Array.prototype&&Object.getOwnPropertySymbols(value).length===0,"only original plain Uint8Array without custom prototype/symbols");
 const getter=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(Uint8Array.prototype),"length").get,length=Reflect.apply(getter,value,[]);
 for(const key of Object.getOwnPropertyNames(value)){const d=Object.getOwnPropertyDescriptor(value,key);need(/^(0|[1-9][0-9]*)$/.test(key)&&Number(key)<length&&d&&Object.hasOwn(d,"value"),"binary custom property/accessor refused before slice");}
}
function descriptorDelivery(value){
 const seen=new Set();
 function walk(v){
  if(v===null||typeof v!=="object")return typeof v==="function"||typeof v==="symbol"?"unsupported primitive":null;
  if(seen.has(v))return null;seen.add(v);
  if(v instanceof Error)return "Error retained only in Root typed capture";
  if(v instanceof Uint8Array){try{strictBinary(v);}catch{return "custom binary properties refused before legacy delivery";}return null;}
  const array=Array.isArray(v),p=Object.getPrototypeOf(v);
  if(!array&&p!==Object.prototype&&p!==null)return "unsupported object prototype";
  if(Object.getOwnPropertySymbols(v).length)return "symbol properties unsupported by legacy capture";
  for(const key of Object.getOwnPropertyNames(v)){
   const d=Object.getOwnPropertyDescriptor(v,key);if(!d||!Object.hasOwn(d,"value"))return "custom accessor refused before delivery";
   if(!array&&!d.enumerable)return "nonenumerable plain fields unsupported by legacy capture";
   const problem=walk(d.value);if(problem)return problem;
  }
  return null;
 }
 return walk(value);
}
function clonePlain(value,seen=new Map()){
 if(value===null||typeof value!=="object")return value;
 if(value instanceof Error)return value;
 if(seen.has(value))return seen.get(value);
 if(value instanceof Uint8Array){const out=Uint8Array.prototype.slice.call(value);seen.set(value,out);return out;}
 const out=Array.isArray(value)?[]:Object.create(null);seen.set(value,out);
 for(const key of Object.getOwnPropertyNames(value)){if(Array.isArray(value)&&key==="length")continue;const d=Object.getOwnPropertyDescriptor(value,key);if(!d||!Object.hasOwn(d,"value"))return value;Object.defineProperty(out,key,{value:clonePlain(d.value,seen),enumerable:d.enumerable,writable:true,configurable:true});}
 return out;
}
function facade(event,why){return Object.freeze({schema:"heptatorch.public.tensor3908.Root-original-value-delivery-boundary.v1",name:"RootOriginalValueRetained",message:"The exact original value is retained in the Root phase event; this is only a data-only legacy failure delivery.",phase:active?.phase??null,event_ordinal:event.ordinal,reason:why,not_the_original_value:true,original_preserved:true});}
function newEvent(kind,args){
 need(active,"no tool or state use outside one active phase");
 if(active.events.length>=4096){if(active.overflow_event===null)active.overflow_event={kind,complete_original_arguments:args};active.halted=true;throw{schema:"RootTensor188EventLimit",event_limit:4096,original_overflow_saved:true};}
 const event={ordinal:active.events.length,kind,complete_original_arguments:args,called:false,returned:false,thrown:false,complete_original_return:undefined,complete_original_throw:undefined,delivery_changed:false,delivery_reason:null};
 active.events.push(event);return event;
}

function binaryAliases(value){
 const objects=new Set(),binaries=new Map(),rows=[];
 function walk(v,path){
  if(v===null||typeof v!=="object")return;
  if(v instanceof Uint8Array){strictBinary(v);if(binaries.has(v)){rows.push({path:path.slice(),target:binaries.get(v).slice()});need(rows.length<=4096,"bounded binary alias map");}else binaries.set(v,path.slice());return;}
  if(objects.has(v))return;objects.add(v);
  for(const key of Object.getOwnPropertyNames(v)){if(Array.isArray(v)&&key==="length")continue;const d=Object.getOwnPropertyDescriptor(v,key);if(d&&Object.hasOwn(d,"value"))walk(d.value,path.concat(Array.isArray(v)?Number(key):key));}
 }
 walk(value,[]);return rows;
}
function restoreBinaryAliases(packet){
 need(packet&&Array.isArray(packet.complete_shared_binary_references)&&packet.complete_shared_binary_references.length<=4096,"complete bounded binary reference map");
 function locate(path){let v=packet;for(const k of path){need(v&&typeof v==="object"&&Object.hasOwn(v,k),"complete existing binary reference path");const d=Object.getOwnPropertyDescriptor(v,k);need(d&&Object.hasOwn(d,"value"),"data-only binary reference path");v=d.value;}return v;}
 for(const row of packet.complete_shared_binary_references){const source=locate(row.target),old=locate(row.path);need(source instanceof Uint8Array&&old instanceof Uint8Array&&source.length===old.length&&source.every((v,i)=>v===old[i]),"binary reference bytes remain exact");const parent=locate(row.path.slice(0,-1));parent[row.path[row.path.length-1]]=source;}
 return packet;
}
function stopDelivery(event,why){event.delivery_changed=true;event.delivery_reason=why;active.boundary_refusals.push(event.ordinal);active.halted=true;const sent=facade(event,why);event.complete_legacy_delivery=sent;event.legacy_delivery_thrown=true;throw sent;}
function before(event){
 const problem=descriptorDelivery(event.complete_original_arguments);if(problem)stopDelivery(event,problem);
 event.complete_original_arguments=clonePlain(event.complete_original_arguments);
 if(active.halted){event.blocked_after_prior_failure=true;const sent=facade(event,"prior state/boundary failure stopped external calls");event.complete_legacy_delivery=sent;event.legacy_delivery_thrown=true;throw sent;}
}
function deliver(event,value,throwing){
 const problem=descriptorDelivery(value);if(problem)stopDelivery(event,problem);
 event.legacy_delivery_thrown=throwing;event.complete_legacy_delivery=clonePlain(value);
 if(throwing)throw value;return value;
}
function observeSync(kind,args,call){
 const event=newEvent(kind,args);before(event);event.called=true;let value,thrown=false;
 try{value=call();event.returned=true;event.complete_original_return=value;}
 catch(e){thrown=true;value=e;event.thrown=true;event.complete_original_throw=e;if(kind.startsWith("state."))active.halted=true;}
 return deliver(event,value,thrown);
}
async function observeAsync(kind,args,call){
 const event=newEvent(kind,args);before(event);event.called=true;let value,thrown=false;
 try{value=await call();event.returned=true;event.complete_original_return=value;}
 catch(e){thrown=true;value=e;event.thrown=true;event.complete_original_throw=e;}
 return deliver(event,value,thrown);
}
const wrappedTools={};
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"]){
 need(typeof environment.tools[name]==="function","only the two immutable Git blob tools");
 wrappedTools[name]=args=>observeAsync(name.endsWith("fetch_blob")?"tool.GET":"tool.CREATE",args,()=>environment.tools[name](args));
}
const wrappedState={get:key=>observeSync("state.get",{key},()=>environment.state.get(key)),set:(key,value)=>observeSync("state.set",{key,value},()=>environment.state.set(key,value))};
function attach(exactBatch){need(batch===null&&exactBatch&&typeof exactBatch.runRead==="function"&&typeof exactBatch.runPublish==="function"&&typeof exactBatch.readCapture==="function"&&typeof exactBatch.publicationCapture==="function","one retained original batch object");batch=exactBatch;}
async function invoke(phase,request,readCapturedContainer){
 need(phase==="A"||phase==="B","one original phase");need(batch&&active===null&&!calls[phase]&&!sessionBlocked,"no repeated phase or continuation after a failed phase");
 need(binding.wrapper_source_publication&&/^[0-9a-f]{40}$/.test(binding.wrapper_source_publication)&&binding.authorization==="ROOT_REVIEWED_TENSOR188_TWO_PHASE_WRAPPER_V1","Root published wrapper and explicit invocation authorization");
 calls[phase]=true;
 const local={schema:"heptatorch.public.tensor3908.Root-phase-local-capture.v1",phase,scope_id:binding.scope_id,member_ordinal:binding.member_ordinal,complete_request:request,events:[],boundary_refusals:[],overflow_event:null,halted:false,operation_called:false,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_inner_capture:null,inner_capture_callback_count:0,complete_inner_original_return:null,complete_inner_original_throw:null,complete_portable_snapshot:null,complete_capture_raw:null,complete_capture_identity:null,complete_renderer_throw:{present:false,value:undefined},complete_capture_throw:{present:false,value:undefined},secondary:[],capture_instance:null,source_binding:binding};
 locals[phase]=local;active=local;
 let setupThrow=false,setupValue;
 try{
  const key=ns+":"+phase+":issued",prior=wrappedState.get(key);
  need(prior===undefined||prior===null,"persistent Root phase scope already issued");
  wrappedState.set(key,{status:"ROOT_PHASE_ISSUED_ONCE",phase,scope_id:binding.scope_id,member_ordinal:binding.member_ordinal,wrapper_source_publication:binding.wrapper_source_publication});
  local.operation_called=true;
  const captured=snapshot=>{need(local.inner_capture_callback_count===0,"one original final capture callback");local.inner_capture_callback_count++;local.complete_inner_capture=snapshot;};
  try{
   const value=phase==="A"?await batch.runRead(request,captured):await batch.runPublish(request,async p=>observeAsync("captured-container.read",{pin:p},()=>readCapturedContainer(p)),captured);
   local.complete_primary_return={present:true,value};
  }catch(e){local.complete_primary_throw={present:true,value:e};}
 }catch(e){setupThrow=true;setupValue=e;if(!local.operation_called)local.complete_primary_throw={present:true,value:e};else local.secondary.push({stage:"Root setup/final callback",original_throw:e});}

 if(local.operation_called){
  for(const [name,method] of [["complete_inner_original_return",phase==="A"?"originalReadReturn":"originalPublicationReturn"],["complete_inner_original_throw",phase==="A"?"originalReadThrow":"originalPublicationThrow"]]){
   try{local[name]=batch[method]();}catch(e){local.secondary.push({stage:method,original_throw:e});}
  }
  if(local.complete_inner_capture===null){try{local.complete_inner_capture=phase==="A"?batch.readCapture():batch.publicationCapture();}catch(e){local.secondary.push({stage:"original final snapshot",original_throw:e});}}
 }
 local.complete_inner_fallback_originals=[];
 if(local.complete_inner_capture){
  const failures=data(local.complete_inner_capture,"original_fallback_ordinals");
  if(Array.isArray(failures))for(const i of failures){
   try{const raw=phase==="A"?batch.readCapturedOriginalValue(i):batch.publicationCapturedOriginalValue(i);if(raw?.present)local.complete_inner_fallback_originals.push({index:i,complete_original:raw});}
   catch(e){local.secondary.push({stage:"original fallback "+i,original_throw:e});}
  }
 }
 try{wrappedState.set(ns+":"+phase+":outcome",{schema:"heptatorch.public.tensor3908.Root-phase-status.v1",phase,scope_id:binding.scope_id,member_ordinal:binding.member_ordinal,operation_called:local.operation_called,original_return_present:local.complete_primary_return.present,original_throw_present:local.complete_primary_throw.present,original_execution_status:"UNKNOWN",requires_complete_local_capture:true});}
 catch(e){local.secondary.push({stage:"Root compact outcome state",original_throw:e});}
 sessionBlocked=local.complete_primary_throw.present||setupThrow||local.secondary.length>0||local.halted;
 const packet={schema:"heptatorch.public.tensor3908.Root-complete-phase-packet.v1",phase,complete_source_binding:binding,complete_request:request,
  operation_called:local.operation_called,complete_original_primary_return:local.complete_primary_return,complete_original_primary_throw:local.complete_primary_throw,
  complete_original_tool_and_state_events:local.events,complete_inner_capture:local.complete_inner_capture,
  complete_inner_original_return:local.complete_inner_original_return,complete_inner_original_throw:local.complete_inner_original_throw,
  complete_inner_fallback_originals:local.complete_inner_fallback_originals,complete_secondary_failures:local.secondary,
  boundary_refused_event_ordinals:local.boundary_refusals,complete_overflow_event:local.overflow_event,
  original_execution_status:"UNKNOWN",old_guard_reused:false,complete_inner_snapshot_count:local.complete_inner_capture===null?0:1,cumulative_state_history_copies:0};
 local.complete_original_packet=packet;
 let captureFailed=false,captureFailure;
 try{
  packet.complete_shared_binary_references=binaryAliases(packet);
  const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
  local.capture_instance=cap;
  const record=cap.record("Root.complete.Tensor188.phase",packet);
  local.complete_portable_snapshot=cap.snapshot();
  need(record.capture_failed!==true,"typed capture refused; exact original packet retained locally");
  try{const raw=C.render(C.pack(local.complete_portable_snapshot));local.complete_capture_raw=raw;local.complete_capture_identity=id(raw);}
  catch(e){local.complete_renderer_throw={present:true,value:e};throw e;}
 }catch(e){captureFailed=true;captureFailure=e;local.complete_capture_throw={present:true,value:e};sessionBlocked=true;
  if(local.complete_portable_snapshot===null&&local.capture_instance){try{local.complete_portable_snapshot=local.capture_instance.snapshot();}catch(s){local.secondary.push({stage:"post-failure portable snapshot",original_throw:s});}}
 }finally{active=null;}
 if(captureFailed)throw captureFailure;
 if(local.complete_primary_throw.present)throw local.complete_primary_throw.value;
 if(setupThrow)throw setupValue;
 if(local.secondary.length)throw local.secondary[0].original_throw;
 need(local.complete_primary_return.present,"complete original primary is present");
 return local.complete_primary_return.value;
}

function borrowedTexts(phase,expected){
 need((phase==="A"||phase==="B")&&locals[phase]&&Array.isArray(expected)&&expected.length===8,"existing phase and eight fixed text pins");
 const found=new Map();
 for(const event of locals[phase].events){
  if(event.kind!=="tool.GET"||!event.called||!event.returned||event.thrown)continue;
  const sha=data(event.complete_original_arguments,"blob_sha"),ordinal=expected.findIndex(p=>p.blob_sha===sha);
  if(ordinal<0)continue;
  const response=event.complete_original_return;
  const structured=data(response,"structuredContent"),raw=data(structured,"content");
  need(typeof raw==="string","already-read canonical Git response has complete raw text");
  need(C.render(C.pack(id(raw)))===C.render(C.pack(expected[ordinal])),"entire already-read canonical text identity");
  if(found.has(ordinal))need(found.get(ordinal).complete_raw===raw,"same original text across completed reads");
  else found.set(ordinal,{ordinal,complete_pin:expected[ordinal],complete_raw:raw});
 }
 need(found.size===8,"capture text factoring requires all eight already-read texts; never fetch missing payloads");
 return [...found.values()].sort((a,b)=>a.ordinal-b.ordinal);
}
return Object.freeze({environment:Object.freeze({tools:Object.freeze(wrappedTools),state:Object.freeze(wrappedState)}),attach,invoke,
 getLastInvocationCapture:phase=>locals[phase]??null,borrowedTexts,restoreBinaryAliases,
 getPortablePacket:phase=>{const local=locals[phase];need(local&&local.capture_instance&&local.complete_capture_throw.present===false,"complete typed phase packet available");return restoreBinaryAliases(local.capture_instance.unpackRecord(0));},
 status:()=>({schema:"heptatorch.public.tensor3908.Root-phase-wrapper-status.v1",phase_A_issued:calls.A,phase_B_issued:calls.B,blocked:sessionBlocked,phase_in_progress:active?.phase??null,old_execution_status:"UNKNOWN",old_guard_reused:false})});
}
