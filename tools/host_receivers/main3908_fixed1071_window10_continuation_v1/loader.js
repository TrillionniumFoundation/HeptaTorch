async function prepareMain3908Window10BoundedContinuation(input,io){
"use strict";
function need(v,m){if(!v)throw Error("W10 continuation source preparation: "+m);}
need(input&&input.schema==="heptatorch.main3908.window10.bounded-continuation-input.v1"&&input.namespace==="main3908-fixed1071:window10-bounded-continuation-v1","fixed independent input and namespace");
need(io&&typeof io.readBlobRaw==="function","explicit immutable SOURCE reader");
const boot={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},rows=[],cache=new Map();
const first=await io.readBlobRaw(boot),U=new Function(first)();
need(typeof first==="string"&&U.identity(first).bytes===boot.bytes&&U.identity(first).sha256===boot.sha256,"entire fixed bootstrap identity source");
cache.set(boot.blob_sha,first);
let git=null;
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=16777216&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole bounded SOURCE pin "+label);
 const reused=cache.has(pin.blob_sha),raw=reused?cache.get(pin.blob_sha):await io.readBlobRaw(pin),a=U.identity(raw);
 need(typeof raw==="string"&&a.bytes===pin.bytes&&a.sha256===pin.sha256,"whole SOURCE raw identity "+label);
 if(git)need(git(raw)===pin.blob_sha,"whole SOURCE Git identity "+label);
 cache.set(pin.blob_sha,raw);rows.push({role:label,pin,complete_identity:a,source_cache_reused:reused});return raw;
}
const profileRaw=await get(input.complete_profile,"profile"),profile=JSON.parse(profileRaw);
need(profile.schema==="heptatorch.main3908.window10.bounded-continuation-profile.v1","fixed new profile");
const originalNames=["identity","utf8","codec","strict12","json","streamsha","plan_admission","original_publisher","bounded_publication","window","executor","collection_join"];
need(JSON.stringify(Object.keys(profile.original_sources).sort())===JSON.stringify(originalNames.slice().sort()),"complete original twelve source pins");
const original={};for(const name of originalNames)original[name]=await get(profile.original_sources[name],"original/"+name);
const UTF8=new Function(original.utf8+";return createStrictUtf8();")(),parseJSON=new Function(original.json)();
const programNames=["git","durable_io","context","derive","window","saved_verifier","saved_sources","executor"];
need(JSON.stringify(Object.keys(profile.programs).sort())===JSON.stringify(programNames.slice().sort()),"exact independent continuation program population");
const programs={};for(const name of programNames)programs[name]=await get(profile.programs[name],"new/"+name);
const G=new Function("return ("+programs.git+");")()(UTF8);git=raw=>G.gitBlob(UTF8.encode(raw));
for(const row of rows)need(git(cache.get(row.pin.blob_sha))===row.pin.blob_sha,"entire complete SOURCE Git identity "+row.role);
const fixed={};for(const [name,p]of Object.entries(profile.fixed))fixed[name]=await get(p,"fixed/"+name);
const Plan=new Function(original.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON);
const context=new Function(programs.context+";return admitMain3908Window10ContinuationContext;")()({profile,raw:fixed},U,parseJSON,Plan.equal);
const derivation=new Function(programs.derive+";return deriveMain3908Window10ContinuationSources;")()({complete_original_window:original.window,complete_original_strict12:original.strict12},U.identity);
need(derivation.complete_window===programs.window&&derivation.complete_saved_verifier===programs.saved_verifier&&derivation.whole_window_reverse===true&&derivation.whole_saved_verifier_body_reverse===true,"full original Window/strict-source reversible derivation");
need(profile.programs.durable_io.blob_sha==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6"&&profile.programs.durable_io.bytes===8413&&profile.programs.durable_io.sha256==="60f00821820a3096ace858b6a13b0e9129edb4a353ab670d68baebab30b2020e","unchanged reviewed null-safe unknown-create-stop IO");
const result={schema:"heptatorch.main3908.window10.bounded-continuation-source-preparation.v1",status:"HOLD_ROOT_REVIEWED_NEW_GO_AND_DURABLE_START_REQUIRED",complete_profile:input.complete_profile,complete_source_reads:rows,complete_context_admission:context,complete_original_window_derivation_identity:U.identity(JSON.stringify(derivation)+"\n"),complete_current_window:profile.programs.window,complete_current_saved_verifier:profile.programs.saved_verifier,complete_original_CollectionJoin:profile.original_sources.collection_join,original_executor_invoked:false,original_loader_invoked:false,old_execution_status:"UNKNOWN",current_actual_log_or_part_reads:0,current_original_stream_decodes:0,actual_START_created:false,Git_mutations:0,refs_written:false};
const runtime={U,UTF8,parseJSON,git,Plan,profile,profile_pin:input.complete_profile,context,original,programs,complete_source_reads:rows,source_get:get,release_source_cache:()=>cache.clear()};
return{result,runtime};
}
function deriveMain3908Window10ContinuationAuthorization(prepared,input,sourcePublication){
"use strict";
const C=prepared.runtime,noop=()=>{throw Error("SOURCE authorization derivation cannot perform IO");},IO={read:noop,publish:noop,capture:noop,claim:noop,audit:()=>({}),capturedState:()=>({})};
const Executor=new Function(C.programs.executor+";return createMain3908Window10BoundedExecutor;")()(C,IO);
Executor.requirements(input);
const GO=Executor.goValue(input,sourcePublication),goRaw=JSON.stringify(GO,null,2)+"\n",goPin={blob_sha:C.git(goRaw),...C.U.identity(goRaw)};
const START=Executor.startValue({...input,complete_GO:goPin}),startRaw=JSON.stringify(START,null,2)+"\n",startPin={blob_sha:C.git(startRaw),...C.U.identity(startRaw)};
return{schema:"heptatorch.main3908.window10.continuation-authorization-documents.v1",status:"SOURCE_DOCUMENTS_ONLY_NOT_PUBLISHED_OR_EXECUTED",complete_GO:{raw:goRaw,pin:goPin},complete_START:{raw:startRaw,pin:startPin},actual_input:{...input,complete_GO:goPin,execution_start:startPin},Git_mutations:0,actual_START_published:false,original_stream_decodes:0};
}
async function loadMain3908Window10BoundedContinuation(input,io,options){
"use strict";
const prepared=await prepareMain3908Window10BoundedContinuation(input,io),C=prepared.runtime;
if(!options||options.execute_actual_continuation!==true)return prepared.result;
if(!io.tools||!io.state||typeof io.state.get!=="function"||typeof io.state.set!=="function")throw Error("actual continuation requires explicit Git tools and synchronous state");
const localState=new Map(),state={get:key=>io.state.get(key),set:(key,value)=>{localState.set(key,value);return io.state.set(key,value);}};
const base=new Function(C.programs.durable_io+";return createMain3908CompleteGlobalGithubIO;")()(C.U,C.git,io.tools,state,input.namespace);
const IO={...base,capturedState:()=>Object.fromEntries(localState)};
const metadata={complete_raw:{},complete_identities:{}};
for(const [name,pin]of Object.entries(C.context.plan_inputs)){const raw=await C.source_get(pin,"original-plan/"+name);metadata.complete_raw[name]=raw;metadata.complete_identities[name]={bytes:pin.bytes,sha256:pin.sha256};}
const token=C.Plan.admit(metadata);metadata.complete_raw=null;C.release_source_cache();
const codec=new Function(C.original.codec)(),streamSHA=new Function(C.original.streamsha+";return createStreamingSHA256();")();
const transport=new Function(C.original.strict12+";return createShort32FailureReceiver;")()(C.U.identity,codec,C.parseJSON,streamSHA);
const verifySavedChunks=new Function(C.programs.saved_verifier+";return createMain3908Window10SavedStreamVerifier;")()(C.U.identity,codec).verifySavedChunks;
const SavedFactory=new Function(C.programs.saved_sources+";return createMain3908Window10SavedSources;")();
const WindowFactory=new Function(C.programs.window+";return createMain3908Window10ContinuationReceiver;")();
const runtime={...C,token,makeSaved:(model,publication)=>SavedFactory({U:C.U,UTF8:C.UTF8,parseJSON:C.parseJSON,codec,verifySavedChunks,eq:C.Plan.equal,git:C.git},model,publication),makeWindow:Saved=>WindowFactory(C.U,C.UTF8,C.parseJSON,codec,transport,C.Plan,streamSHA,Saved)};
const Executor=new Function(C.programs.executor+";return createMain3908Window10BoundedExecutor;")()(runtime,IO);
return await Executor.run(input,options);
}
