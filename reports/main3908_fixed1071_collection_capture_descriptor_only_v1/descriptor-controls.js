async function reviewFixed1071DescriptorOnlySOURCE(input,readWhole){
"use strict";
const checks=[],rows=[],observations=[],sourceReads=[],raws=Object.create(null);
function need(v,label){checks.push({ordinal:checks.length,label,pass:!!v});if(!v)throw Error("Descriptor-only SOURCE: "+label);}
if(input.schema!=="heptatorch.fixed1071.descriptor-only-SOURCE-input.v1")throw Error("Exact source input required");
for(const row of input.complete_sources){const raw=await readWhole(row.pin,row.role);if(typeof raw!=="string")throw Error("Entire SOURCE missing "+row.role);raws[row.role]=raw;sourceReads.push(row);}
const U=new Function(raws.identity)(),T=new Function(raws.utf8+";return createStrictUtf8();")(),G=new Function(raws.git+";return createReceiptGitBlobIdentity;")()(T),J=new Function(raws.json)();
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
for(const row of sourceReads)need(same(identity(raws[row.role]),row.pin),"complete source identity "+row.role);
const pin=role=>sourceReads.find(r=>r.role===role).pin;
const prior=J(raws.prior_ready).value;
need(same(prior.candidate_runtime.root_capture,pin("prior_capture"))&&same(prior.candidate_runtime.invoker,pin("prior_invoker"))&&same(prior.candidate_runtime.unchanged_Tensor_capture,pin("Tensor_capture")),"whole previous Ready source binding");
need(prior.preserved_originals.original_g22_35_status==="UNKNOWN","prior actual UNKNOWN unchanged");
for(const [role,beforeRole,afterRole,count]of [["capture_derivation","prior_capture","capture",7],["invoker_derivation","prior_invoker","invoker",3]]){
 const d=J(raws[role]).value;need(d.complete_before===raws[beforeRole]&&d.complete_after===raws[afterRole]&&same(d.before_pin,pin(beforeRole))&&same(d.after_pin,pin(afterRole)),role+" complete source endpoints");need(d.complete_coordinate_edits.length===count,role+" edit count");
 let text=d.complete_before;for(let i=0;i<count;i++){const e=d.complete_coordinate_edits[i];need(text.slice(e.offset,e.offset+e.before.length)===e.before,role+" forward span "+i);text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);}need(text===d.complete_after,role+" complete forward");
 for(let i=count-1;i>=0;i--){const e=d.complete_coordinate_edits[i];need(text.slice(e.offset,e.offset+e.after.length)===e.after,role+" inverse span "+i);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}need(text===d.complete_before,role+" complete inverse");
}
function fn(raw,name){const start=raw.indexOf("function "+name+"(");need(start>=0,"complete function exists "+name);let at=raw.indexOf("{",start),level=0,quote=null,escape=false;for(let i=at;i<raw.length;i++){const c=raw[i];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c===quote)quote=null;continue;}if(c==='"'||c==="'"){quote=c;continue;}if(c==="{")level++;else if(c==="}"&&--level===0)return raw.slice(start,i+1);}throw Error("Unterminated complete function "+name);}
for(const name of ["stringRef","record","required","compactState","tool","secondaryError","run","copy","snapshot","unpackRecord"])need(fn(raws.prior_capture,name)===fn(raws.capture,name),"unchanged complete Capture method "+name);
need(fn(raws.prior_invoker,"readWholeMetadata")===fn(raws.invoker,"readWholeMetadata"),"entire metadata reader and tool capture unchanged");
need(!raws.capture.includes("typeof e?.[k]")&&!raws.capture.includes("e[k]")&&!raws.invoker.includes("thrown[key]"),"direct descriptor-summary property pre-reads removed");
need(!raws.capture.includes("d.get.toString()")&&!raws.capture.includes("descriptor.get.toString()")&&!raws.capture.includes("constructor?.name"),"accessor-function and prototype metadata avoid original property gets");
need(raws.capture.split("Reflect.apply(rootIntrinsicErrorStack.get").length-1===1,"only one intrinsic stack invocation source");
need(raws.capture.includes('rootPreflightError(v,keys)')&&raws.capture.includes('rootFunctionSource(d.get)')&&raws.invoker.includes('status:rootDataField(returned,"status")??null'),"Error preflight and descriptor-only primary status are active");
need(raws.capture.includes('errorInfo.description.stack=typeof observed.complete_original_return==="string"?observed.complete_original_return:null')&&raws.capture.includes("errorInfo.description.intrinsic_stack_read_ordinal=observed.ordinal"),"stack description derived only from recorded intrinsic result");
need(raws.capture.includes('Object.getOwnPropertyDescriptor(Error,"prepareStackTrace")')&&raws.capture.includes("custom Error stack formatter refused before intrinsic read"),"custom global formatter has explicit pre-read refusal");
const Base=new Function(raws.base+";return createDptrMetadataCaptureCodec;")(),C=Base(U,J),Factory=new Function(raws.capture+";return createFixed1071RootErrorAwareCapture;")(),PriorFactory=new Function(raws.prior_capture+";return createFixed1071RootErrorAwareCapture;")(),Invoke=new Function("return ("+raws.invoker+");")();
const limits={maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096},nativeStack=Object.getOwnPropertyDescriptor(new Error("NON_NATIVE native stack descriptor"),"stack");
need(nativeStack&&!Object.hasOwn(nativeStack,"value")&&typeof nativeStack.get==="function","recorded host has real intrinsic accessor stack");
function data(object,key){let p=object;while(p!==null&&(typeof p==="object"||typeof p==="function")){const d=Object.getOwnPropertyDescriptor(p,key);if(d)return Object.hasOwn(d,"value")?d.value:undefined;p=Object.getPrototypeOf(p);}return undefined;}
function describeInput(value){const seen=new Map();function walk(v,path){if(typeof v==="number"&&(!Number.isSafeInteger(v)||Object.is(v,-0))){const d=new DataView(new ArrayBuffer(8));d.setFloat64(0,v,false);return{kind:"binary64",bits:Array.from({length:8},(_,i)=>d.getUint8(i).toString(16).padStart(2,"0")).join("")};}if(v===undefined)return{kind:"undefined"};if(typeof v==="bigint")return{kind:"bigint",decimal:v.toString()};if(v===null||typeof v!=="object")return typeof v==="function"?{kind:"function",source:Function.prototype.toString.call(v)}:v;if(v instanceof Uint8Array)return{kind:"binary",bytes:Array.from(Uint8Array.prototype.slice.call(v))};if(seen.has(v))return{kind:"reference",path:seen.get(v)};seen.set(v,path);const descriptors=[];for(const k of Object.getOwnPropertyNames(v)){const d=Object.getOwnPropertyDescriptor(v,k),item={key:k,kind:Object.hasOwn(d,"value")?"data":"accessor",enumerable:d.enumerable,configurable:d.configurable,writable:d.writable??null};if(Object.hasOwn(d,"value"))item.complete_value=walk(d.value,path.concat(k));else{item.get_source=typeof d.get==="function"?Function.prototype.toString.call(d.get):null;item.set_source=typeof d.set==="function"?Function.prototype.toString.call(d.set):null;}descriptors.push(item);}return{kind:v instanceof Error?"real-Error":Array.isArray(v)?"array":"object",complete_own_descriptors:descriptors};}return walk(value,[]);}
function portable(value){const cap=Factory(C,U,limits),row=cap.record("NON_NATIVE.complete_observation",value);return{complete_snapshot:cap.snapshot(),capture_failed:row.capture_failed};}
function readPath(object,path){let p=object;for(const k of path){const d=Object.getOwnPropertyDescriptor(p,k);need(d&&Object.hasOwn(d,"value"),"observation reference path is data only");p=d.value;}return p;}
const rawReturn='{"NON_NATIVE":true,"unsafe":1797685553986579978,"decimal":1.2300e-400}\n';
let fakeOperationCalls=0,fakeToolCalls=0;
async function invokeCase(label,options={}){
 const scope={execution_id:"NON_NATIVE_descriptor_only_"+label,authorization:"ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1",source_publication:"a".repeat(40),START_publication:"b".repeat(40),SOURCE_only:true},ns="Fixed1071Collection28:"+scope.execution_id,map=options.map||new Map(),trace=[];
 if(options.oldScope)scope.execution_id="fixed1071-preserved-collection-root-01";
 let calls=0,tools=0,renderCalls=0,caughtPresent=false,caught,summary,instance;
 const prepared={source_receipt:{status:"NON_NATIVE_ONLY"},async runActual(auth,read){calls++;fakeOperationCalls++;if(options.operation)return await options.operation(read);if(Object.hasOwn(options,"throwValue"))throw options.throwValue;return Object.hasOwn(options,"value")?options.value:{status:"NON_NATIVE_COMPLETE"};},getCompleteReturnRaw:()=>rawReturn,snapshot:()=>({terminal:{status:"NON_NATIVE_TERMINAL",original_Join_calls:0},safe_snapshot:true}),getOriginalThrow:()=>({present:Object.hasOwn(options,"throwValue"),value:options.throwValue})};
 const blobTools={async mcp__codex_apps__github_fetch_blob(args){tools++;fakeToolCalls++;if(options.tool) return await options.tool(args);return{isError:false,structuredContent:{content:"NON_NATIVE metadata"}};}};
 const state={get:k=>map.get(k),set:(k,v)=>{trace.push(k);if(options.stateError&&k.endsWith(":CompletePortableSnapshotBeforeRendering"))throw options.stateError;map.set(k,v);}};
 const usedC={...C,render:value=>{renderCalls++;if(options.renderError)throw options.renderError;return C.render(value);}};
 const F=options.factory||Factory,call=options.invoker||Invoke;
 try{summary=await call(prepared,blobTools,usedC,U,raw=>G.gitBlob(T.encode(raw)),state,scope,undefined,(c,u,l)=>{need(JSON.stringify(l)===JSON.stringify(limits),label+" exact unchanged bounds");instance=F(c,u,l);return instance;});}catch(e){caughtPresent=true;caught=e;}
 const found=typeof call.getLastInvocationCapture==="function"?call.getLastInvocationCapture():null,local=found?.scope?.execution_id===scope.execution_id?found:null;
 const saved=map.get(ns+":CompletePortableSnapshotBeforeRendering")??local?.complete_portable_snapshot_before_rendering??null;
 let full=null;if(instance&&saved?.original_fallback_ordinals.length===0)full=instance.unpackRecord(0);
 const manifest=map.get(ns+":CaptureManifest");let rendered=null;
 if(manifest){rendered=manifest.complete_local_parts.map((r,i)=>{const s=map.get(ns+":capture-part:"+i);need(typeof s==="string"&&same(identity(s),r),label+" whole stored capture part");return s;}).join("");need(same(identity(rendered),manifest.complete_logical_capture),label+" whole capture EOF");need(JSON.stringify(C.parse(rendered))===JSON.stringify(saved),label+" full rendered snapshot equals retained snapshot");}
 const obs={label,scope:"NON_NATIVE_ONLY",complete_input_descriptors:describeInput(Object.hasOwn(options,"throwValue")?options.throwValue:options.value),complete_state_order:trace,complete_primary_status:map.get(ns+":PrimaryStatusBeforeEncoding")??null,complete_original_return_raw_saved:map.get(ns+":OriginalReturnRaw")??null,complete_portable_snapshot:saved,complete_rendered_capture:rendered,complete_capture_manifest:manifest??null,complete_summary:summary??null,caught_present:caughtPresent,complete_caught_value:caughtPresent?portable(caught):null,complete_encoding_status:map.get(ns+":EncodingStatus")??null,fake_operation_calls:calls,fake_tool_calls:tools,renderer_calls:renderCalls};
 if(instance&&saved?.original_fallback_ordinals.length){const ce=instance.captureErrorOriginal(0);obs.original_internal_capture_error_present=ce.present;obs.complete_internal_capture_error_descriptors=ce.present?describeInput(ce.value):null;}
 observations.push(obs);return{label,scope,ns,map,trace,summary,caughtPresent,caught,instance,local,saved,full,manifest,rendered,obs,calls,tools,renderCalls};
}
function row(label,x,extra={}){rows.push({label,NON_NATIVE:true,calls:x.calls??0,tools:x.tools??0,returned_summary:!!x.summary,caught:x.caughtPresent??false,...extra});}
function refused(x,label){need(x.caughtPresent&&!x.summary&&!x.manifest&&x.renderCalls===0,label+" rejects before renderer without PASS");need(x.local&&x.local.complete_primary_return.present!==x.local.complete_primary_throw.present,label+" exact primary presence survives");need(x.map.get(x.ns+":OriginalReturnRaw")===rawReturn,label+" exact original return raw retained");}
function realError(kind,message,cause){const e=kind==="TypeError"?new TypeError(message,{cause}):new Error(message,{cause});Object.defineProperty(e,"private_control",{value:{exact:12345678901234567890n},enumerable:false,writable:false});return e;}

let oldHits=0;const oldError=new Error("NON_NATIVE historical custom stack");Object.defineProperty(oldError,"stack",{get(){oldHits++;return "NON_NATIVE forbidden old stack";},enumerable:false,configurable:true});
const oldCap=PriorFactory(C,U,limits),oldRecord=oldCap.record("NON_NATIVE historical custom stack",oldError);
need(oldRecord.capture_failed&&oldHits===2&&oldCap.originalValue(0).value===oldError,"preserved historical defect: rejected custom stack was read twice");
observations.push({label:"historical-count-two",NON_NATIVE:true,getter_calls:oldHits,complete_original_descriptors:describeInput(oldError),complete_snapshot:oldCap.snapshot(),prior_source:pin("prior_capture"),status:"PRESERVED_PRIOR_SOURCE_DEFECT"});
rows.push({label:"historical-count-two",NON_NATIVE:true,getter_calls:2,expected_historical_failure:true});
let directHits=0;const directError=new Error("NON_NATIVE descriptor only custom stack");Object.defineProperty(directError,"stack",{get(){directHits++;return "NON_NATIVE must never read";},configurable:true});
const directCap=Factory(C,U,limits),directRecord=directCap.record("NON_NATIVE direct rejection",directError),directSnapshot=directCap.snapshot();
need(directRecord.capture_failed&&directHits===0,"new direct custom stack rejected with zero reads");
need(directCap.originalValue(0).present&&directCap.originalValue(0).value===directError&&directSnapshot.complete_Root_intrinsic_stack_reads.length===0,"new direct original retained and no intrinsic attempt");
observations.push({label:"direct-stack-zero",NON_NATIVE:true,getter_calls:directHits,complete_original_descriptors:describeInput(directError),complete_snapshot:directSnapshot});
rows.push({label:"direct-stack-zero",NON_NATIVE:true,getter_calls:0,capture_failed:true});
for(const mode of ["return","throw"]){let calls=0;const e=new Error("NON_NATIVE custom stack "+mode);Object.defineProperty(e,"stack",{get(){calls++;throw new Error("NON_NATIVE accessor must not execute");},configurable:true});
 const x=await invokeCase("custom-stack-"+mode,mode==="throw"?{throwValue:e}:{value:e});refused(x,"custom stack "+mode);
 need(calls===0,"custom stack "+mode+" invokes zero getters");
 need((mode==="throw"?x.local.complete_primary_throw.value:x.local.complete_primary_return.value)===e,"custom stack "+mode+" exact original primary");
 need(x.saved.complete_Root_intrinsic_stack_reads.length===0,"custom stack "+mode+" zero intrinsic reads before rejection");
 row("custom-stack-"+mode,x,{getter_calls:calls,intrinsic_reads:0,primary_identity_preserved:true});
}
for(const key of ["name","message","cause"]){let calls=0;const e=new TypeError("NON_NATIVE own "+key);Object.defineProperty(e,key,{get(){calls++;return "NON_NATIVE forbidden "+key;},configurable:true});
 const x=await invokeCase("own-error-accessor-"+key,{throwValue:e});refused(x,"own Error "+key);
 need(calls===0&&x.saved.complete_Root_intrinsic_stack_reads.length===0,"own "+key+" rejected before formatting or intrinsic stack");
 need(x.local.complete_primary_throw.value===e,"own "+key+" exact primary retained");row("own-error-accessor-"+key,x,{getter_calls:calls,intrinsic_reads:0});
}
for(const key of ["name","message"]){let calls=0;const e=new Error("NON_NATIVE inherited "+key),p=Object.create(Error.prototype);if(Object.hasOwn(e,key))delete e[key];Object.defineProperty(p,key,{get(){calls++;return "NON_NATIVE inherited forbidden";},configurable:true});Object.setPrototypeOf(e,p);
 const x=await invokeCase("inherited-format-"+key,{throwValue:e});refused(x,"inherited "+key);
 need(calls===0&&x.saved.complete_Root_intrinsic_stack_reads.length===0,"inherited "+key+" zero implicit native-format reads");row("inherited-format-"+key,x,{getter_calls:calls,intrinsic_reads:0});
}
{
 let calls=0;const e=new Error("NON_NATIVE constructor descriptor"),p=Object.create(Error.prototype);Object.defineProperty(p,"constructor",{get(){calls++;return Error;},configurable:true});Object.setPrototypeOf(e,p);
 const x=await invokeCase("prototype-constructor",{throwValue:e});refused(x,"prototype constructor");
 need(calls===0&&x.saved.complete_Root_intrinsic_stack_reads.length===0,"prototype constructor accessor not read");row("prototype-constructor",x,{getter_calls:calls,intrinsic_reads:0});
}
{
 let getterCalls=0,toStringCalls=0;const get=function customStack(){getterCalls++;return "forbidden";};Object.defineProperty(get,"toString",{get(){toStringCalls++;return ()=>"forbidden";},configurable:true});
 const e=new Error("NON_NATIVE getter function metadata");Object.defineProperty(e,"stack",{get,configurable:true});
 const x=await invokeCase("getter-function-toString",{throwValue:e});refused(x,"getter function own toString");
 need(getterCalls===0&&toStringCalls===0,"function source description bypasses custom toString property");row("getter-function-toString",x,{getter_calls:0,function_toString_getter_calls:0});
}
{
 let calls=0;const message={};Object.defineProperty(message,"toString",{get(){calls++;return ()=>"forbidden";},configurable:true});const e=new Error("NON_NATIVE message object");
 Object.defineProperty(e,"message",{value:message,writable:true,configurable:true});
 const x=await invokeCase("message-object-coercion",{throwValue:e});refused(x,"message object coercion");
 need(calls===0&&x.saved.complete_Root_intrinsic_stack_reads.length===0,"formatting object rejected before coercion getter");row("message-object-coercion",x,{getter_calls:0,intrinsic_reads:0});
}
{
 let calls=0;const value={};Object.defineProperty(value,"status",{get(){calls++;return "INVALID_PASS";},enumerable:true,configurable:true});
 const x=await invokeCase("primary-status-accessor",{value});refused(x,"primary status accessor");
 need(calls===0&&x.obs.complete_primary_status.status===null,"primary status summary avoids custom getter");row("primary-status-accessor",x,{getter_calls:0});
}
function auditedFactory(audit,inject){
 const exactReflect={apply(fn,receiver,args){const event={ordinal:audit.length,fn,receiver,args:args.slice(),returned:false,thrown:false};audit.push(event);if(inject&&inject.present){event.thrown=true;event.thrown_value=inject.value;throw inject.value;}try{const value=Reflect.apply(fn,receiver,args);event.returned=true;event.value=value;return value;}catch(e){event.thrown=true;event.thrown_value=e;throw e;}}};
 return new Function("Reflect",raws.capture+";return createFixed1071RootErrorAwareCapture;")(exactReflect);
}
for(const kind of ["Error","TypeError"]){
 const cause=new Error("NON_NATIVE cause for "+kind),e=realError(kind,"NON_NATIVE positive "+kind,cause),audit=[];
 const x=await invokeCase("intrinsic-once-"+kind,{throwValue:e,factory:auditedFactory(audit)});
 need(!!x.summary&&!x.caughtPresent&&x.full.complete_original_throw.present&&x.full.complete_original_throw.value.message===data(e,"message"),kind+" whole original throw captured without changing operation result");
 need(x.local.complete_primary_throw.value===e&&x.saved.original_fallback_ordinals.length===0,kind+" exact primary and complete portable capture");
 const intrinsic=x.saved.complete_Root_intrinsic_stack_reads,errors=x.saved.complete_events[0].complete_value.complete_Error_objects;
 need(audit.length===2&&intrinsic.length===2&&errors.length===2,kind+" one stack read per Error including cause");
 for(let i=0;i<audit.length;i++){const a=audit[i],r=intrinsic[i];need(a.fn===nativeStack.get&&a.args.length===0&&a.returned&&!a.thrown&&typeof a.value==="string",kind+" actual native getter call "+i);need(r.ordinal===i&&r.attempted&&r.returned&&!r.thrown&&r.complete_original_return===a.value,kind+" full native result audit "+i);need(audit.filter(y=>y.receiver===a.receiver).length===1,kind+" exact original Error read once "+i);const info=errors.find(y=>y.description.intrinsic_stack_read_ordinal===i);need(info&&info.description.stack===a.value&&info.description.complete_descriptor_summaries.stack.accessor_read===true,kind+" Error description uses sole recorded return "+i);need(readPath(x.full,r.path)===a.value,kind+" full portable decoded stack matches only read "+i);}
 const decoded=x.full.complete_original_throw.value;
 need(decoded.cause.message===data(cause,"message")&&decoded.private_control.exact===12345678901234567890n,kind+" full cause and nonenumerable data preserved");
 const own=errors.find(v=>v.path.join("/")=== "complete_original_throw/value").complete_own_property_descriptors.find(v=>v.key==="private_control");
 need(own?.enumerable===false&&own.writable===false,kind+" original nonenumerable descriptor retained");
 observations.push({label:"intrinsic-audit-"+kind,NON_NATIVE:true,complete_audit:audit.map((a,i)=>({ordinal:i,exact_intrinsic_getter:a.fn===nativeStack.get,receiver:e===a.receiver?"primary":cause===a.receiver?"cause":"OTHER",arguments:a.args,returned:a.returned,thrown:a.thrown,complete_original_return:a.value})),global_Reflect_unchanged:true});
 row("intrinsic-once-"+kind,x,{intrinsic_reads:2,distinct_original_Errors:2,per_Error_reads:1,primary_identity_preserved:true});
}

for(const [label,value]of [["null",null],["undefined",undefined],["false",false],["zero",0],["negative-zero",-0],["string","NON_NATIVE primitive"],["bigint",9007199254740993n]]){
 const x=await invokeCase("primitive-throw-"+label,{throwValue:value});
 need(!!x.summary&&x.summary.thrown_present===true&&!x.summary.returned_present&&!x.caughtPresent,"primitive "+label+" distinct throw presence");
 need(Object.is(x.local.complete_primary_throw.value,value)&&Object.is(x.full.complete_original_throw.value,value),"primitive "+label+" exact local and decoded thrown value");
 need(x.saved.complete_Root_intrinsic_stack_reads.length===0,"primitive "+label+" does not inspect Error stack");
 row("primitive-throw-"+label,x,{primitive_type:value===null?"null":typeof value,exact_value_preserved:true});
}
{
 const shared={label:"NON_NATIVE shared",n:1.25},value={status:"NON_NATIVE_TYPED_RETURN",negative_zero:-0,nan:NaN,inf:Infinity,negative_inf:-Infinity,fraction:1.25,big:9007199254740993n,binary:new Uint8Array([0,1,2,3,127,128,254,255]),a:shared,b:shared,missing:undefined};value.self=value;
 const x=await invokeCase("typed-return-shared",{value}),r=x.full.complete_original_return.value;
 need(!!x.summary&&x.local.complete_primary_return.value===value&&Object.is(r.negative_zero,-0)&&Number.isNaN(r.nan)&&r.inf===Infinity&&r.negative_inf===-Infinity&&r.fraction===1.25,"binary64 original values preserved");
 need(r.big===9007199254740993n&&Array.from(r.binary).join(",")==="0,1,2,3,127,128,254,255"&&Object.hasOwn(r,"missing")&&r.missing===undefined,"bigint binary undefined original values preserved");
 need(r.a===r.b&&r.self===r,"shared aliases and cycle preserved without repeated capture");
 row("typed-return-shared",x,{binary64_cases:5,alias_preserved:true,cycle_preserved:true});
}
const metadataRaw="NON_NATIVE metadata",metadataPin=identity(metadataRaw);
for(const [label,value]of [["Error",new TypeError("NON_NATIVE original tool TypeError",{cause:"NON_NATIVE tool cause"})],["null",null],["undefined",undefined]]){
 const audit=[],x=await invokeCase("tool-throw-"+label,{factory:auditedFactory(audit),operation:read=>read(metadataPin,"NON_NATIVE tool read"),tool:async()=>{throw value;}});
 const event=x.full.complete_original_metadata_tool_events[0],thrown=x.full.complete_original_throw.value;
 need(!!x.summary&&x.calls===1&&x.tools===1&&event.thrown&&!event.returned,"tool "+label+" preserves exact one original throw event");
 need(event.complete_request.blob_sha===metadataPin.blob_sha&&event.complete_request.repository_full_name==="TrillionniumFoundation/HeptaTorch","tool "+label+" entire original request retained");
 need(x.local.complete_original_metadata_tool_events[0].complete_original_throw===value&&Object.is(x.local.complete_primary_throw.value,value),"tool "+label+" complete local original references retained");
 if(label==="Error"){need(event.complete_original_throw===thrown&&thrown.message===data(value,"message")&&thrown.cause==="NON_NATIVE tool cause","tool Error aliases and complete cause preserved");need(audit.length===1&&x.saved.complete_Root_intrinsic_stack_reads.length===1,"tool Error read once despite primary/event alias");}
 else need(Object.is(event.complete_original_throw,value)&&Object.is(thrown,value)&&audit.length===0,"tool "+label+" exact primitive and no accessor attempt");
 row("tool-throw-"+label,x,{exact_tool_throw_preserved:true,intrinsic_reads:audit.length});
}
{
 const response={isError:true,content:[{type:"text",text:"NON_NATIVE complete tool rejection "+"x".repeat(5000)}],structuredContent:{reason:"NON_NATIVE_FAILURE",complete_request_echo:"retained"}};
 const x=await invokeCase("tool-error-return",{operation:read=>read(metadataPin,"NON_NATIVE error result"),tool:async()=>response}),event=x.full.complete_original_metadata_tool_events[0];
 need(!!x.summary&&x.tools===1&&event.returned&&!event.thrown&&event.complete_original_return.isError===true,"tool error return distinct from throw");
 need(event.complete_original_return.content[0].text===response.content[0].text&&event.complete_original_return.structuredContent.reason===response.structuredContent.reason,"entire long tool error return retained");
 need(x.local.complete_original_metadata_tool_events[0].complete_original_return===response&&x.full.complete_original_throw.present,"original error response retained before reader rejection");
 row("tool-error-return",x,{tool_error_returns:1,complete_body_preserved:true});
}
for(const mode of ["return","throw"]){
 const primary=mode==="throw"?new TypeError("NON_NATIVE primary before renderer",{cause:"kept"}):{status:"NON_NATIVE primary return",exact:12345678901234567890n},renderer=new Error("NON_NATIVE renderer injected failure");
 const x=await invokeCase("renderer-failure-"+mode,{...(mode==="throw"?{throwValue:primary}:{value:primary}),renderError:renderer});
 need(x.caughtPresent&&x.caught===renderer&&!x.summary&&!x.manifest&&x.renderCalls===1,"renderer "+mode+" exact original renderer failure, no PASS");
 need((mode==="throw"?x.local.complete_primary_throw.value:x.local.complete_primary_return.value)===primary&&x.local.complete_renderer_throw.value===renderer&&x.local.complete_renderer_throw.present,"renderer "+mode+" original primary not replaced by secondary");
 need(x.saved&&x.saved.original_fallback_ordinals.length===0&&x.local.complete_portable_snapshot_before_rendering===x.saved&&x.obs.complete_original_return_raw_saved===rawReturn,"renderer "+mode+" portable snapshot and original raw saved first");
 need(x.trace.indexOf(x.ns+":PrimaryStatusBeforeEncoding")<x.trace.indexOf(x.ns+":CompletePortableSnapshotBeforeRendering"),"renderer "+mode+" primary status precedes saved portable snapshot");
 row("renderer-failure-"+mode,x,{primary_identity_preserved:true,portable_snapshot_retained:true,renderer_failure_preserved:true});
}

for(const [label,sentinel]of [["Error",new TypeError("NON_NATIVE injected intrinsic read failure",{cause:"recorded"} )],["null",null],["undefined",undefined]]){
 const audit=[],primary=new Error("NON_NATIVE primary despite getter failure "+label),x=await invokeCase("intrinsic-read-failure-"+label,{throwValue:primary,factory:auditedFactory(audit,{present:true,value:sentinel})});
 refused(x,"intrinsic "+label+" failure");
 need(audit.length===1&&audit[0].thrown&&Object.is(audit[0].thrown_value,sentinel),"intrinsic "+label+" exactly one locally injected attempt");
 const observed=x.instance.rootIntrinsicAccessorReadOriginal(0);
 need(observed.record.attempted&&!observed.record.returned&&observed.record.thrown&&observed.original_throw_present&&Object.is(observed.original_thrown_value,sentinel),"intrinsic "+label+" complete attempt and exact thrown value retained");
 need(observed.record.original_throw_type===(sentinel===null?"null":typeof sentinel)&&x.saved.original_Root_accessor_throw_ordinals.join(",")==="0","intrinsic "+label+" type and local throw locator remain explicit");
 need(x.local.complete_primary_throw.value===primary&&x.instance.originalValue(0).value===x.local.complete_original_packet,"intrinsic "+label+" original primary and whole packet survive");
 observations.push({label:"intrinsic-failure-original-"+label,NON_NATIVE:true,injection:"local lexical Reflect.apply boundary, globals unchanged",complete_original_thrown_descriptor:describeInput(sentinel),complete_accessor_record:observed.record});
 row("intrinsic-read-failure-"+label,x,{attempted_reads:1,primary_identity_preserved:true,original_accessor_throw_preserved:true});
}
{
 const primary=new TypeError("NON_NATIVE primary before state failure"),stateError=new Error("NON_NATIVE external state failure");
 const x=await invokeCase("state-after-local-snapshot",{throwValue:primary,stateError});
 need(x.caughtPresent&&x.caught===stateError&&!x.summary&&!x.manifest&&x.renderCalls===0,"state failure stops before renderer and no PASS");
 need(x.local.complete_primary_throw.value===primary&&x.local.complete_portable_snapshot_before_rendering&&x.saved===x.local.complete_portable_snapshot_before_rendering,"local primary and full portable snapshot survive failed external state");
 need(x.map.get(x.ns+":CompletePortableSnapshotBeforeRendering")===undefined&&x.map.get(x.ns+":OriginalReturnRaw")===rawReturn,"failed external state distinguished from retained local capture");
 row("state-after-local-snapshot",x,{primary_identity_preserved:true,local_portable_snapshot_retained:true,external_snapshot_store_failed:true});
}
{
 const value=new Date("2000-01-01T00:00:00.000Z"),x=await invokeCase("Date-refusal",{value});refused(x,"Date");
 need(x.local.complete_primary_return.value===value&&x.instance.originalValue(0).present,"Date unsupported exact original remains local");
 row("Date-refusal",x,{expected_epoch:946684800000,unsupported_type:"Date"});
}
{
 const x=await invokeCase("old-Root01-refusal",{oldScope:true});
 need(x.caughtPresent&&!x.summary&&x.calls===0&&x.tools===0&&x.trace.length===0,"old actual Root01 scope rejected before operation or state");
 row("old-Root01-refusal",x,{operation_calls:0,state_writes:0,old_UNKNOWN_unchanged:true});
}
{
 const map=new Map(),a=await invokeCase("same-scope-once",{map,value:{status:"NON_NATIVE first"}}),b=await invokeCase("same-scope-once",{map,value:{status:"NON_NATIVE second must not run"}});
 need(!!a.summary&&a.calls===1&&b.caughtPresent&&!b.summary&&b.calls===0&&b.tools===0&&b.trace.length===0,"same independent fake scope refuses second operation");
 need(map.get(a.ns+":Summary")===a.summary&&b.local===a.local,"old capture retained without fabricated second invocation");
 row("same-scope-first",a,{one_operation:true});row("same-scope-refusal",b,{new_operation_calls:0,state_writes:0,previous_capture_unchanged:true});
}
need(Object.getOwnPropertyDescriptor(Error,"prepareStackTrace")===undefined,"control never installs a global stack formatter");
need(rows.every(r=>r.NON_NATIVE===true),"every observation is explicit NON_NATIVE");
const projection={schema:"heptatorch.fixed1071.descriptor-only-deterministic-SOURCE-projection.v1",status:"PASS_DESCRIPTOR_ONLY_SOURCE_AND_NON_NATIVE_CONTROLS",complete_sources:sourceReads,complete_checks:checks,complete_case_rows:rows,counts:{checks:checks.length,case_rows:rows.length,fake_operation_calls:fakeOperationCalls,fake_tool_calls:fakeToolCalls,actual_Join_calls:0,actual_Plan_calls:0,actual_metadata_or_payload_reads:0,actual_log_calls:0,actual_START_or_GO:0,actual_native_or_Torch:0,ref_writes:0},preserved_prior:{prior_SOURCE_status:"REJECTED_FOR_CUSTOM_ACCESSOR_PRE_READ_SIDE_EFFECT",prior_getter_count:2,prior_actual_g22_35:"UNKNOWN",Tensor_capture_changed:false},native_stack_observation:"Exact host intrinsic accessor identity only; no custom stack/name/message/constructor getter invoked by controls",scope:"Root-only source repair, no actual collection invocation"};
return{schema:"heptatorch.fixed1071.descriptor-only-complete-SOURCE-review.v1",status:projection.status,deterministic_projection:projection,complete_NON_NATIVE_observations:observations,complete_input:input,real_Error_stacks_preserved_without_normalization:true,full_fresh_outputs_may_differ_in_real_stack_frames:true,actual_collection_qualification:false,numeric_qualification:false};
}
