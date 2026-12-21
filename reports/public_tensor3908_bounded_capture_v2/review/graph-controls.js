async function runTensor188BoundedCaptureV2Controls(E){
"use strict";
const{U,UTF8,Git,J,C,GraphSource}=E,results=[],checks=[],completeFailures=[];
const need=(x,m)=>{if(!x)throw Error("bounded capture v2 NON_NATIVE: "+m);checks.push(m);};
const make=()=>new Function(GraphSource+";return createTensor188BoundedCaptureV2;")()(U,UTF8,Git,J,C);
function failure(e){return{type:e===null?"null":typeof e,name:e?.name??null,message:e?.message??null,complete_stack:e?.stack??null,negative_zero:Object.is(e,-0),undefined:e===undefined};}
async function rejects(label,run,predicate=()=>true){let caught=false,error;try{await run();}catch(e){caught=true;error=e;completeFailures.push({label,complete_error:failure(e)});}need(caught&&predicate(error),"NON_NATIVE rejection "+label);results.push({label,status:"REFUSED_AS_REQUIRED",type:error===null?"null":typeof error,name:error?.name??null,message:error?.message??null});}
function fake(){const texts=new Map(),events=[];return{texts,events,put:async(path,raw,p)=>{events.push({op:"PUT",path,pin:p});texts.set(p.blob_sha,raw);return{path,...p};},read:async(p,label)=>{events.push({op:"READ",pin:p,label});if(!texts.has(p.blob_sha))throw Error("model missing whole object");return texts.get(p.blob_sha);}};}
function proof(rows){return{status:"PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED",commit:"1".repeat(40),tree:"2".repeat(40),complete_roster:[...new Map(rows.map(r=>[r.path,r])).values()]};}
{
 const graph=make(),shared=Object.create(null),binary=new Uint8Array([0,255,128,13]),e=new TypeError("whole Error test");
 shared["__proto__"]="ordinary own null-prototype data";shared.text="\ud800"+"x".repeat(5000)+"\udfff";
 const input={shared,alias:shared,array:[undefined,-0,NaN,Infinity,-Infinity,0.1,9007199254740992,12n],binary,error:e};input.self=input;shared.parent=input;
 Object.defineProperty(input,"not_enumerable",{value:17,enumerable:false,configurable:false,writable:false});
 const packet=graph.capture(input,"NON_NATIVE:typed-cycle"),decoded=await graph.restore(packet,async p=>graph.localRead(p)),v=decoded.value;
 need(v.self===v&&v.shared===v.alias&&v.shared.parent===v,"shared references and cycle preserve exact alias relation");
 need(Object.getPrototypeOf(v.shared)===null&&v.shared["__proto__"]==="ordinary own null-prototype data","null prototype and explicit __proto__ field preserved");
 need(v.shared.text===shared.text,"entire original UTF16 including unpaired surrogate values");
 need(v.array[0]===undefined&&Object.is(v.array[1],-0)&&Number.isNaN(v.array[2])&&v.array[3]===Infinity&&v.array[4]===-Infinity&&v.array[5]===0.1&&v.array[6]===9007199254740992&&v.array[7]===12n,"undefined and exact binary64/bigint values");
 need(v.binary instanceof Uint8Array&&Array.from(v.binary).join(",")===Array.from(binary).join(","),"complete original arbitrary binary bytes");
 need(v.error instanceof TypeError&&v.error.message==="whole Error test"&&decoded.complete_Error_metadata.length===1,"Error type and full original descriptor evidence restored");
 need(Object.getOwnPropertyDescriptor(v,"not_enumerable").writable===false&&Object.getOwnPropertyNames(v).join(",")===Object.getOwnPropertyNames(input).join(","),"all own property order and attributes");
 need(packet.complete_original_typed_capture===null&&JSON.parse(packet.raw).old_complete_capture_identity===null,"no old huge capture identity manufactured");
 need(graph.closure(packet).every(r=>r.pin.bytes<=675000),"every actual generated model object respects original675k cap");
 const io=fake(),saved=await graph.persist(packet,"models/typed",io.put,io.read);
 need(saved.complete_logical_readback_reconstruction.complete_logical_reconstruction===true&&saved.rows.length===graph.closure(packet).length,"all model object bodies read back before complete logical claim");
 const calls=io.events.length,again=await graph.persist(packet,"models/other",io.put,io.read);
 need(io.events.length===calls&&JSON.stringify(saved.rows)===JSON.stringify(again.rows),"same pending immutable objects retain original required paths without extra IO");
 await rejects("missing-publication-path",async()=>graph.confirmPublication(saved,proof(saved.rows.slice(0,-1))));
 need(graph.originalAttempt(0).complete_original_value===input&&!graph.originalAttempt(0).original_value_released_after_complete_publication,"bad publication proof does not release original strong value");
 const before=await graph.persist(packet,"models/still-pending",io.put,io.read);
 need(JSON.stringify(before.rows)===JSON.stringify(saved.rows),"failed proof cannot partially promote pending graph objects");
 const confirmed=graph.confirmPublication(saved,proof(saved.rows));
 need(confirmed.all_local_graph_objects_committed&&graph.originalAttempt(0).original_value_released_after_complete_publication&&graph.originalAttempt(0).complete_original_value===undefined,"release only after all full readbacks and whole post-tree proof");
 const priorCalls=io.events.length,reused=await graph.persist(packet,"models/later",io.put,io.read);
 need(reused.rows.length===0&&reused.complete_reused_published_objects.length===saved.complete_object_count&&io.events.length===priorCalls,"already committed whole graph reuses complete immutable custody without repeated storage");
 const nested=graph.capture({original_root:packet.raw,exact_shared_text:shared.text},"NON_NATIVE:nested-root"),nestedSaved=await graph.persist(nested,"models/nested",io.put,io.read);
 need(nestedSaved.complete_reused_published_objects.length>=saved.complete_object_count,"nested old complete root references committed graph rather than copying its serialized body");
 const nestedDecoded=await graph.restore(nested,async p=>graph.localRead(p));
 need(nestedDecoded.value.original_root===packet.raw&&nestedDecoded.value.exact_shared_text===shared.text,"nested root and literal strings fully recover through EOF");
 graph.confirmPublication(nestedSaved,proof(nestedSaved.rows));
 results.push({label:"typed-whole-graph-and-complete-publication",status:"PASS",objects:saved.complete_object_count,readbacks:saved.complete_objects.length,reused_objects:reused.complete_reused_published_objects.length,nested_new_objects:nestedSaved.rows.length,all_original_fields_complete:true});
}
{
 const graph=make(),a=graph.capture({a:"first"},"NON_NATIVE:combinedA"),b=graph.capture({a_root:a.raw,b:"second"},"NON_NATIVE:combinedB"),io=fake(),sa=await graph.persist(a,"models/first",io.put,io.read),sb=await graph.persist(b,"models/second",io.put,io.read),p=proof(sa.rows.concat(sb.rows));
 graph.confirmPublication(sa,p);graph.confirmPublication(sb,p);need(graph.originalAttempt(0).original_value_released_after_complete_publication&&graph.originalAttempt(1).original_value_released_after_complete_publication,"two roots sharing pending objects can confirm one exact transaction in original order");
 results.push({label:"combined-root-publication",status:"PASS",distinct_paths:p.complete_roster.length});
}
for(const thrown of [null,undefined,false,-0,new Error("explicit model CREATE unknown")]){
 const graph=make(),p=graph.capture({x:1},"NON_NATIVE:exact-throw"),events=[];
 await rejects("original-put-throw-"+(thrown===null?"null":Object.is(thrown,-0)?"negative-zero":typeof thrown),()=>graph.persist(p,"models/throw",async()=>{events.push("PUT");throw thrown;},async()=>{events.push("READ");return"";}),e=>Object.is(e,thrown));
 need(events.join(",")==="PUT","exact original put throw causes no further IO");
 need(graph.originalAttempt(0).complete_original_value.x===1,"failed storage does not release original packet value");
}
for(const invalid of [null,undefined,{}, {blob_sha:"x".repeat(40),bytes:0,sha256:"0".repeat(64)}]){
 const graph=make(),p=graph.capture({x:2},"NON_NATIVE:invalid-receipt"),events=[];
 await rejects("invalid-put-receipt-"+results.length,()=>graph.persist(p,"models/invalid",async()=>{events.push("PUT");return invalid;},async()=>{events.push("READ");return"";}));
 need(events.join(",")==="PUT","invalid publisher result stops before any subsequent read");
}
{
 const graph=make(),p=graph.capture({x:3},"NON_NATIVE:bad-readback"),events=[];
 await rejects("whole-readback-mismatch",()=>graph.persist(p,"models/bad-read",async(path,raw,pin)=>{events.push("PUT");return{path,...pin};},async()=>{events.push("READ");return"missing";}));
 need(events.join(",")==="PUT,READ","first whole readback failure stops before any following object storage");
}
{
 let called=0;const value={};Object.defineProperty(value,"surprise",{get(){called++;throw Error("must not invoke");},enumerable:true});
 const graph=make();await rejects("untrusted-accessor",async()=>graph.capture(value,"NON_NATIVE:accessor"));need(called===0,"accessor refused without executing original getter");
 need(graph.originalAttempt(0).complete_original_value===value&&graph.originalAttempt(0).throw_present===true,"failed capture retains complete original value and exact original capture throw");
 const binary=new Uint8Array([1]);binary.extra="unrepresented";await rejects("binary-extra-field-not-silently-lost",async()=>make().capture(binary,"NON_NATIVE:binary-extra"));
 const symbol={};symbol[Symbol("x")]=1;await rejects("own-symbol-refusal",async()=>make().capture(symbol,"NON_NATIVE:symbol"));
 await rejects("sparse-array-refusal",async()=>make().capture(new Array(2),"NON_NATIVE:sparse"));
}
{
 const graph=make(),p=graph.capture({a:"complete"},"NON_NATIVE:missing-page"),objects=graph.closure(p),missing=objects.find(r=>r.pin.blob_sha!==p.pin.blob_sha).pin.blob_sha;
 await rejects("missing-bound-page",()=>graph.restore(p,async pin=>{if(pin.blob_sha===missing)throw Error("explicit model unavailable page");return graph.localRead(pin);}));
 await rejects("changed-complete-root",()=>graph.restore({...p,raw:p.raw+" "},async pin=>graph.localRead(pin)));
}
return{schema:"heptatorch.tensor188.bounded-capture-v2.non-native-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_ONLY",checks:checks.length,complete_checks:checks,cases:results.length,complete_results:results,complete_engine_failures:completeFailures,actual_Git_or_refs:0,original_payload_or_log_reads:0,actual_native_Torch_or_CI:0,old_failed_scope_restarted:false};
}
