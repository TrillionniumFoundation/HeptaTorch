function createTensor3908Saved188InvocationCapture(C,tools,state){
"use strict";
const events=[],originals=[],strings=new Map();
let used=false,loaderCalls=0,returned=false,threw=false,returnValue,throwValue,terminal=null,receiverSnapshotStatus="NOT_ATTEMPTED";
function need(v,s){if(!v)throw Error("Tensor3908 invocation capture: "+s);}
function intern(s){if(strings.has(s))return strings.get(s);strings.set(s,s);return s;}
function describe(e){const r={value_type:e===null?"null":typeof e};try{r.name=typeof e?.name==="string"?e.name:null;}catch(x){r.name_unreadable=true;}try{r.message=typeof e?.message==="string"?e.message:null;}catch(x){r.message_unreadable=true;}try{r.stack=typeof e?.stack==="string"?e.stack:null;}catch(x){r.stack_unreadable=true;}return r;}
function detached(v,seen=new Map()){
 if(v===null||typeof v!=="object")return v;if(seen.has(v))return seen.get(v);
 if(v instanceof Uint8Array){const o=v.slice();seen.set(v,o);return o;}
 const o=Array.isArray(v)?[]:Object.create(Object.getPrototypeOf(v));seen.set(v,o);
 for(const k of Reflect.ownKeys(v)){if(Array.isArray(v)&&k==="length")continue;const d=Object.getOwnPropertyDescriptor(v,k);if(Object.hasOwn(d,"value"))d.value=detached(d.value,seen);Object.defineProperty(o,k,d);}return o;
}
function portable(value){
 const errors=[],references=[],numbers=[],seen=new Map();
 function visit(v,path){
  if(typeof v==="string")return intern(v);
  if(typeof v==="number"&&(!Number.isSafeInteger(v)||Object.is(v,-0))){
   const b=new ArrayBuffer(8),d=new DataView(b);d.setFloat64(0,v,false);let bits="";for(let i=0;i<8;i++)bits+=d.getUint8(i).toString(16).padStart(2,"0");
   numbers.push({path:path.slice(),encoding:"original-JavaScript-binary64-bits",bits});return null;
  }
  if(v===null||typeof v!=="object")return v;
  if(v instanceof Uint8Array)return v.slice();
  if(seen.has(v)){references.push({path:path.slice(),target:seen.get(v).slice()});return null;}seen.set(v,path.slice());
  const isError=v instanceof Error,out=Array.isArray(v)?[]:Object.create(null),errorDescription=isError?describe(v):null;
  if(isError)errors.push({path:path.slice(),description:errorDescription,own_property_descriptors:Reflect.ownKeys(v).map(k=>{need(typeof k==="string","no symbol-key Error in portable evidence");const d=Object.getOwnPropertyDescriptor(v,k);return{key:k,kind:Object.hasOwn(d,"value")?"data":"accessor",enumerable:d.enumerable,configurable:d.configurable,writable:d.writable??null,get_source:typeof d.get==="function"?d.get.toString():null,set_source:typeof d.set==="function"?d.set.toString():null};})});
  else need(Array.isArray(v)||Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null,"plain tool/state values or complete Error");
  const keys=isError?Object.getOwnPropertyNames(v):Object.keys(v);
  for(const k of keys){const d=Object.getOwnPropertyDescriptor(v,k);need(d,"complete own property descriptor");if(Object.hasOwn(d,"value"))out[k]=visit(d.value,path.concat(Array.isArray(v)?Number(k):k));else{need(isError&&["name","message","stack"].includes(k)&&errorDescription[k+"_unreadable"]!==true,"only standard Error description accessors are observed");out[k]=errorDescription[k];}}
  return out;
 }
 return{schema:"heptatorch.public.tensor3908.root-invocation-value.v1",complete_value:C.pack(visit(value,[])),complete_Error_objects:errors,complete_reference_paths:references,complete_numeric_bit_paths:numbers,raw_JSON_strings_unchanged:true,original_numeric_lexemes_in_strings_unchanged:true};
}
function keep(kind,value){
 const row={ordinal:events.length,kind,complete_value:null,capture_failed:false,complete_capture_error:null};events.push(row);originals.push(value);
 try{row.complete_value=portable(value);originals[row.ordinal]=undefined;}
 catch(e){row.capture_failed=true;row.complete_capture_error=describe(e);row.original_capture_error=e;}
 return row;
}
function keepRequired(kind,value){const r=keep(kind,value);if(r.capture_failed)throw r.original_capture_error;return r;}
function original(index){need(Number.isSafeInteger(index)&&index>=0&&index<originals.length,"captured record ordinal");return originals[index];}
function callState(name,args){
 keepRequired("state."+name+".arguments",args);let value;
 try{value=state[name](...args.map(v=>detached(v)));}
 catch(e){keep("state."+name+".throw",{original_thrown_value:e});throw e;}
 keepRequired("state."+name+".return",value);return value;
}
const environment={
 tools:{
  async mcp__codex_apps__github_fetch_blob(args){
   keepRequired("tool.GET.arguments",args);let value;
   try{value=await tools.mcp__codex_apps__github_fetch_blob(detached(args));}
   catch(e){keep("tool.GET.throw",{original_thrown_value:e});throw e;}
   keepRequired("tool.GET.return",value);return value;
  },
  async mcp__codex_apps__github_create_blob(args){
   keepRequired("tool.CREATE.arguments",args);let value;
   try{value=await tools.mcp__codex_apps__github_create_blob(detached(args));}
   catch(e){keep("tool.CREATE.throw",{original_thrown_value:e});throw e;}
   keepRequired("tool.CREATE.return",value);return value;
  }
 },
 load:key=>callState("load",[key]),
 store:(key,value)=>{const r=callState("store",[key,value]);need(r===undefined,"synchronous state.store must return undefined");return r;},
 capture_source:value=>{
  keepRequired("loader.complete_source_capture",value);
  if(typeof state.capture_source==="function"){let result;try{result=state.capture_source(detached(value));}catch(e){keep("source_callback.throw",{original_thrown_value:e});throw e;}keepRequired("source_callback.return",result);need(result===undefined,"synchronous source callback");}
 }
};
async function runRetained(loader,request,readRaw,validate){
 need(!used,"one invocation object permits exactly one call");used=true;
 try{
  keepRequired("invocation.request",request);if(validate)validate();
  need(typeof loader==="function"&&typeof readRaw==="function","retained loader and complete source reader");
  loaderCalls++;returnValue=await loader(request,readRaw,environment);returned=true;keep("loader.original_return",returnValue);
 }catch(e){throwValue=e;threw=true;keep("loader.original_throw",{original_thrown_value:e});}
 finally{
  try{if(typeof loader.get_last_execution_capture==="function"){keepRequired("loader.get_last_execution_capture",loader.get_last_execution_capture());receiverSnapshotStatus="CAPTURED";}else{keepRequired("loader.get_last_execution_capture.absent",{loader_calls:loaderCalls,receiver_handle_installed:false});receiverSnapshotStatus="NOT_INSTALLED";}}
  catch(e){receiverSnapshotStatus="FAILED";keep("loader.snapshot.throw",{original_thrown_value:e});}
  terminal={schema:"heptatorch.public.tensor3908.root-invocation-terminal.v1",status:threw?"ORIGINAL_THROW_CAPTURED":returned?"ORIGINAL_RETURN_CAPTURED":"NO_ORIGINAL_RETURN_OR_THROW",loader_calls:loaderCalls,receiver_snapshot_status:receiverSnapshotStatus,original_return_present:returned,original_throw_present:threw,complete_events:events.length,capture_failures:events.filter(r=>r.capture_failed).length,all_captures_local_before_subsequent_persistence:true,actual_source_or_numeric_qualification_added:false};
 }
 if(threw)throw throwValue;return returnValue;
}
function snapshot(){return{schema:"heptatorch.public.tensor3908.root-invocation-capture.v1",status:terminal?"TERMINAL_LOCAL_CAPTURE":"NOT_INVOKED_OR_IN_PROGRESS",terminal:terminal?detached(terminal):null,complete_events:events.map(r=>{const o={...r};delete o.original_capture_error;return detached(o);}),original_return_present:returned,original_return_value:returnValue,original_throw_present:threw,original_throw_value:throwValue,original_capture_fallback_ordinals:events.filter(r=>r.capture_failed).map(r=>r.ordinal),raw_fallbacks_retained_by_original_accessor:true,remote_persistence_performed_by_this_capture_wrapper:false};}
return Object.freeze({environment,runRetained,snapshot,original,portable});
}
function createTensor3908Saved188RootInvocation(configuration,readCachedRaw,environment){
"use strict";
const expectedSourcePublication="3157985e034f4b3842c96e74ae6d5982974bd2e3";
const fixedLoader={blob_sha:"c83ff950981e984c5a6daa19aec547ec27f3dac3",bytes:13589,sha256:"5e3942bc4d49d19b0c8a646164687acfa7c5041b9bf774a500fd7dafec07b5ae"};
const fixedCapture={blob_sha:"96dda126a1569da8495961823a110ebd08252154",bytes:6297,sha256:"1f203ebc9e785cbb0df51a0d026e46a49d9a7135f78e8cce84a48fa76c129355"};
const fixedIdentity={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"};
function need(v,s){if(!v)throw Error("Tensor3908 Root invocation: "+s);}
function eq(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a),bk=Object.keys(b);return ak.length===bk.length&&ak.every(k=>Object.hasOwn(b,k)&&eq(a[k],b[k]));}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"whole immutable text identity");return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
need(configuration&&configuration.schema==="heptatorch.public.tensor3908.saved188-root-invocation-source.v1"&&configuration.source_publication===expectedSourcePublication,"exact published SOURCE-only configuration");
need(eq(configuration.loader,fixedLoader)&&eq(configuration.capture_codec,fixedCapture)&&typeof readCachedRaw==="function","fixed corrected loader and complete capture dependency");
const hostPins=configuration.complete_host_source_pins;
need(hostPins&&eq(hostPins.loader,fixedLoader)&&eq(hostPins.identity,fixedIdentity)&&Object.keys(hostPins).length===35,"all35 exact original host source roles");
const rawBySHA=new Map(),roles={};
for(const [role,p]of Object.entries(hostPins)){pin(p);const raw=readCachedRaw({...p});need(typeof raw==="string","synchronous complete source cache "+role);roles[role]=raw;rawBySHA.set(p.blob_sha,raw);}
const captureRaw=readCachedRaw({...fixedCapture});need(typeof captureRaw==="string","complete fixed capture codec cache");
const U=new Function(roles.identity)(),UTF8=new Function(roles.utf8+";return createStrictUtf8();")(),publisher=new Function(roles.git_publisher+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>undefined,()=>undefined),git=publisher.gitBlobSha,parseJSON=new Function(roles.lossless_json)();
function exact(raw,p,label){need(typeof raw==="string"&&eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&git(raw)===p.blob_sha,"complete source or authorization bytes "+label);return raw;}
for(const [role,p]of Object.entries(hostPins))exact(roles[role],p,role);exact(captureRaw,fixedCapture,"capture codec");
const loaderRaw=roles.loader,begin=loaderRaw.indexOf("const inputs=")+13,end=loaderRaw.indexOf(";\nconst U=",begin);
need(begin>=13&&end>begin,"original loader literal fixed input boundary");
const embedded=parseJSON(loaderRaw.slice(begin,end)).value;
need(eq({...embedded,loader:fixedLoader},hostPins),"complete exact original loader35 roles, no input substitution");
const loader=new Function("return ("+loaderRaw+");")();
need(loader.name==="loadTensor3908Saved188OriginalFiles"&&loader.toString()+"\n"===loaderRaw&&!Object.hasOwn(loader,"get_last_execution_capture"),"same corrected fresh retained function object");
const profile=parseJSON(roles.profile).value,plan=parseJSON(roles.expected_plan).value;
need(eq(profile.fixed_original_ZIP,plan.whole_ZIP)&&plan.whole_ZIP.bytes===4757234&&plan.whole_ZIP.sha256==="4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7","unchanged fixed whole ZIP identity, metadata only");
need(environment&&environment.tools&&typeof environment.load==="function"&&typeof environment.store==="function","Root-owned tools and state");
const codec=new Function(captureRaw+";return createDptrMetadataCaptureCodec;")()(U,parseJSON),capture=createTensor3908Saved188InvocationCapture(codec,environment.tools,environment),capturedTools=capture.environment.tools;
let admitted=false,firstReads=0,activeExpected=null;
capture.environment.tools={
 async mcp__codex_apps__github_fetch_blob(args){
  need(admitted&&args?.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&/^[0-9a-f]{40}$/.test(args?.blob_sha),"only admitted immutable Git blob GET");
  if(firstReads<2){const row=activeExpected[firstReads];need(args.blob_sha===row.pin.blob_sha,"GO then START must be first two actual Git reads");const response=await capturedTools.mcp__codex_apps__github_fetch_blob(args);const shape=response?.structuredContent?.structuredContent??response?.structuredContent;exact(shape?.content,row.pin,row.role);need(shape.content===row.raw,"actual whole readback equals Root-provided complete "+row.role);firstReads++;return response;}
  return capturedTools.mcp__codex_apps__github_fetch_blob(args);
 },
 async mcp__codex_apps__github_create_blob(args){need(admitted&&firstReads===2&&args?.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.encoding==="utf-8"&&typeof args.content==="string","CREATE only after both complete authorization readbacks");return capturedTools.mcp__codex_apps__github_create_blob(args);}
};
function validate(bundle){
 need(bundle&&bundle.source_publication===expectedSourcePublication&&bundle.request,"exact source publication and explicit Root request");const r=bundle.request;
 need(eq(Object.keys(r).sort(),["mode","execution_id","root_go","start","root_go_publication"].sort()),"all and only original request fields");
 need(r.mode==="receive-fixed188-original-members-once"&&typeof r.execution_id==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/.test(r.execution_id)&&/^[0-9a-f]{40}$/.test(r.root_go_publication),"original one-call mode/execution/publication");
 const goPin=pin(r.root_go),startPin=pin(r.start),goRaw=exact(bundle.complete_root_go_raw,goPin,"Root GO"),startRaw=exact(bundle.complete_start_raw,startPin,"START");
 const go=parseJSON(goRaw).value,start=parseJSON(startRaw).value;
 const expectedGo={schema:"heptatorch.public.tensor3908.saved188-byte-root-go.v1",status:"ROOT_GO_SAVED_ZIP_MEMBER_BYTES_ONLY",execution_id:r.execution_id,fixed_profile:hostPins.profile,complete_plan:hostPins.expected_plan,complete_host_source_pins:hostPins,fixed_saved_publications:profile.fixed_publications,complete_saved_join:profile.required_inputs["saved/join_result"],original_ZIP:plan.whole_ZIP,single_call_only:true,decode_nested_archives:false,execute_archived_code:false,public_tensor_qualified:false};
 const expectedStart={schema:"heptatorch.public.tensor3908.saved188-byte-start.v1",status:"START",execution_id:r.execution_id,root_go:goPin,root_go_publication:r.root_go_publication,fixed_profile:hostPins.profile,complete_plan:hostPins.expected_plan,complete_host_source_pins:hostPins,mode:r.mode,single_call_only:true};
 need(eq(go,expectedGo)&&eq(start,expectedStart),"every original GO/START field, role, pin and refusal exactly bound");
 activeExpected=[{role:"Root GO",pin:goPin,raw:goRaw},{role:"START",pin:startPin,raw:startRaw}];admitted=true;
}
function sourceRead(p){const q=pin(p),raw=rawBySHA.get(q.blob_sha);need(typeof raw==="string"&&Object.values(hostPins).some(row=>eq(row,q)),"source cache cannot supply actual ZIP part bodies");return exact(raw,q,"loader source cache");}
async function invoke(bundle){return capture.runRetained(loader,bundle?.request,sourceRead,()=>validate(bundle));}
return Object.freeze({invoke,snapshot:capture.snapshot,portable:capture.portable,original_capture_fallback:capture.original,retained_loader:loader,source_summary:Object.freeze({source_publication:expectedSourcePublication,loader:fixedLoader,complete_source_roles:35,capture_codec:fixedCapture,original_ZIP_parts_read:0,actual_loader_calls:0,actual_GO_created:false,actual_START_created:false})});
}
