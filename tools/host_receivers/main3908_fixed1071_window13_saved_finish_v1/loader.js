async function prepareMain3908Window13SavedFinish(input,io){
"use strict";
const reads=[],rawPrograms={},fixedRaw={};
function need(v,m){if(!v)throw Error("W13 saved finish loader: "+m);}
function shape(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded immutable SOURCE pin");}
need(input&&input.schema==="heptatorch.main3908.window13.saved-finish-input.v1"&&typeof io.readSource==="function","explicit SOURCE reader and fixed input");
shape(input.complete_profile);
const fixedIdentity={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"};
const identityRaw=await io.readSource(fixedIdentity);need(typeof identityRaw==="string","complete identity source");
const U=new Function(identityRaw)();
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
need(same(U.identity(identityRaw),fixedIdentity),"entire identity source identity");reads.push({role:"identity",complete_pin:fixedIdentity});
const preliminary=[];
async function readSource(p,role){
 shape(p);need(p.blob_sha!=="dfd10595330f1660877b1cea2be961b7fd1d65c3"&&p.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171","no original log or old unknown receipt read");
 const raw=await io.readSource(p);need(typeof raw==="string"&&same(U.identity(raw),p),"complete SOURCE identity "+role);
 preliminary.push({role,p,raw});reads.push({role,complete_pin:p});return raw;
}
const profileRaw=await readSource(input.complete_profile,"profile");
const jsonPin={blob_sha:"851945886d191bd33ef28657c50041462abdf29b",bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"};
const jsonRaw=await readSource(jsonPin,"json"),parseJSON=new Function(jsonRaw)();
function parse(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless SOURCE JSON");return p.value;}
const profile=parse(profileRaw);
need(profile.schema==="heptatorch.main3908.window13.saved-finish-profile.v1"&&profile.source_only_until_separate_root_GO===true,"exact new SOURCE profile");
need(profile.original_sources.identity.blob_sha===fixedIdentity.blob_sha&&same(profile.original_sources.identity,fixedIdentity)&&profile.original_sources.json.blob_sha===jsonPin.blob_sha&&same(profile.original_sources.json,jsonPin),"fixed original identity and lossless JSON");
for(const[name,p]of Object.entries(profile.original_sources)){
 if(name==="identity")rawPrograms[name]=identityRaw;
 else if(name==="json")rawPrograms[name]=jsonRaw;
 else rawPrograms[name]=await readSource(p,"original-source/"+name);
}
need(Object.keys(profile.original_sources).sort().join(",")==="bounded_publication,codec,collection_join,executor,identity,json,original_publisher,plan_admission,streamsha,strict12,utf8,window","all twelve unchanged original source files");
need(Object.keys(profile.programs).sort().join(",")==="capture,context,durable_io,executor,git","all five explicit new/reused program dependencies");
for(const[name,p]of Object.entries(profile.programs))rawPrograms["new_"+name]=await readSource(p,"new-program/"+name);
const UTF8=new Function(rawPrograms.utf8+";return createStrictUtf8();")();
const G=new Function(rawPrograms.new_git+";return createReceiptGitBlobIdentity;")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
need(git(identityRaw)===fixedIdentity.blob_sha,"complete identity source Git identity");
for(const row of preliminary)need(git(row.raw)===row.p.blob_sha,"complete SOURCE Git identity "+row.role);
preliminary.length=0;
for(const[name,p]of Object.entries(profile.fixed)){fixedRaw[name]=await readSource(p,"fixed-metadata/"+name);need(git(fixedRaw[name])===p.blob_sha,"complete fixed metadata Git identity");}
preliminary.length=0;
const Plan=new Function(rawPrograms.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),equal=Plan.equal;
const Capture=new Function(rawPrograms.new_capture+";return createDptrMetadataCaptureCodec;")()(U,parseJSON);
const Context=new Function(rawPrograms.new_context+";return createMain3908Window13SavedFinishContext;")()(U,parseJSON,equal,git,Capture);
const context=Context.admit({profile,raw:fixedRaw});
for(const key of Object.keys(fixedRaw))delete fixedRaw[key];
need(profile.actual_authorization==="ROOT_REVIEWED_FIXED1071_WINDOW13_SAVED_FINISH_V1"&&equal(profile.scope,{prior_index_count:108,reused_whole_files:70,new_whole_files:21,remaining_file_ordinals:Array.from({length:21},(_,i)=>913+i),raw_part_ordinals:Array.from({length:24},(_,i)=>1120+i),outgoing_part_ordinals:[1144],stream_inflate_calls_authorized:0,old_window_calls_authorized:0,original_log_reads_authorized:0}),"complete bounded SOURCE scope");
need(profile.programs.durable_io.blob_sha==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6"&&profile.original_sources.window.blob_sha==="40c74ffcc79090a28d88455c73cb85b886363715"&&profile.original_sources.collection_join.blob_sha==="b82ced78b5193990e2da7adbb62155def6b3adfe","unchanged strict IO/finalizer/CollectionJoin sources");
need(input.namespace==="main3908-fixed1071:window13-saved-finish-v1","new independent namespace only");
need(io.state&&typeof io.state.get==="function"&&typeof io.state.set==="function"&&io.tools&&typeof io.tools.mcp__codex_apps__github_fetch_blob==="function"&&typeof io.tools.mcp__codex_apps__github_create_blob==="function","explicit two Git-only tools and synchronous state");
const owned=new Map(),stateFailures=[];
function checkKey(key){need(typeof key==="string"&&key.startsWith(input.namespace+":"),"state cannot read or change any old guard/START namespace");}
const state={
 get(key){checkKey(key);return io.state.get(key);},
 set(key,value){
  checkKey(key);const row={key,complete_value:value,stage:"LOCAL_VALUE_CAPTURED_BEFORE_EXTERNAL_STATE"};owned.set(key,row);
  let encoded;
  try{encoded=Capture.pack(value);row.complete_value_envelope=encoded;delete row.complete_value;}
  catch(error){row.stage="LOCAL_ENCODING_FAILURE";row.complete_encoding_error=error;throw error;}
  try{const result=io.state.set(key,Capture.unpack(encoded));row.stage="EXTERNAL_STATE_RETURNED";return result;}
  catch(error){row.stage="EXTERNAL_STATE_THROW";row.complete_original_throw=error;stateFailures.push(row);throw error;}
 }
};
const BaseIO=new Function(rawPrograms.new_durable_io+";return createMain3908CompleteGlobalGithubIO;")()(U,git,io.tools,state,input.namespace);
function describe(v){
 if(v===undefined)return{type:"undefined"};if(v===null)return{type:"null",value:null};
 if(typeof v!=="object")return{type:typeof v,value:typeof v==="bigint"?v.toString():v};
 const props={};for(const key of Object.getOwnPropertyNames(v)){const d=Object.getOwnPropertyDescriptor(v,key);props[key]=Object.hasOwn(d,"value")?d.value:{accessor:true};}return{type:"object",complete_own_data:props};
}
const IO=Object.freeze({...BaseIO,capturedState:()=>[...owned.values()].map(r=>({key:r.key,stage:r.stage,complete_value_envelope:r.complete_value_envelope||null,complete_unencoded_value:r.complete_value,complete_original_throw:Object.hasOwn(r,"complete_original_throw")?describe(r.complete_original_throw):null,complete_encoding_error:Object.hasOwn(r,"complete_encoding_error")?describe(r.complete_encoding_error):null})),stateFailures:()=>stateFailures.slice()});
const allCodec=new Function(rawPrograms.codec)(),codec=Object.freeze({decodeBase64:allCodec.decodeBase64});
const noTransport=Object.freeze({records(){throw Error("W13 saved finish prohibits any original stream/log reception");},decodeChunks(){throw Error("W13 saved finish prohibits all compressed stream decoding");}});
const streamSHA=new Function(rawPrograms.streamsha+";return createStreamingSHA256();")();
function makeWindow(){return new Function(rawPrograms.window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,codec,noTransport,Plan,streamSHA);}
const executor=new Function(rawPrograms.new_executor+";return createMain3908Window13SavedFinishExecutor;")()({U,UTF8,parseJSON,git,Capture,Context,Plan,equal,context,profile,profile_pin:input.complete_profile,makeWindow,complete_source_reads:reads},IO);
return Object.freeze({schema:"heptatorch.main3908.window13.saved-finish-prepared.v1",complete_profile:input.complete_profile,complete_source_reads:reads,complete_source_context:{status:context.status,checks:context.checks,complete_checks:context.complete_checks,remaining_file_ordinals:context.remaining_file_ordinals,required_raw_part_ordinals:context.required_raw_part_ordinals,original_execution_status:context.original_execution_status},requirements:executor.requirements,bare:executor.bare,goValue:executor.goValue,startValue:executor.startValue,run:executor.run,snapshot:executor.snapshot,actual_plan_admit_calls_during_preparation:0,actual_payload_reads_during_preparation:0,original_stream_calls_during_preparation:0,actual_START_created:false});
}
