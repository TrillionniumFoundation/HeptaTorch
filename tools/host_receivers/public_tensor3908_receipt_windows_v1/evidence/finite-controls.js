async function testTensor3908TwoWindowSourceControls(input){
"use strict";
const U=new Function(input.identity)(),UTF8=new Function(input.utf8+";return createStrictUtf8();")(),Original=new Function(input.publisher+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>undefined,()=>undefined),git=Original.gitBlobSha;
const parseJSON=new Function(input.json)(),codec=new Function(input.codec)(),B=new Function(input.bindings+";return createTensor3908TwoWindowBindings;")()(U,parseJSON,git),token=B.admit(input.profile,input.producer),hostSourcePins=input.hostSourcePins;
const IOFactory=new Function(input.io+";return createTensor3908WholeTextIO;")(),Executor=new Function(input.executor+";return createTensor3908WindowExecutor;")(),Join=new Function(input.join+";return createTensor3908PublishedZIPJoin;")();
const checks=[],cases=[];let count=0;
function need(ok,s){count++;checks.push({check:s,passed:!!ok});if(!ok)throw Error("Tensor3908 SOURCE control: "+s);}
function p(raw){return{blob_sha:git(raw),...U.identity(raw)};}
function env(mode,initial){const db=new Map(initial||[]),bytes=new Map(),calls=[],get=key=>db.get(key),set=(key,v)=>db.set(key,v);let creates=0,reads=0;const responses=[];
 const tools={mcp__codex_apps__github_create_blob:async args=>{creates++;calls.push({kind:"create",args});if(mode==="create-throw")throw Error("synthetic create tool failure");const raw=args.content,pin=p(raw);bytes.set(pin.blob_sha,raw);const response=mode==="unknown-create"?{structuredContent:{unexpected:"full synthetic unknown create response",content:raw}}:{structuredContent:{sha:pin.blob_sha}};responses.push(response);return response;},
 mcp__codex_apps__github_fetch_blob:async args=>{reads++;calls.push({kind:"read",args});const raw=bytes.get(args.blob_sha);let response;if(mode==="missing-read")response={structuredContent:{unexpected:"complete synthetic missing content",kept:[1,2,3]}};else if(mode==="nested")response={structuredContent:{structuredContent:{content:raw}}};else if(mode==="changed-read")response={structuredContent:{content:raw+"!"}};else response={structuredContent:{content:raw}};responses.push(response);return response;}};
 return{db,bytes,calls,responses,get,set,tools,io:IOFactory(U,UTF8,git,tools,get,set),counts:()=>({creates,reads}),modeTo:newMode=>{mode=newMode;}};
}
async function refuse(label,fn){let e;try{await fn();}catch(x){e=x;}need(e instanceof Error,label+" refused");cases.push({label,expected_refusal:{name:e.name,message:e.message},synthetic_source_control:true});return e;}
const arbitrary=new Uint8Array([0,255,128,13,10,0]),encoded="AP+ADQoA";
need(B.equal(codec.decodeBase64(encoded),arbitrary),"whole arbitrary binary bytes survive canonical base64 without UTF8");
await refuse("strict UTF8 refuses arbitrary ZIP bytes",async()=>UTF8.decode(arbitrary));
const empty="";need(codec.decodeBase64(empty).length===0,"zero complete binary bytes remain representable");
for(const mode of ["normal","nested"]){const e=env(mode),raw="complete synthetic text \u2603\n",pin=await e.io.publish(raw,mode);need(B.equal(U.identity(raw),B.identity(pin))&&pin.whole_readback===true,"whole publication/readback "+mode);const again=await e.io.publish(raw,"duplicate role");need(B.equal(pin,again)&&e.counts().creates===1&&e.counts().reads===2,"same immutable bytes reuse only after entire readback "+mode);need(e.io.snapshot().every(x=>e.db.has(x.durable_event_key)),"complete IO events durably captured "+mode);cases.push({label:mode,counts:e.counts(),synthetic_source_control:true});}
{
 const e=env("unknown-create"),raw="synthetic unknown outcome bytes\n",pin=p(raw);
 await refuse("unknown create response stops",()=>e.io.publish(raw,"unknown"));
 const state=e.db.get("T3908TW:BLOB:"+pin.blob_sha);need(state.complete_raw===raw&&state.complete_tool_response.structuredContent.unexpected==="full synthetic unknown create response","complete bytes and original unknown tool response retained");
 e.modeTo("normal");const recovered=await e.io.publish(raw,"read-only recovery");need(recovered.blob_sha===pin.blob_sha&&e.counts().creates===1&&e.counts().reads===1,"unknown create resolved by exact read-only probe without second mutation");
 cases.push({label:"unknown-read-only-recovery",counts:e.counts(),complete_unknown_tool_response:state.complete_tool_response,synthetic_source_control:true});
}
{
 const e=env("create-throw"),raw="synthetic throw outcome\n",pin=p(raw);await refuse("thrown create stops",()=>e.io.publish(raw,"throw"));
 const state=e.db.get("T3908TW:BLOB:"+pin.blob_sha);need(state.status==="UNKNOWN_CREATE_STOP"&&state.complete_raw===raw&&typeof state.complete_error.stack==="string","complete pre-create bytes and thrown error retained");
 e.modeTo("normal");e.bytes.set(pin.blob_sha,raw);await e.io.publish(raw,"readonly existing");need(e.counts().creates===1&&e.counts().reads===1,"thrown create recovery cannot mutate again");
}
for(const mode of ["missing-read","changed-read"]){const e=env(mode),raw="synthetic readback failure\n",pin=p(raw);await refuse(mode+" keeps complete read response",()=>e.io.publish(raw,mode));const state=e.db.get("T3908TW:BLOB:"+pin.blob_sha),failed=e.io.snapshot().find(x=>x.status==="FAILED_WHOLE_READBACK");need(state.complete_raw===raw&&state.status==="READBACK_FAILED_STOP"&&failed.complete_tool_response&&typeof failed.complete_error.stack==="string","complete unknown readback response and original bytes durable "+mode);need(e.db.get(failed.durable_event_key).complete_tool_response!==undefined,"failed original read event separately durable "+mode);e.modeTo("normal");await e.io.publish(raw,"recovery");need(e.counts().creates===1,"failed readback never repeats create "+mode);cases.push({label:mode,complete_response:failed.complete_tool_response,counts:e.counts(),synthetic_source_control:true});}
{
 const e=env("normal");await refuse("invalid whole pin bound",()=>e.io.read({blob_sha:"0".repeat(40),bytes:16777217,sha256:"0".repeat(64)}));need(e.calls.length===0,"out-of-bound whole read never reaches tool");
 await refuse("empty publication role",()=>e.io.publish("x",""));need(e.calls.length===0,"invalid role never reaches tool");
}
const base={B,token,U,parseJSON,hostSourcePins};
for(const Factory of [Executor,Join]){
 const db=new Map();let reads=0,writes=0;
 const IO={read:async()=>{reads++;throw Error("SOURCE control cannot read original inputs");},publish:async()=>{writes++;throw Error("SOURCE control cannot publish actual outputs");},gitBlobSha:git,snapshot:()=>[]};
 const obj=Factory({...base,IO,codec},key=>db.get(key),(key,v)=>db.set(key,v));
 const pending=await obj.execute({mode:"pending"});need(pending.status.startsWith("HOLD")&&reads===0&&writes===0&&db.size===0,"pending mode has zero actual IO and START "+Factory.name);
 await refuse("unknown mode "+Factory.name,()=>obj.execute({mode:"other"}));need(reads===0&&writes===0&&db.size===0,"unknown mode has no actual IO "+Factory.name);
}
{
 const db=new Map(),IO={read:async()=>{throw Error("unexpected SOURCE original read");},publish:async()=>{throw Error("unexpected SOURCE create");},gitBlobSha:git,snapshot:()=>[]};
 const e=Executor({...base,IO},k=>db.get(k),(k,v)=>db.set(k,v));
 await refuse("actual window without durable START",()=>e.execute({mode:"receive-fixed-window-once",window:0}));
 await refuse("same executor cannot reopen after refused actual invocation",()=>e.execute({mode:"receive-fixed-window-once",window:0}));
 need(db.size===0,"missing START did not consume original logs or publish state");
}
{
 const db=new Map([["T3908TW:WINDOW:50582945112:1",{status:"UNKNOWN"}]]);let n=0;const IO={read:async()=>{n++;throw Error("no original read permitted");},publish:async()=>{n++;throw Error("no publication permitted");},snapshot:()=>[],gitBlobSha:git};
 const e=Executor({...base,IO},k=>db.get(k),(k,v)=>db.set(k,v));await refuse("persistent earlier outcome cannot reopen window",()=>e.execute({mode:"receive-fixed-window-once",window:1,bare_input:{},start:{},root_go:{},root_go_publication:"0".repeat(40)}));need(n===0&&db.get("T3908TW:WINDOW:50582945112:1").status==="UNKNOWN","persistent unknown guard retained before any original read");
}
{
 const db=new Map([["T3908TW:ZIP_JOIN:50582945112",{status:"FAIL"}]]);let n=0;const IO={read:async()=>{n++;throw Error("no saved bytes read permitted");},publish:async()=>{n++;throw Error("no publication permitted");},snapshot:()=>[],gitBlobSha:git};
 const e=Join({...base,IO,codec},k=>db.get(k),(k,v)=>db.set(k,v));await refuse("persistent failed join cannot restart",()=>e.execute({mode:"join-eight-published-parts-once",terminals:[{},{}],start:{},root_go:{},root_go_publication:"0".repeat(40)}));need(n===0,"failed join guard precedes any saved-part access");
}
return{schema:"heptatorch.public.tensor3908.two-window-finite-SOURCE-controls.v1",status:"PASS_FINITE_SOURCE_AND_SYNTHETIC_IO_BOUNDARIES_ONLY",checks:count,complete_checks:checks,complete_controls:cases,complete_source_inputs:input.sourcePins,actual_original_logs_read:0,actual_original_streams_decoded:0,actual_ZIP_or_TAR_opened:0,actual_STARTs_created:0,actual_Git_tools_called:0,fake_actual_receipts_created:0,public_tensor_qualified:false};
}
