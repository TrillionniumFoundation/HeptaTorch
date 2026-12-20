async function loadMain3908Fixed1071Host(input,io,options){
"use strict";
function need(v,s){if(!v)throw Error("fixed1071 complete host loader: "+s);}
need(input&&input.schema==="heptatorch.main3908.fixed1071.host-loader-input.v1","fixed complete loader input");
const profileRaw=await io.read(input.complete_profile),profile=JSON.parse(profileRaw),pins=profile.complete_sources;
const identityRaw=await io.read(pins.identity),U=new Function(identityRaw)();
function verify(raw,pin,label){const x=U.identity(raw);need(typeof raw==="string"&&x.bytes===pin.bytes&&x.sha256===pin.sha256,"entire fixed input "+label);}
verify(identityRaw,pins.identity,"identity");verify(profileRaw,input.complete_profile,"profile");
const names=["identity","utf8","codec","strict12","json","streamsha","plan_admission","original_publisher","bounded_publication","window","executor","collection_join"];
need(JSON.stringify(Object.keys(pins).sort())===JSON.stringify(names.slice().sort()),"all twelve exact original and current host sources");
const raw={identity:identityRaw},reads=await Promise.allSettled(names.filter(n=>n!=="identity").map(async n=>({name:n,text:await io.read(pins[n])})));
for(const r of reads){if(r.status!=="fulfilled")throw r.reason;verify(r.value.text,pins[r.value.name],r.value.name);raw[r.value.name]=r.value.text;}
const UTF8=new Function(raw.utf8+";return createStrictUtf8();")(),parseJSON=new Function(raw.json)(),codec=new Function(raw.codec)(),streamSHA=new Function(raw.streamsha+";return createStreamingSHA256();")();
const original=new Function(raw.original_publisher+";return createMain3908MetadataPublisher;")()(U,UTF8,io.tools||{},io.load||(()=>null),io.store||(()=>{throw Error("actual state store absent");}));
for(const n of names)need(original.gitBlobSha(raw[n])===pins[n].blob_sha,"entire fixed Git blob identity "+n);
need(original.gitBlobSha(profileRaw)===input.complete_profile.blob_sha,"entire fixed host profile Git blob");
const Plan=new Function(raw.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON);
const metaMapRaw=await io.read(profile.complete_plan_input_map);verify(metaMapRaw,profile.complete_plan_input_map,"complete plan input map");
const metaMap=JSON.parse(metaMapRaw),metadata={complete_raw:{},complete_identities:{}};
const metas=await Promise.allSettled(Object.entries(metaMap.complete_originals).map(async([name,pin])=>({name,pin,text:await io.read(pin)})));
for(const r of metas){
 if(r.status!=="fulfilled")throw r.reason;const a=r.value;verify(a.text,a.pin,a.name);need(original.gitBlobSha(a.text)===a.pin.blob_sha,"entire complete metadata Git blob "+a.name);
 metadata.complete_raw[a.name]=a.text;metadata.complete_identities[a.name]={bytes:a.pin.bytes,sha256:a.pin.sha256};
}
const token=Plan.admit(metadata);metadata.complete_raw=null;
const transport=new Function(raw.strict12+";return createShort32FailureReceiver;")()(U.identity,codec,parseJSON,streamSHA);
const Window=new Function(raw.window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,codec,transport,Plan,streamSHA);
const actual=!!(options&&options.execute_actual_window_bytes===true),collection=!!(options&&options.join_complete_saved_collection===true);
need(!(actual&&collection),"one explicit operation per invocation");
if(actual||collection)need(io.tools&&typeof io.load==="function"&&typeof io.store==="function","actual immutable IO and durable state callbacks required");
const publication=actual||collection?new Function(raw.bounded_publication+";return createMain3908Fixed1071BoundedPublication;")()(U,UTF8,io.tools,io.load,io.store,original):{read:async()=>{throw Error("pending host must not read actual window or raw bytes");},publish:async()=>{throw Error("pending host must not publish actual bytes");},snapshot:()=>[]};
const Executor=new Function(raw.executor+";return createMain3908Fixed1071ActualExecutor;")()(U,parseJSON,Plan,Window,publication,io.load||(()=>null),io.store||(()=>{throw Error("pending host must not store");}));
let result;
if(collection){
 const Join=new Function(raw.collection_join+";return createMain3908Fixed1071CollectionJoin;")()(U,parseJSON,Plan,publication);
 result=await Join.join(token,input.complete_window_terminal_pins);
}else{
 need(input.window_input&&input.window_input.complete_host_profile&&Plan.equal(input.window_input.complete_host_profile,input.complete_profile),"entire window input host source profile");
 result=await Executor.runWindow(token,input.window_input,options);
}
return{schema:"heptatorch.main3908.fixed1071.complete-host-execution.v1",complete_profile:input.complete_profile,complete_source_identities:pins,complete_plan_input_map:profile.complete_plan_input_map,complete_plan_admission:token.proof,operation:collection?"join-complete-saved-collection":actual?"receive-exact-original-window":"pending-no-window-read",complete_result:result,originalZIP_read:false,native_or_Torch_executed:false,numerical_semantics_executed:false};
}
