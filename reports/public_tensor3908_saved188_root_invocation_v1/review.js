async function reviewTensor3908Saved188RootInvocation(input,readRaw){
"use strict";
const checks=[],reads=[],cache=new Map(),controls=[];
function check(v,label){if(!v)throw Error("Tensor188 invoker SOURCE review: "+label);checks.push(label);}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const uRaw=await readRaw(input.identity),U=new Function(uRaw)();
const utfRaw=await readRaw(input.utf8),UTF8=new Function(utfRaw+";return createStrictUtf8();")();
const gRaw=await readRaw(input.git_identity),G=new Function("return ("+gRaw+");")()(UTF8);
async function get(pin,role){if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readRaw(pin);check(typeof raw==="string","complete raw "+role);check(equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole bytes/SHA "+role);check(G.gitBlob(UTF8.encode(raw))===pin.blob_sha,"whole Git identity "+role);cache.set(pin.blob_sha,raw);reads.push({role,...pin});return raw;}
await get(input.identity,"identity");await get(input.utf8,"utf8");await get(input.git_identity,"Git");
const program=await get(input.program,"new invoker"),configurationRaw=await get(input.configuration,"fixed source input"),configuration=JSON.parse(configurationRaw);
for(const [role,p]of Object.entries(configuration.complete_host_source_pins))await get(p,"unchanged original/"+role);
const captureRaw=await get(configuration.capture_codec,"existing capture codec");
const parseJSON=new Function(cache.get(configuration.complete_host_source_pins.lossless_json.blob_sha))(),C=new Function(captureRaw+";return createDptrMetadataCaptureCodec;")()(U,parseJSON);
const pair=new Function(program+";return {main:createTensor3908Saved188RootInvocation,capture:createTensor3908Saved188InvocationCapture};")();
check(configuration.source_publication==="3157985e034f4b3842c96e74ae6d5982974bd2e3","real saved188 SOURCE publication");
check(configuration.Root_GO===null&&configuration.Root_START===null&&configuration.actual_invocation===null,"SOURCE leaves actual authorization null");
const loaderRaw=cache.get(configuration.loader.blob_sha),receiveRaw=cache.get(configuration.complete_host_source_pins.saved188_receive.blob_sha),ioRaw=cache.get(configuration.complete_host_source_pins.immutable_io.blob_sha);
check(configuration.loader.blob_sha==="c83ff950981e984c5a6daa19aec547ec27f3dac3"&&configuration.complete_host_source_pins.saved188_receive.blob_sha==="76f81c3ac092987053c97bab9104e782a4e1d55e","final capture-corrected original two sources");
check(Object.keys(configuration.complete_host_source_pins).length===35,"34 original loader inputs plus unchanged loader");
check(loaderRaw.includes('Object.defineProperty(loadTensor3908Saved188OriginalFiles,"get_last_execution_capture",{value:receiver.snapshot})'),"original retained function capture accessor exact");
check(program.includes('const loader=new Function("return ("+loaderRaw+");")();')&&program.includes("retained_loader:loader"),"one exact loader function object retained");
check(program.includes('await capturedTools.mcp__codex_apps__github_fetch_blob(args);const shape='),"complete actual return captured before authorization response inspection");
check(program.includes('firstReads===2')&&program.includes('"GO then START must be first two actual Git reads"'),"two complete authorization reads precede any CREATE");
check(program.includes('if(threw)throw throwValue;return returnValue;'),"separate thrown-presence flag preserves undefined and null");
check(program.includes('originals.push(value);')&&program.indexOf('originals.push(value);')<program.indexOf('row.complete_value=portable(value);'),"local full raw fallback precedes portable conversion");
check(program.includes('state[name](...args.map(v=>detached(v)))'),"external state callback receives independent copy");
check(program.includes('keepRequired("tool.GET.return",value);return value;')&&program.includes('keepRequired("tool.CREATE.return",value);return value;'),"all tool outputs captured before delivery");
check(program.includes('keep("tool.GET.throw",{original_thrown_value:e});throw e;')&&program.includes('keep("tool.CREATE.throw",{original_thrown_value:e});throw e;'),"all raw tool throws preserved and rethrown exactly");
check(ioRaw.includes("UNKNOWN_CREATE_STOP")&&ioRaw.includes('throw e;'),"original IO unknown outcome stop remains complete unchanged source");
const originalGo=receiveRaw.slice(receiveRaw.indexOf("const expectedGo=")+17,receiveRaw.indexOf(";\n  const expectedStart="));
const originalStart=receiveRaw.slice(receiveRaw.indexOf("const expectedStart=")+20,receiveRaw.indexOf(";\n  need(eq(go,expectedGo)"));
const newGo=program.slice(program.indexOf("const expectedGo=")+17,program.indexOf(";\n const expectedStart="));
const newStart=program.slice(program.indexOf("const expectedStart=")+20,program.indexOf(";\n need(eq(go,expectedGo)"));
const fakePin={blob_sha:"NON_NATIVE_ONLY",bytes:3,sha256:"NON_NATIVE_ONLY"},request={execution_id:"NON_NATIVE",root_go:fakePin,root_go_publication:"NON_NATIVE"},B={profilePin:fakePin},d={planPin:fakePin},host={profile:fakePin,expected_plan:fakePin},profile={fixed_publications:{fixture:"NON_NATIVE"},required_inputs:{"saved/join_result":fakePin}},plan={whole_ZIP:{bytes:1,sha256:"NON_NATIVE"}};
const oldGo=new Function("request","B","d","hostSourcePins","p","plan","return ("+originalGo+");")(request,B,d,host,profile,plan);
const oldStart=new Function("request","B","d","hostSourcePins","pin","return ("+originalStart+");")(request,B,d,host,x=>x);
const r={...request,mode:"receive-fixed188-original-members-once"};
const generatedGo=new Function("r","hostPins","profile","plan","return ("+newGo+");")(r,host,profile,plan);
const generatedStart=new Function("r","hostPins","goPin","return ("+newStart+");")(r,host,fakePin);
check(equal(oldGo,generatedGo),"every original GO field and nested role exactly equal on explicit NON_NATIVE symbols");
check(equal(oldStart,generatedStart),"every original START field and nested role exactly equal on explicit NON_NATIVE symbols");
let realToolCalls=0,realStateCalls=0,sourceCacheReads=0;
const deny={tools:{mcp__codex_apps__github_fetch_blob:async()=>{realToolCalls++;throw Error("NO ACTUAL");},mcp__codex_apps__github_create_blob:async()=>{realToolCalls++;throw Error("NO ACTUAL");}},load:()=>{realStateCalls++;return undefined;},store:()=>{realStateCalls++;}};
const root=pair.main(configuration,p=>{sourceCacheReads++;return cache.get(p.blob_sha);},deny);
check(root.retained_loader.toString()+"\n"===loaderRaw,"constructor retains entire corrected loader bytes");
check(realToolCalls===0&&realStateCalls===0&&root.snapshot().complete_events.length===0&&sourceCacheReads===36,"construction is cached SOURCE only, no actual state/tool/loader");
let refused=false;try{await root.invoke({source_publication:configuration.source_publication,request:null});}catch(e){refused=true;}
const refusedCapture=root.snapshot();check(refused&&refusedCapture.terminal.loader_calls===0&&realToolCalls===0&&realStateCalls===0,"missing real GO/START refuses before original loader or IO");
controls.push({label:"NON_NATIVE_missing_authorization",status:"PASS_EXPECTED_REFUSAL",loader_calls:0,actual_tools:0});
function fixedError(message){const e=new Error(message);e.stack=message+"_FIXED_STACK";return e;}
async function small(label,body,options={}){
 let fakeGET=0,fakeCREATE=0,fakeStore=0;
 const primary=Object.hasOwn(options,"primary")?options.primary:fixedError("NON_NATIVE_PRIMARY_"+label),secondary=Object.hasOwn(options,"secondary")?options.secondary:fixedError("NON_NATIVE_SECONDARY_"+label);
 const state={load:()=>undefined,store:(k,v)=>{fakeStore++;if(options.mutateStore){v.changed="ONLY_EXTERNAL_COPY";return;}if(options.storeThrows)throw secondary;},capture_source:options.sourceCallback};
 const tools={mcp__codex_apps__github_fetch_blob:async args=>{fakeGET++;if(options.getThrows)throw primary;return options.response??{structuredContent:{content:'{"n":1797685553986579978}',metadata:{marker:"NON_NATIVE"}}};},mcp__codex_apps__github_create_blob:async args=>{fakeCREATE++;if(options.createThrows)throw primary;return{structuredContent:{sha:"NON_NATIVE"}};}};
 const h=pair.capture(C,tools,state);let snapshotCalls=0;
 async function fakeLoader(q,read,env){Object.defineProperty(fakeLoader,"get_last_execution_capture",{value:()=>{snapshotCalls++;if(options.snapshotThrows)throw secondary;return{schema:"NON_NATIVE_RECEIVER_SNAPSHOT",original_primary_present:options.throwBody===true,original_primary_value:primary,complete_secondary_values:options.storeThrows?[secondary]:[]};}});return body(env,primary,secondary);}
 let returnedValue,caughtValue,didThrow=false;
 try{returnedValue=await h.runRetained(fakeLoader,{NON_NATIVE:true},()=>{throw Error("NO SOURCE OR PAYLOAD");});}catch(e){didThrow=true;caughtValue=e;}
 const snap=h.snapshot();
 check(snapshotCalls===1,label+" same retained function snapshot called once");
 check(snap.terminal.loader_calls===1,label+" exactly one fake loader call");
 check(snap.terminal.original_throw_present===didThrow,label+" explicit throw presence");
 check(snap.terminal.capture_failures===0,label+" every complete value packed");
 if(didThrow)check(caughtValue===primary&&snap.original_throw_value===primary,label+" exact original throw identity");
 else check(returnedValue===snap.original_return_value,label+" exact original return identity");
 if(options.snapshotThrows)check(snap.terminal.receiver_snapshot_status==="FAILED"&&snap.complete_events.some(e=>e.kind==="loader.snapshot.throw"),label+" secondary snapshot failure retained");
 else check(snap.terminal.receiver_snapshot_status==="CAPTURED",label+" complete receiver snapshot retained");
 let duplicate=false;try{await h.runRetained(fakeLoader,{NON_NATIVE:true},()=>undefined);}catch(e){duplicate=e.message==="Tensor3908 invocation capture: one invocation object permits exactly one call";}
 check(duplicate&&snap.terminal.loader_calls===1,label+" second invocation refused");
 const packed=h.portable(snap);check(packed.complete_value&&packed.raw_JSON_strings_unchanged,label+" complete invocation portable capture");
 controls.push({label,status:"PASS_NON_NATIVE_ONLY",fake_GET_calls:fakeGET,fake_CREATE_calls:fakeCREATE,fake_state_store_calls:fakeStore,complete_capture:packed});
 return{h,snap,returnedValue,caughtValue};
}
await small("return_undefined",async()=>undefined);
await small("return_null",async()=>null);
await small("throw_null",async(e,p)=>{throw p;},{primary:null,throwBody:true});
await small("throw_undefined",async(e,p)=>{throw p;},{primary:undefined,throwBody:true});
await small("GET_primary_secondary_state",async(e,p)=>{try{await e.tools.mcp__codex_apps__github_fetch_blob({NON_NATIVE:true});}catch(x){try{e.store("NON_NATIVE",{full:"pending state"});}catch(z){}throw x;}},{getThrows:true,storeThrows:true,throwBody:true});
await small("CREATE_undefined_state_null",async(e,p)=>{try{await e.tools.mcp__codex_apps__github_create_blob({NON_NATIVE:true,content:"abc"});}catch(x){try{e.store("NON_NATIVE",{full:"pending create"});}catch(z){}throw x;}},{primary:undefined,secondary:null,createThrows:true,storeThrows:true,throwBody:true});
await small("snapshot_secondary",async(e,p)=>{throw p;},{snapshotThrows:true,throwBody:true,secondary:null});
const independent=await small("independent_callback_copy",async(e)=>{const q={full:{value:"unchanged"}};e.store("NON_NATIVE",q);e.capture_source(q);check(!Object.hasOwn(q,"changed")&&q.full.value==="unchanged","external store/source mutation cannot alter original");return q;},{mutateStore:true,sourceCallback:x=>{x.full.value="EXTERNAL_ONLY";}});
const value={empty:new Uint8Array(0),binary:new Uint8Array([0,1,2,255]),big:1797685553986579978n,missing:undefined,raw:'{"physical":1797685553986579978}',negative_zero:-0,fraction:1.25};value.self=value;
const typed=await small("typed_binary_number_cycle",async()=>value);
const event=typed.snap.complete_events.find(e=>e.kind==="loader.original_return").complete_value;
const recovered=C.unpack(event.complete_value);
check(recovered.empty instanceof Uint8Array&&recovered.empty.length===0&&equal([...recovered.binary],[0,1,2,255]),"complete binary0/4 capture reversible");
check(recovered.big===1797685553986579978n&&Object.hasOwn(recovered,"missing")&&recovered.missing===undefined&&recovered.raw===value.raw,"bigint/undefined/original unsafe numeric text preserved");
check(event.complete_reference_paths.some(r=>equal(r.path,["self"])&&equal(r.target,[])),"cyclic original complete reference mapping");
check(event.complete_numeric_bit_paths.some(r=>r.bits==="8000000000000000")&&event.complete_numeric_bit_paths.some(r=>r.bits==="3ff4000000000000"),"negative zero and original finite Number exact bits");
const response={structuredContent:{content:'{"exact":1797685553986579978}',extra:{all:"NON_NATIVE_RESPONSE"}}};
const rcv=await small("malformed_return_retained_before_rejection",async(e,p)=>{await e.tools.mcp__codex_apps__github_fetch_blob({NON_NATIVE:true});throw p;},{throwBody:true,response});
const full=rcv.snap.complete_events.find(e=>e.kind==="tool.GET.return").complete_value;
check(equal(C.unpack(full.complete_value),response),"complete unparsed fake tool return preserved before later rejection");
check(realToolCalls===0&&realStateCalls===0,"no actual tool/state or original receiver called by all SOURCE controls");
return{schema:"heptatorch.public.tensor3908.root-invocation-source-review.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_CAPTURE_ONLY",source_publication:configuration.source_publication,complete_program:input.program,complete_configuration:input.configuration,counts:{checks:checks.length,NON_NATIVE_cases:controls.length,complete_source_blobs:reads.length,source_cache_reads_in_constructor:sourceCacheReads},complete_checks:checks,complete_reads:reads,complete_NON_NATIVE_controls:controls,original_host_loader_invocations:0,original_GO_or_START_created:false,original_ZIP_payload_reads:0,codec_calls:0,actual_tool_calls:0,actual_receiver_or_native_or_Torch_executed:false,qualification:"SOURCE_ONLY_AWAIT_ROOT_ACTUAL"};
}
