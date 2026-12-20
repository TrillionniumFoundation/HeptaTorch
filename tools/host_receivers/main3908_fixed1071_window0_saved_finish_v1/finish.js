async function finishMain3908Fixed1071Window0SavedParts(input,io,options){
"use strict";
const events=[],statePrefix="FIXED1071_SAVED_WINDOW0_FINISH:";
let U,Git,Plan,Window,token,publication,metadata;
function need(v,n){if(!v)throw Error("fixed1071 saved window0 finish: "+n);}
async function read(pin,label){
 const row={ordinal:events.length,operation:"read-existing-immutable-blob",label,pin,status:"STARTED"};events.push(row);
 let response;
 try{response=await io.tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});}
 catch(error){row.status="TOOL_THREW";row.error=String(error);throw error;}
 io.store(statePrefix+"LAST_UNVALIDATED_READ",{pin,label,complete_tool_response:response});
 const raw=response.structuredContent&&response.structuredContent.content;
 if(typeof raw!=="string"){row.status="NO_COMPLETE_BODY";row.complete_tool_response=response;throw Error("entire fixed immutable readback unavailable");}
 if(U){const h=U.identity(raw);need(h.bytes===pin.bytes&&h.sha256===pin.sha256,"whole SHA/length "+label);}
 if(Git)need(Git(raw)===pin.blob_sha,"whole Git blob identity "+label);
 io.store(statePrefix+"LAST_UNVALIDATED_READ",{pin,label,complete_tool_response:null,complete_body_verified:!!U&&!!Git});
 row.status="PASS_COMPLETE_BODY";return raw;
}
const identityRaw=await read(input.identity,"identity source");U=new Function(identityRaw)();
need(U.identity(identityRaw).bytes===input.identity.bytes&&U.identity(identityRaw).sha256===input.identity.sha256,"complete identity source");
const profileRaw=await read(input.complete_host_profile,"unchanged host profile"),profile=JSON.parse(profileRaw),p=profile.complete_sources;
need(input.complete_host_profile.blob_sha==="b04e9a36f4f91561890eefa3a3048f249e172ebe","one original reviewed source profile");
const sources={identity:identityRaw};
for(const name of ["utf8","json","codec","streamsha","plan_admission","window","original_publisher","bounded_publication"]){sources[name]=await read(p[name],"unchanged source "+name);}
const UTF8=new Function(sources.utf8+";return createStrictUtf8();")(),parseJSON=new Function(sources.json)(),original=new Function(sources.original_publisher+";return createMain3908MetadataPublisher;")()(U,UTF8,io.tools,io.load,io.store);
Git=original.gitBlobSha;
for(const[name,raw]of Object.entries(sources))need(Git(raw)===p[name].blob_sha,"exact complete original source Git SHA "+name);
need(Git(profileRaw)===input.complete_host_profile.blob_sha,"entire fixed source profile Git SHA");
publication=new Function(sources.bounded_publication+";return createMain3908Fixed1071BoundedPublication;")()(U,UTF8,io.tools,io.load,io.store,original);
Plan=new Function(sources.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON);
const map=parseJSON(await read(profile.complete_plan_input_map,"complete prepared metadata map")).value,admission={complete_raw:{},complete_identities:{}};
for(const[name,pin]of Object.entries(map.complete_originals)){admission.complete_raw[name]=await read(pin,"already received metadata "+name);admission.complete_identities[name]={bytes:pin.bytes,sha256:pin.sha256};}
token=Plan.admit(admission);admission.complete_raw=null;metadata=Plan.data(token);
const eq=Plan.equal,codec=new Function(sources.codec)(),streamSHA=new Function(sources.streamsha+";return createStreamingSHA256();")();
let forbiddenCalls=0;
const forbidden={records(){forbiddenCalls++;throw Error("original logs forbidden");},decodeChunks(){forbiddenCalls++;throw Error("original zlib streams forbidden");}};
Window=new Function(sources.window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,{decodeBase64:codec.decodeBase64},forbidden,Plan,streamSHA);
const failure=parseJSON(await read(input.complete_original_failure,"entire original failure")).value;
need(input.complete_original_failure.blob_sha==="ac56036a5a5d6c7fa934a4b55613f16d79dd29cc"&&failure.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&failure.window===0&&failure.completed_part_indexes.length===254&&failure.completed_whole_files.length===43&&failure.error.message==="Error: fixed1071 bounded publication: entire original readback available","exact original failure and complete durable prefixes");
const w=parseJSON(await read(failure.complete_window_result,"entire previously received window")).value;
need(failure.complete_window_result.blob_sha==="73ceac70afd937e95ae0c81e7f41c97fd8a791e2"&&w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===0&&w.complete_parts.length===254&&w.all_parts_persisted===true,"all original254 parts already received once");
const expected=metadata.plan.complete_windows[0];
need(eq(w.complete_parts.map(r=>r.ordinal),expected.complete_part_ordinals)&&eq(failure.completed_part_indexes.map(r=>r.ordinal),expected.complete_part_ordinals),"entire exact part and index populations");
const parts=new Map();
for(const r of w.complete_parts){const e=metadata.plan.complete_parts[r.ordinal];need(r.ordinal===e.ordinal&&r.file_ordinal===e.file_ordinal&&r.part_index===e.part_index&&r.window===0&&r.start===e.start&&r.end_exclusive===e.end_exclusive&&r.member===e.member&&r.role===e.role&&eq(r.raw_identity,e.raw_identity)&&eq(r.complete_original_transport.compressed_identity,e.compressed_identity),"entire original saved part metadata "+r.ordinal);parts.set(r.ordinal,r);}
need(eq(failure.completed_whole_files.map(f=>f.ordinal),Array.from({length:43},(_,i)=>i))&&eq(expected.file_ordinals,Array.from({length:254},(_,i)=>i)),"exact prior43 complete files and remaining211");
for(const binding of failure.completed_whole_files){
 const r=parseJSON(await read(binding.complete_receipt,"complete prior whole-file receipt "+binding.ordinal)).value,e=metadata.plan.complete_files[binding.ordinal];
 need(r.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&r.ordinal===e.ordinal&&r.path===e.path&&r.kind===e.kind&&eq(r.complete_original_identity,e.complete_identity)&&eq(r.original_mode,e.original_mode)&&eq(r.original_physical,e.original_physical)&&eq(r.complete_parts,e.complete_parts.map(p=>parts.get(p.ordinal)))&&r.whole_file_SHA_and_EOF_verified===true&&r.whole_file_buffer_allocated===false&&r.numerical_semantics_checked===false,"entire prior complete receipt without repeating its raw hash "+e.ordinal);
}
const proof={schema:"heptatorch.main3908.fixed1071.window0.saved-parts-admission.v1",status:"PASS_COMPLETE_SAVED_METADATA_ONLY",complete_original_failure:input.complete_original_failure,complete_original_window_result:failure.complete_window_result,unchanged_host_profile:input.complete_host_profile,plan_checks:token.proof.checks,saved_parts:254,prior_whole_files:43,remaining_whole_files:211,complete_prior_file_ordinals:failure.completed_whole_files.map(r=>r.ordinal),next_file_ordinal:43,last_file_ordinal:253,original_transport_function_calls:forbiddenCalls,originalZIP_or_log_reads:0,raw_part_reads:0,original_failure_reclassified:false};
if(!options||options.finish_existing_saved_parts!==true)return{status:"HOLD_EXPLICIT_SAVED_PART_FINALIZATION_REQUIRED",complete_admission:proof,complete_metadata_read_roster:events};
need(input.complete_continuation_START&&input.complete_continuation_START.blob_sha,"separate durable continuation START required");
need(!io.load(statePrefix+"GUARD"),"no repeated saved-file finishing attempt");
const start=parseJSON(await read(input.complete_continuation_START,"entire continuation START")).value;
need(start.schema==="heptatorch.main3908.fixed1071.window0.saved-part-finish-START.v1"&&start.status==="START"&&eq(start.complete_original_failure,input.complete_original_failure)&&eq(start.complete_original_window_result,failure.complete_window_result)&&eq(start.complete_host_profile,input.complete_host_profile)&&start.first_whole_file===43&&start.last_whole_file===253&&start.original_inflate_calls===0&&start.original_window_restart===false,"entire narrowly fixed continuation START");
io.store(statePrefix+"GUARD",{status:"STARTED",complete_start:input.complete_continuation_START});
const completed=failure.completed_whole_files.slice(),newFiles=[];
try{
 for(let ordinal=43;ordinal<254;ordinal++){
  const e=metadata.plan.complete_files[ordinal],out=await Window.finalizeFile(token,ordinal,e.complete_parts.map(r=>parts.get(r.ordinal)),{read:pin=>read(pin,"existing canonical raw part for file "+ordinal),publish:publication.publish});
  const row={ordinal,path:out.path,kind:out.kind,complete_original_identity:out.complete_original_identity,complete_receipt:out.complete_receipt_blob};completed.push(row);newFiles.push(row);
  io.store(statePrefix+"WHOLE:"+ordinal,{complete_receipt:out.complete_receipt_blob});
  if(newFiles.length%25===0){
   const checkpoint={schema:"heptatorch.main3908.fixed1071.saved-finish-checkpoint.v1",complete_original_failure:input.complete_original_failure,complete_start:input.complete_continuation_START,complete_new_finished_files:newFiles,original_inflate_calls:forbiddenCalls};
   const raw=JSON.stringify(checkpoint)+"\n";io.store(statePrefix+"PENDING_CHECKPOINT",{complete_raw:raw});
   const pin=await publication.publish(raw,"window0-saved-finish/checkpoint-"+newFiles.length+".json");
   io.store(statePrefix+"PENDING_CHECKPOINT",{complete_checkpoint:pin,complete_raw:null});
   if(io.progress)io.progress({phase:"saved-original-whole-files-complete",new_files:newFiles.length,complete_checkpoint:pin});
  }
 }
 need(forbiddenCalls===0,"no original transport or codec.inflate called");
 const ioRaw=JSON.stringify({schema:"heptatorch.main3908.fixed1071.saved-finish-complete-IO.v1",complete_original_payload_IO_in_failure:input.complete_original_failure,complete_continuation_reads:events,complete_continuation_publications:publication.snapshot(),closing_metadata_publications_follow_capture:true})+"\n";
 io.store(statePrefix+"PENDING_IO",{complete_raw:ioRaw});const ioPin=await publication.publish(ioRaw,"window0-saved-finish/complete-IO.json");io.store(statePrefix+"PENDING_IO",{complete_IO:ioPin,complete_raw:null});
 const result={schema:"heptatorch.main3908.fixed1071.actual-window-terminal.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY",window:0,complete_start:failure.complete_start,complete_continuation_start:input.complete_continuation_START,complete_original_failed_attempt:input.complete_original_failure,complete_input_identity:failure.complete_input_identity,complete_official_originals:failure.complete_official_originals,complete_data_plan:metadata.pins.plan,complete_window_result:failure.complete_window_result,complete_part_indexes:failure.completed_part_indexes,complete_finished_files:completed,complete_payload_IO:ioPin,original_part_count:254,finished_whole_file_count:254,prior_whole_files_not_rehashed:43,newly_finished_whole_files:211,original_inflate_calls:forbiddenCalls,original_window_restarted:false,original_failure_reclassified:false,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
 const raw=JSON.stringify(result)+"\n";io.store(statePrefix+"PENDING_TERMINAL",{complete_raw:raw});const pin=await publication.publish(raw,"window0-saved-finish/complete-terminal.json");io.store(statePrefix+"PENDING_TERMINAL",{complete_terminal:pin,complete_raw:null});io.store(statePrefix+"GUARD",{status:result.status,complete_terminal:pin});return{...result,complete_terminal:pin};
}catch(error){
 const failure2={schema:"heptatorch.main3908.fixed1071.saved-finish-failure.v1",status:"FAIL_SAVED_PART_FINISH_ONLY_STOPPED",complete_original_failure:input.complete_original_failure,complete_start:input.complete_continuation_START,error:{message:String(error),stack:error.stack},complete_new_finished_files:newFiles,complete_read_IO:events,complete_publication_IO:publication.snapshot(),last_unvalidated_read:io.load(statePrefix+"LAST_UNVALIDATED_READ"),original_inflate_calls:forbiddenCalls,automatic_retry:false};
 const raw=JSON.stringify(failure2)+"\n";io.store(statePrefix+"PENDING_FAILURE",{complete_raw:raw});io.store(statePrefix+"GUARD",{status:failure2.status});const pin=await publication.publish(raw,"window0-saved-finish/complete-failure.json");io.store(statePrefix+"PENDING_FAILURE",{complete_failure:pin,complete_raw:null});return{...failure2,complete_failure:pin};
}
}
