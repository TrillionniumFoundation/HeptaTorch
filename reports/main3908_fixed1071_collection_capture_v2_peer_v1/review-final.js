async function reviewFixed1071CaptureV2SOURCE(input,readWhole){
"use strict";
const checks=[],cases=[],observations=[],reads=[],raws=Object.create(null);
function need(v,label,details){const row={ordinal:checks.length,label,pass:!!v};if(details!==undefined)row.details=details;checks.push(row);if(!v)throw Error("CaptureV2 independent SOURCE: "+label);}
if(input.schema!=="heptatorch.fixed1071.capture-v2-independent-input.v1"||typeof readWhole!=="function")throw Error("Exact SOURCE input and reader required");
for(const row of input.complete_sources){const raw=await readWhole(row.pin,row.role);if(typeof raw!=="string")throw Error("Entire SOURCE body required "+row.role);raws[row.role]=raw;reads.push({role:row.role,pin:row.pin});}
const U=new Function(raws.identity)(),T=new Function(raws.utf8+";return createStrictUtf8();")(),GI=new Function(raws.git+";return createReceiptGitBlobIdentity;")()(T),J=new Function(raws.json)();
const git=raw=>GI.gitBlob(T.encode(raw)),identity=raw=>({blob_sha:git(raw),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
for(const row of input.complete_sources)need(same(identity(raws[row.role]),row.pin),"whole SOURCE identity "+row.role);
need(reads.length===16&&new Set(reads.map(r=>r.role)).size===16,"sixteen distinct complete SOURCE roles");
const hand=J(raws.handoff).value,der=J(raws.derivation).value,prior=J(raws.original_failure).value;
const pin=role=>input.complete_sources.find(r=>r.role===role).pin;
for(const [field,role] of [["complete_candidate_invoker","original_v2_invoker"],["complete_derivation","derivation"],["complete_old_invoker","old_invoker"],["complete_original_unknown_failure","original_failure"],["unchanged_published_capture_factory","capture"],["unchanged_base_capture_codec","base"],["unchanged_lossless_parser","json"]])need(same(hand[field],pin(role)),"handoff entire "+field);
need(prior.status==="UNKNOWN_PRIMARY_COLLECTION_OUTCOME_SECONDARY_CAPTURE_FAILED"&&prior.cell==="g22:35"&&prior.execution_id==="fixed1071-preserved-collection-root-01"&&prior.complete_primary_return_or_throw_available===false&&prior.complete_snapshot_available===false&&prior.actual_collection_PASS_claimed===false&&prior.automatic_retry===false&&prior.subsequent_original_invocation_count===0,"complete original UNKNOWN retained");
need(hand.original_unknown_publication===input.original_unknown_publication&&hand.actual_new_scope_authorized===false,"fixed historical publication and no actual authorization");
need(der.complete_before===raws.old_invoker&&der.complete_after===raws.original_v2_invoker&&same(der.before_pin,pin("old_invoker"))&&same(der.after_pin,pin("original_v2_invoker")),"complete before and after pinned");
need(der.complete_coordinate_edits.length===6,"exact six source edits");
let forward=der.complete_before;
for(let i=0;i<der.complete_coordinate_edits.length;i++){const e=der.complete_coordinate_edits[i];need(Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,"edit "+i+" exact current before span");forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
need(forward===der.complete_after,"complete forward result equals candidate");
for(let i=der.complete_coordinate_edits.length-1;i>=0;i--){const e=der.complete_coordinate_edits[i];need(forward.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+i+" exact current after span");forward=forward.slice(0,e.offset)+e.before+forward.slice(e.offset+e.after.length);}
need(forward===raws.old_invoker,"whole inverse equals original");
for(const [role,beforeRole,afterRole,count] of [["root_capture_derivation","capture","root_capture",7],["invoker_derivation","original_v2_invoker","invoker",8]]){
 const d=J(raws[role]).value;need(d.complete_before===raws[beforeRole]&&d.complete_after===raws[afterRole]&&same(d.before_pin,pin(beforeRole))&&same(d.after_pin,pin(afterRole)),role+" complete before and after");
 need(d.complete_coordinate_edits.length===count,role+" exact edit count");let cur=d.complete_before;
 for(let i=0;i<count;i++){const e=d.complete_coordinate_edits[i];need(cur.slice(e.offset,e.offset+e.before.length)===e.before,role+" forward span "+i);cur=cur.slice(0,e.offset)+e.after+cur.slice(e.offset+e.before.length);}
 need(cur===d.complete_after,role+" complete forward");
 for(let i=count-1;i>=0;i--){const e=d.complete_coordinate_edits[i];need(cur.slice(e.offset,e.offset+e.after.length)===e.after,role+" inverse span "+i);cur=cur.slice(0,e.offset)+e.before+cur.slice(e.offset+e.after.length);}
 need(cur===d.complete_before,role+" complete inverse");
}
const observed=J(raws.original_Error_control_failure).value;
need(observed.original_Plan_or_Join_calls===0&&observed.actual_tools===0&&observed.actual_STARTs===0&&observed.complete_secondary_throw.message==="Unsupported original value; do not claim a complete portable capture"&&observed.complete_native_Error_descriptor_probe.ordinary_new_Error_stack_kind==="accessor"&&observed.complete_native_Error_descriptor_probe.same_getter_identity===true&&observed.complete_native_Error_descriptor_probe.same_setter_identity===true,"entire original real-Error NON_NATIVE counterexample preserved");
need(raws.root_capture.includes("d.get===rootIntrinsicErrorStack.get&&d.set===rootIntrinsicErrorStack.set&&d.enumerable===rootIntrinsicErrorStack.enumerable&&d.configurable===rootIntrinsicErrorStack.configurable")&&raws.root_capture.includes("isError&&k===\"stack\""),"Root derivation permits only exact intrinsic Error.stack descriptor");
need(raws.invoker.indexOf("local.complete_primary_return=")<raws.invoker.indexOf("portable.record(")&&raws.invoker.indexOf("local.complete_portable_snapshot_before_rendering=portableSnapshot")<raws.invoker.indexOf("C.render("),"exact complete primary references and portable snapshot locally retained before normalization/rendering");
const oldMetadata=raws.old_invoker.slice(raws.old_invoker.indexOf("async function readWholeMetadata"),raws.old_invoker.indexOf("let returned,thrown"));
const newMetadata=raws.invoker.slice(raws.invoker.indexOf("async function readWholeMetadata"),raws.invoker.indexOf("let returned,thrown"));
need(oldMetadata===newMetadata,"entire metadata read and complete tool capture function unchanged");
need(newMetadata.includes("events.length>=4096")&&newMetadata.includes("pin.bytes>16777216")&&newMetadata.includes('pin.blob_sha==="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"'),"original event/metadata bounds and unknown-write denial unchanged");
need(!/github_create|update_ref|workflow_dispatch|Plan\.admit|CollectionJoin/.test(raws.invoker),"invoker has no mutation, dispatch, Plan or Join implementation");
need(raws.invoker.indexOf('state.set(ns+":OriginalReturnRaw"')<raws.invoker.indexOf("portable.record(")&&raws.invoker.indexOf('state.set(ns+":PrimaryStatusBeforeEncoding"')<raws.invoker.indexOf("portable.record("),"raw return and primary flags saved before typed encoding");
need(raws.invoker.indexOf('state.set(ns+":CompletePortableSnapshotBeforeRendering"')<raws.invoker.indexOf("C.render("),"complete portable snapshot saved before renderer");
const invoke=new Function("return ("+raws.invoker+");")(),CaptureFactory=new Function(raws.root_capture+";return createFixed1071RootErrorAwareCapture;")(),BaseFactory=new Function(raws.base+";return createDptrMetadataCaptureCodec;")(),C=BaseFactory(U,J);
const bounds={maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096};
let fakeCalls=0,actualCalls=0;
function wrap(value){const cap=CaptureFactory(C,U,bounds),row=cap.record("NON_NATIVE.complete_original_value",value);return{complete_snapshot:cap.snapshot(),capture_failed:row.capture_failed};}
function get(root,path){let at=root;for(const key of path){need(at&&typeof at==="object"&&Object.hasOwn(at,key),"portable target path "+JSON.stringify(path));at=at[key];}return at;}
function put(root,path,value){if(path.length===0)return value;const parent=get(root,path.slice(0,-1));need(Object.hasOwn(parent,path[path.length-1]),"portable placeholder "+JSON.stringify(path));parent[path[path.length-1]]=value;return root;}
function decode(snapshot){
 need(snapshot.complete_events.length===1&&snapshot.original_fallback_ordinals.length===0,"one complete portable packet");
 const row=snapshot.complete_events[0];need(row.kind==="Root.complete_original_collection_outcome"&&row.capture_failed===false,"portable packet complete");
 const p=row.complete_value;let full=C.unpack(p.complete_value);
 for(const ref of p.complete_string_references){const v=snapshot.complete_string_vault[ref.vault_index];need(v&&U.identity(v.complete_text).bytes===v.identity.bytes&&U.identity(v.complete_text).sha256===v.identity.sha256,"whole interned string");full=put(full,ref.path,v.complete_text);}
 for(const ref of p.complete_numeric_bit_paths){need(/^[0-9a-f]{16}$/.test(ref.binary64_bits),"complete binary64 spelling");const b=new Uint8Array(8);for(let i=0;i<8;i++)b[i]=parseInt(ref.binary64_bits.slice(i*2,i*2+2),16);full=put(full,ref.path,new DataView(b.buffer).getFloat64(0,false));}
 for(const ref of p.complete_reference_paths)full=put(full,ref.path,get(full,ref.target));
 return{full,packet:p};
}
const nativeErrorStack=Object.getOwnPropertyDescriptor(new Error("NON_NATIVE control intrinsic Error.stack"),"stack");
function sourceValue(object,key,descriptor,label){if(Object.hasOwn(descriptor,"value"))return descriptor.value;need(object instanceof Error&&key==="stack"&&nativeErrorStack&&descriptor.get===nativeErrorStack.get&&descriptor.set===nativeErrorStack.set&&descriptor.enumerable===nativeErrorStack.enumerable&&descriptor.configurable===nativeErrorStack.configurable,label+" exact native Error.stack accessor");return Reflect.apply(nativeErrorStack.get,object,[]);}
function equalValue(actual,expected,label,seen=new Map()){
 if(expected===null||typeof expected!=="object"){need(Object.is(actual,expected),label+" exact scalar");return;}
 if(expected instanceof Uint8Array){need(actual instanceof Uint8Array&&actual.length===expected.length&&actual.every((v,i)=>v===expected[i]),label+" complete binary");return;}
 if(seen.has(expected)){need(actual===seen.get(expected),label+" shared reference");return;}seen.set(expected,actual);
 const keys=expected instanceof Error?Object.getOwnPropertyNames(expected):Object.keys(expected);
 need(actual&&typeof actual==="object"&&Object.keys(actual).length===keys.length&&keys.every(k=>Object.hasOwn(actual,k)),label+" complete own fields");
 for(const key of keys){const desc=Object.getOwnPropertyDescriptor(expected,key);need(!!desc,label+" original descriptor "+key);equalValue(actual[key],sourceValue(expected,key,desc,label),label+"."+key,seen);}
}
function verifyError(packet,path,original,label){
 const row=packet.complete_Error_objects.find(r=>JSON.stringify(r.path)===JSON.stringify(path));
 need(row&&row.prototype_name===Object.getPrototypeOf(original).constructor.name,label+" true Error prototype recorded");
 for(const k of ["name","message","stack"])need(row.description[k]===original[k],label+" original "+k+" preserved");
 const keys=Object.getOwnPropertyNames(original);need(row.complete_own_property_descriptors.length===keys.length,label+" all own descriptors");
 for(const key of keys){const d=Object.getOwnPropertyDescriptor(original,key),got=row.complete_own_property_descriptors.find(r=>r.key===key),kind=Object.hasOwn(d,"value")?"data":"accessor";need(got&&got.kind===kind&&got.enumerable===d.enumerable&&got.configurable===d.configurable&&got.writable===(d.writable??null),label+" descriptor "+key);if(kind==="accessor")need(got.get_source===d.get.toString()&&got.set_source===(typeof d.set==="function"?d.set.toString():null),label+" full accessor source "+key);}
}
function realError(type,label,cause){
 const e=type==="TypeError"?new TypeError("NON_NATIVE "+label,{cause}):new Error("NON_NATIVE "+label,{cause});
 Object.defineProperty(e,"nonenumerable_control",{value:{label,exact:12345678901234567890n},enumerable:false,writable:false,configurable:false});
 return e;
}
const referenceText='{"NON_NATIVE":true,"physical_ns":1797685553986579978,"decimal":1.2300e-400,"zero":-0}\n';
const metadataPin=identity(referenceText);
function fixtureScope(label){return{execution_id:"NON_NATIVE_collection_capture_v2_"+label,authorization:"ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1",source_publication:"a".repeat(40),START_publication:"b".repeat(40),SOURCE_controls_only:true};}
async function runCase(label,options={}){
 const map=options.map||new Map(),trace=[],scope=options.scope||fixtureScope(label),ns="Fixed1071Collection28:"+scope.execution_id,realCaps=[];
 let runCalls=0,toolCalls=0,renderCalls=0,caughtPresent=false,caught,summary;
 const originalRaw=Object.hasOwn(options,"originalRaw")?options.originalRaw:referenceText,snapshot=options.snapshot||{terminal:{status:"NON_NATIVE_TERMINAL",completed_part_index_checks:0,completed_whole_file_checks:0,original_Join_calls:0},complete_original_values:{safe:1}};
 const prepared={source_receipt:{status:"NON_NATIVE_SOURCE_FIXTURE_ONLY",actual_Plan_or_Join_calls:0},async runActual(auth,read){runCalls++;fakeCalls++;need(auth===scope.authorization,label+" fake operation auth");if(options.operation)return await options.operation(read);if(Object.hasOwn(options,"throwValue"))throw options.throwValue;return Object.hasOwn(options,"returnValue")?options.returnValue:{status:"NON_NATIVE_COMPLETE",actual_original_Join_calls:0};},getCompleteReturnRaw:()=>originalRaw,snapshot:()=>snapshot,getOriginalThrow:()=>({present:Object.hasOwn(options,"throwValue"),value:options.throwValue})};
 const blobTools={async mcp__codex_apps__github_fetch_blob(request){toolCalls++;fakeCalls++;trace.push({kind:"NON_NATIVE_TOOL_CALL",request});if(options.tool)return await options.tool(request);return{content:[{type:"text",text:referenceText}],structuredContent:{content:referenceText},isError:false};}};
 const state={get:key=>map.get(key),set:(key,value)=>{trace.push({kind:"NON_NATIVE_STATE_SET",key});if(options.stateErrorAt&&key.endsWith(options.stateErrorAt))throw options.stateError;map.set(key,value);}};
 const factory=(c,u,l)=>{need(JSON.stringify(l)===JSON.stringify(bounds),label+" unchanged capture limits");const cap=(options.captureFactoryOverride||CaptureFactory)(c,u,l);realCaps.push(cap);return cap;};
 const usedC=options.rendererError?Object.freeze({...C,render:()=>{renderCalls++;throw options.rendererError;}}):Object.freeze({...C,render:env=>{renderCalls++;return C.render(env);}});
 try{summary=await invoke(prepared,blobTools,usedC,U,git,state,scope,options.progress,factory);}catch(e){caughtPresent=true;caught=e;}
 const foundLocal=typeof invoke.getLastInvocationCapture==="function"?invoke.getLastInvocationCapture():null,local=foundLocal?.scope?.execution_id===scope.execution_id?foundLocal:null;
 const saved=map.get(ns+":CompletePortableSnapshotBeforeRendering"),manifest=map.get(ns+":CaptureManifest"),primary=map.get(ns+":PrimaryStatusBeforeEncoding");
 let captureRaw=null,portable=null,decoded=null;
 if(manifest){let offset=0;captureRaw=manifest.complete_local_parts.map((p,i)=>{const text=map.get(ns+":capture-part:"+i);need(p.ordinal===i&&p.start_utf16===offset&&typeof text==="string"&&p.end_utf16===offset+text.length&&same(identity(text),p),label+" every entire capture part "+i);offset=p.end_utf16;return text;}).join("");need(same(identity(captureRaw),manifest.complete_logical_capture),label+" entire capture identity");portable=C.parse(captureRaw);need(JSON.stringify(portable)===JSON.stringify(saved),label+" rendered packet equals pre-render saved snapshot");}
 else portable=saved||local?.complete_portable_snapshot_before_rendering||null;
 if(portable&&portable.original_fallback_ordinals.length===0)decoded=decode(portable);
 const observation={label,scope:"EXPLICIT_NON_NATIVE_ONLY",complete_state_write_order:trace.filter(r=>r.kind==="NON_NATIVE_STATE_SET").map(r=>r.key),complete_fake_tool_requests:trace.filter(r=>r.kind==="NON_NATIVE_TOOL_CALL"),complete_primary_status:primary??null,complete_original_return_raw_saved:map.has(ns+":OriginalReturnRaw")?{present:true,value:map.get(ns+":OriginalReturnRaw")}:{present:false},complete_portable_snapshot:saved??null,complete_local_only_portable_snapshot:!saved?(local?.complete_portable_snapshot_before_rendering??null):null,complete_rendered_capture_raw:captureRaw,complete_capture_manifest:manifest??null,complete_encoding_status:map.get(ns+":EncodingStatus")??null,complete_invoker_summary:summary??null,invoker_thrown_present:caughtPresent,complete_invoker_throw:caughtPresent?wrap(caught):null,run_calls:runCalls,fake_tool_calls:toolCalls,renderer_calls:renderCalls};
 observations.push(observation);
 return{label,map,trace,scope,ns,prepared,summary,caughtPresent,caught,primary,saved,manifest,captureRaw,decoded,runCalls,toolCalls,renderCalls,realCaps,observation,local};
}
function semantic(label,x,extra={}){const value={label,scope:"NON_NATIVE",run_calls:x.runCalls,fake_tool_calls:x.toolCalls,returned_summary:!!x.summary,invoker_thrown:x.caughtPresent,capture_manifest_present:!!x.manifest,portable_saved:!!x.saved,...extra};cases.push(value);}
function completeSuccess(x){
 need(x.runCalls===1&&!x.caughtPresent&&x.summary&&x.summary.complete_Error_aware_portable_capture===true,x.label+" complete success envelope");
 need(x.primary&&x.map.has(x.ns+":OriginalReturnRaw")&&x.saved,x.label+" saved primary/raw/portable");
 need(x.local&&x.local.complete_primary_return.present===x.primary.returned_present&&x.local.complete_primary_throw.present===x.primary.thrown_present&&x.local.complete_portable_snapshot_before_rendering===x.saved,x.label+" exact local primary and portable latch");
 for(const r of x.saved.complete_Root_intrinsic_stack_reads){need(r.attempted===true&&r.returned===true&&r.thrown===false&&r.exact_intrinsic_getter===true&&r.exact_intrinsic_setter===true&&r.complete_descriptor.kind==="accessor"&&(typeof r.complete_original_return==="string"||r.complete_original_return===undefined),x.label+" complete intrinsic stack read "+r.ordinal);}
 const order=x.observation.complete_state_write_order,pi=order.indexOf(x.ns+":PrimaryStatusBeforeEncoding"),si=order.indexOf(x.ns+":CompletePortableSnapshotBeforeRendering"),mi=order.indexOf(x.ns+":CaptureManifest");
 need(pi>=0&&si>pi&&mi>si,x.label+" primary/portable/manifest order");
 need(x.summary.prior_root01_outcome==="UNKNOWN"&&x.summary.automatic_retry===false&&x.summary.numerical_qualification===false&&x.summary.full_application_qualified===false,x.label+" old unknown and qualification bounds");
 need(x.decoded.full.old_W0_FAIL_W10_UNKNOWN_W13_FAIL_preserved===true&&x.decoded.full.actual_archive_or_stream_decodes===0&&x.decoded.full.actual_Git_CREATES_inside_join===0,x.label+" complete original failure flags");
}
const shared={value:"same original object"},complex={status:"NON_NATIVE_COMPLETE",negative_zero:-0,nan:NaN,positive_infinity:Infinity,negative_infinity:-Infinity,ordinary_float:1.25,subnormal:Number.MIN_VALUE,bigint:123456789012345678901234567890n,binary0:new Uint8Array(),binary1:Uint8Array.of(0),binary2:Uint8Array.of(0,255),binary3:Uint8Array.of(0,128,255),left:shared,right:shared,long:"NON_NATIVE_".repeat(410)};complex.self=complex;
{
 const x=await runCase("complex_return",{returnValue:complex,snapshot:{terminal:{status:"NON_NATIVE_TERMINAL",original_Join_calls:0},echo:shared}});completeSuccess(x);equalValue(x.decoded.full.complete_original_return.value,complex,"complex exact return");need(x.decoded.full.complete_original_return.value.left===x.decoded.full.complete_original_return.value.right&&x.decoded.full.complete_original_return.value.self===x.decoded.full.complete_original_return.value,"shared and cyclic references survive typed packet");need(x.primary.returned_present===true&&x.primary.thrown_present===false,"complex original returned flags");semantic(x.label,x,{binary_cases:4,full_shared_reference:true});
}
for(const kind of ["Error","TypeError"]){
 const cause=realError(kind==="Error"?"TypeError":"Error",kind+" cause",null),original=realError(kind,kind+" original",cause);
 const x=await runCase("real_"+kind,{throwValue:original});completeSuccess(x);
 need(x.primary.thrown_present===true&&x.primary.returned_present===false,"real "+kind+" primary throw flags");
 equalValue(x.decoded.full.complete_original_throw.value,original,"real "+kind+" full Error");
 verifyError(x.decoded.packet,["complete_original_throw","value"],original,kind);
 verifyError(x.decoded.packet,["complete_original_throw","value","cause"],cause,kind+" cause");
 need(x.decoded.full.complete_wrapper_original_throw.value===x.decoded.full.complete_original_throw.value,"real "+kind+" original identity shared with wrapper");
 semantic(x.label,x,{real_instanceof_Error:original instanceof Error,real_instanceof_TypeError:original instanceof TypeError,own_non_enumerable_and_cause:true});
}
for(const [label,value] of [["null",null],["undefined",undefined],["false",false],["zero",0],["negative_zero",-0],["string","NON_NATIVE exact thrown string"],["bigint",999999999999999999999n]]){
 const x=await runCase("primitive_throw_"+label,{throwValue:value});completeSuccess(x);need(x.primary.thrown_present&&x.primary.returned_present===false,"primitive "+label+" explicit present flag");need(Object.is(x.decoded.full.complete_original_throw.value,value)&&x.decoded.full.complete_original_throw.present===true,"primitive "+label+" exact original");semantic(x.label,x,{exact_original_primitive:true});
}
{
 const response={content:[{type:"text",text:"entire visible fake response"}],structuredContent:{content:referenceText,bytes:Uint8Array.of(1,2,3),nested:{exact:55555555555555555n}},isError:false};
 const x=await runCase("tool_success",{tool:async()=>response,operation:async read=>({status:"NON_NATIVE_COMPLETE",body:await read(metadataPin,"NON_NATIVE_saved_metadata")})});completeSuccess(x);const event=x.decoded.full.complete_original_metadata_tool_events[0];need(x.toolCalls===1&&event.returned===true&&event.thrown===false,"successful tool flags");equalValue(event.complete_original_return,response,"entire successful tool response");need(event.complete_request.blob_sha===metadataPin.blob_sha,"complete successful tool request");semantic(x.label,x,{complete_original_response:true});
}
for(const [label,value] of [["real_Error",realError("Error","fake tool thrown",null)],["null",null],["undefined",undefined]]){
 const x=await runCase("tool_throw_"+label,{tool:async()=>{throw value;},operation:async read=>{await read(metadataPin,"NON_NATIVE_tool_throw");return{status:"UNREACHABLE"};}});completeSuccess(x);const event=x.decoded.full.complete_original_metadata_tool_events[0];need(x.toolCalls===1&&event.thrown===true&&event.returned===false,"tool "+label+" explicit thrown flags");equalValue(event.complete_original_throw,value,"tool "+label+" complete original throw");equalValue(x.decoded.full.complete_original_throw.value,value,"tool "+label+" propagated primary");need(x.summary.tool_throws===1&&x.summary.tool_error_returns===0,"tool "+label+" counters");semantic(x.label,x,{tool_original_preserved:true});
}
{
 const response={isError:true,content:[{type:"text",text:"ENTIRE_NON_NATIVE_ERROR_RETURN\nwith second line"}],structuredContent:{error:"exact simulated unavailable metadata",error_code:"NON_NATIVE",error_data:{nested:["a",null,false,0],binary:Uint8Array.of(4,5,6)}}};
 const x=await runCase("tool_error_return",{tool:async()=>response,operation:async read=>{await read(metadataPin,"NON_NATIVE_error_return");return{status:"UNREACHABLE"};}});completeSuccess(x);const event=x.decoded.full.complete_original_metadata_tool_events[0];equalValue(event.complete_original_return,response,"complete error tool return");need(event.returned===true&&event.thrown===false&&x.summary.tool_error_returns===1&&x.summary.tool_throws===0,"error return distinct from tool throw");need(x.primary.thrown_present&&x.decoded.full.complete_original_throw.value.message.includes("Complete immutable saved metadata body unavailable"),"error return causes separately captured real primary Error");semantic(x.label,x,{complete_original_response:true});
}
{
 const state=new Map(),scope=fixtureScope("same_scope");
 const first=await runCase("same_scope_first",{map:state,scope});completeSuccess(first);const before=state.size;
 const second=await runCase("same_scope_rejected",{map:state,scope});need(second.caughtPresent&&second.caught instanceof Error&&second.runCalls===0&&second.toolCalls===0&&second.trace.length===0&&state.size===before,"same-scope second invocation refused before operation and state changes");semantic(first.label,first);semantic(second.label,second,{refused_before_fake_operation:true});
}
{
 const x=await runCase("old_root01_refused",{scope:{...fixtureScope("old"),execution_id:"fixed1071-preserved-collection-root-01"}});need(x.caughtPresent&&x.caught instanceof Error&&x.runCalls===0&&x.toolCalls===0&&x.trace.length===0,"old Root01 exact scope refused before operation");semantic(x.label,x,{refused_before_fake_operation:true});
}
for(const variant of ["after_return","after_throw"]){
 const rendererError=realError("TypeError","injected renderer "+variant,null),original=realError("Error","original before renderer",null);
 const options={rendererError,snapshot:{terminal:{status:"NON_NATIVE_TERMINAL",original_Join_calls:0},retained:Uint8Array.of(9,8,7)}};
 if(variant==="after_throw")options.throwValue=original;else options.returnValue={status:"NON_NATIVE_COMPLETE",all:complex};
 const x=await runCase("renderer_failure_"+variant,options);
 need(x.caughtPresent&&x.caught===rendererError&&x.runCalls===1&&x.renderCalls===1&&!x.manifest&&!x.summary,"renderer "+variant+" secondary exact throw, no portable PASS");
 need(x.map.get(x.ns+":OriginalReturnRaw")===referenceText&&x.primary&&x.saved&&x.decoded,"renderer "+variant+" exact primary raw and complete portable snapshot already saved");
 need(x.local&&x.local.complete_renderer_throw.present&&x.local.complete_renderer_throw.value===rendererError&&x.local.complete_portable_snapshot_before_rendering===x.saved,"renderer "+variant+" exact secondary retained in local latch");
 need(variant==="after_throw"?x.local.complete_primary_throw.value===original:x.local.complete_primary_return.value===options.returnValue,"renderer "+variant+" exact pre-normalization original value retained");
 need(x.primary.thrown_present===(variant==="after_throw")&&x.primary.returned_present===(variant==="after_return"),"renderer "+variant+" independent original outcome flags");
 if(variant==="after_throw")equalValue(x.decoded.full.complete_original_throw.value,original,"renderer original Error retained");else equalValue(x.decoded.full.complete_original_return.value,options.returnValue,"renderer original return retained");
 semantic(x.label,x,{renderer_failure_after_primary_preservation:true});
}
for(const [label,value] of [["Date",new Date(0)],["custom_class",new(class NonNativeUnsupported{constructor(){this.value=7;}})()]]){
 const x=await runCase("unsupported_"+label,{returnValue:{status:"NON_NATIVE_NOT_ADMITTED",unsupported:value}});
 need(x.runCalls===1&&x.caughtPresent&&x.caught instanceof Error&&!x.summary&&!x.manifest&&x.renderCalls===0,"unsupported "+label+" explicitly refuses complete portable PASS");
 need(x.primary.returned_present===true&&x.map.get(x.ns+":OriginalReturnRaw")===referenceText&&x.saved.original_fallback_ordinals.length===1,"unsupported "+label+" original flags/raw and capture failure saved");
 need(x.map.get(x.ns+":EncodingStatus").status==="UNSUPPORTED_ORIGINAL_VALUE_CAPTURE_STOPPED","unsupported "+label+" explicit stopped status");
 need(x.realCaps.length===1&&x.realCaps[0].originalValue(0).present&&x.realCaps[0].originalValue(0).value.complete_original_return.value.unsupported===value,"unsupported "+label+" local Capture fallback retains exact object");
 semantic(x.label,x,{unsupported_complete_portable_PASS:false,local_capture_fallback_only:true});
}
for(const variant of ["getter","setter","flags"]){
 const value=new Error("NON_NATIVE unsupported stack descriptor "+variant),desc=Object.getOwnPropertyDescriptor(value,"stack");
 need(desc&&!Object.hasOwn(desc,"value"),"this exact host control uses intrinsic accessor stack");
 if(variant==="getter")Object.defineProperty(value,"stack",{...desc,get:function(){return "NON_NATIVE custom getter";}});
 else if(variant==="setter")Object.defineProperty(value,"stack",{...desc,set:function(value){void value;}});
 else Object.defineProperty(value,"stack",{...desc,enumerable:!desc.enumerable});
 const x=await runCase("unsupported_Error_stack_"+variant,{returnValue:{status:"NON_NATIVE_NOT_ADMITTED",value}});
 need(x.caughtPresent&&!x.summary&&!x.manifest&&x.renderCalls===0&&x.saved.original_fallback_ordinals.length===1,"nonintrinsic stack "+variant+" explicitly refuses complete portable PASS");
 need(x.primary.returned_present===true&&x.map.get(x.ns+":OriginalReturnRaw")===referenceText&&x.local.complete_primary_return.value.value===value,"nonintrinsic stack "+variant+" exact primary/raw retained");
 semantic(x.label,x,{intrinsic_descriptor_mismatch_refused:true});
}
for(const [label,sentinel] of [["null",null],["undefined",undefined],["Error",realError("Error","NON_NATIVE intrinsic read throw",null)]]){
 let attempts=0;const shadowReflect={apply:(fn,receiver,args)=>{attempts++;need(fn===nativeErrorStack.get&&receiver instanceof Error&&Array.isArray(args)&&args.length===0,"injected intrinsic reader exact call");throw sentinel;}};
 const injectedFactory=new Function("Reflect",raws.root_capture+";return createFixed1071RootErrorAwareCapture;")(shadowReflect),original=new Error("NON_NATIVE original with injected intrinsic read");
 const originalReturn={status:"NON_NATIVE_NOT_ADMITTED",error:original};const x=await runCase("intrinsic_read_throw_"+label,{captureFactoryOverride:injectedFactory,returnValue:originalReturn});
 need(x.caughtPresent&&!x.summary&&!x.manifest&&x.renderCalls===0&&attempts===1,"intrinsic "+label+" one injected read and explicit stop");
 const r=x.local.capture_instance.rootIntrinsicAccessorReadOriginal(0);
 need(r.original_throw_present===true&&Object.is(r.original_thrown_value,sentinel)&&r.record.attempted===true&&r.record.thrown===true&&r.record.returned===false,"intrinsic "+label+" complete original thrown value retained");
 need(x.local.complete_primary_return.value===originalReturn&&x.saved.original_Root_accessor_throw_ordinals.length===1&&x.saved.original_Root_accessor_throw_ordinals[0]===0,"intrinsic "+label+" primary and portable failure state retained");
 x.observation.complete_injected_original_accessor_throw=wrap(sentinel);semantic(x.label,x,{injected_Reflect_apply_only:true,original_accessor_throw_preserved:true});
}
{
 const stateError=realError("TypeError","NON_NATIVE external state",null),originalReturn={status:"NON_NATIVE_COMPLETE",value:complex};
 const x=await runCase("state_failure_after_local_portable",{stateErrorAt:":CompletePortableSnapshotBeforeRendering",stateError,returnValue:originalReturn});
 need(x.caughtPresent&&x.caught===stateError&&!x.manifest&&!x.summary&&x.renderCalls===0&&!x.saved,"state failure preserves exact secondary and refuses completion");
 need(x.local&&x.local.complete_primary_return.value===originalReturn&&x.local.complete_portable_snapshot_before_rendering&&x.decoded&&x.map.get(x.ns+":OriginalReturnRaw")===referenceText,"state failure retains complete local primary/portable and original raw");
 equalValue(x.decoded.full.complete_original_return.value,originalReturn,"state failure complete original return");semantic(x.label,x,{local_primary_and_portable_retained:true});
}
{
 const progressError=realError("TypeError","NON_NATIVE progress observer",null);
 const x=await runCase("progress_secondary",{progress:()=>{throw progressError;},operation:async read=>{for(let i=0;i<200;i++)await read(metadataPin,"NON_NATIVE_progress/"+i);return{status:"NON_NATIVE_COMPLETE"};}});
 completeSuccess(x);need(x.toolCalls===200&&x.summary.secondary_observations===1&&x.decoded.full.complete_original_metadata_tool_events.length===200,"progress secondary and every fake tool event retained");
 equalValue(x.decoded.full.complete_secondary_observations[0].original_throw,progressError,"complete progress secondary Error");
 need(x.primary.returned_present&&!x.primary.thrown_present,"progress secondary does not replace primary success");semantic(x.label,x,{complete_secondary_preserved:true});
}
const result={schema:"heptatorch.fixed1071.capture-v2-independent-SOURCE-result.v1",status:"PASS_COMPLETE_FINITE_SOURCE_AND_NON_NATIVE_CAPTURE_CONTROLS",checks:checks.length,complete_checks:checks,complete_source_reads:reads,complete_case_semantics:cases,NON_NATIVE_cases:cases.length,NON_NATIVE_operation_calls:cases.reduce((n,c)=>n+c.run_calls,0),NON_NATIVE_tool_calls:cases.reduce((n,c)=>n+c.fake_tool_calls,0),complete_live_observations:observations,original_g22_35_status:"UNKNOWN",original_primary_outcome_reconstructed:false,original_Plan_or_Join_calls:actualCalls,actual_index_or_payload_reads:0,original_log_API_calls:0,archive_or_stream_decodes:0,actual_GO_or_START_created:0,actual_Git_mutations:0,refs_written:false,live_Error_stacks_preserved:true,complete_captures_need_not_be_byte_equal_across_fresh_real_Error_construction:true,known_scope_limitations:["SOURCE and explicit NON_NATIVE substitutions only; no actual collection invocation.","One synchronous external state failure after local portable capture is covered. Arbitrary state-provider failures before operation issuance are not generalized.","Unsupported Date/custom-class values explicitly stop; their full live fallback is private to the Capture instance and is not asserted to be durable.","Actual Error stacks are retained exactly in each observation; fresh assertions are compared separately from runtime stack text."]};
return result;
}
