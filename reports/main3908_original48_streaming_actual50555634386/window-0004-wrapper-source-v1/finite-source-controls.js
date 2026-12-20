async function reviewFixed1071Window4WrapperSource(input,derivation,U,gitBlobSha){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("W4 wrapper finite SOURCE control: "+s);checks.push(s);};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),copy=x=>x===undefined?undefined:JSON.parse(JSON.stringify(x)),pin=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
const source=derivation.complete_after,s=input.complete_inputs;
need(equal(pin(source),derivation.complete_after_identity),"whole derived wrapper identity");
need(equal(pin(derivation.complete_before),s.parent_wrapper.pin),"whole historical W3 wrapper identity");
let inverse=source;
for(const e of derivation.complete_edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"full exact inverse entry "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
need(inverse===s.parent_wrapper.complete_raw,"full historical wrapper restored");
const readBody=x=>x.slice(x.indexOf("async function read(pin){"),x.indexOf("let result,"));
need(readBody(source)===readBody(s.parent_wrapper.complete_raw),"original whole read/error/complete-response capture body unchanged");
need(source.includes('const key="R1071:WINDOW4_OUTER_ONCE"')&&source.includes('io.load("FIXED1071_ACTUAL_WINDOW:4")'),"both W4 single-attempt guards");
need(source.indexOf("io.store(key,{status:")<source.indexOf("await read("),"outer single-attempt guard precedes any read");
need(source.indexOf("const bareIdentity=")<source.indexOf("const priorRaw=await read(priorPin);")&&source.indexOf("prior853={")<source.indexOf("result=await entry("),"fixed bare input and full prior index captured before loader invocation");
need(source.split("result=await entry(").length===2,"only one original loader invocation");
need(source.includes('for(let i=854;i<=867;i++)')&&source.includes('for(let i=814;i<=816;i++)'),"failure snapshots exact new parts and finishable-file ranges");
need(source.includes("original_windows0_and1_and2_and3_restarted:false,window5_started:false"),"all prior and next windows remain separate");
need(source.includes('io.store(key+":COMPLETE_OUTER",{complete_raw:raw,complete_identity:io.identity.identity(raw)});')&&source.indexOf('io.store(key+":COMPLETE_OUTER",{complete_raw:raw')<source.indexOf('await io.publish(raw,'),"complete outer raw captured before its publication");
need(s.executor.complete_raw.includes('unknown_create_outcomes_require_read_only_probe:true,no_decoder_or_mutation_retried:true'),"original executor unknown-outcome and no-retry boundary retained");
const expectedSource=s.loader.complete_raw+";return loadMain3908Fixed1071Host;";
const originalFuture=JSON.parse(s.future_input.complete_raw),expectedPrior=s.prior853_index;
const newParts=Array.from({length:14},(_,i)=>854+i),wholeFiles=[814,815,816],next=[862,863,864,865,866,867];
const observations=[];
function stableError(message){const error=new Error(message);error.stack="SOURCE_ONLY_SYNTHETIC_ERROR: "+message;return error;}
async function exercise(name,kind){
 const memory=new Map(),fetches=[],stores=[],publications=[],evaluations=[],calls=[];
 const testStartRaw=JSON.stringify({schema:"SOURCE_ONLY_SYNTHETIC_START_FIXTURE_NOT_A_REAL_START",control:name,actual_START_created:false})+"\n";
 const testStart=pin(testStartRaw),actual=copy(originalFuture);
 actual.window_input.execution_start=testStart;
 if(kind==="wrong-window")actual.window_input.window=5;
 if(kind==="changed-official")actual.window_input.complete_official_pins.jobs.sha256="0".repeat(64);
 if(kind==="empty-prior")actual.window_input.prior_part_receipt_pins={};
 if(kind==="missing-start")delete actual.window_input.execution_start;
 const actualRaw=JSON.stringify(actual,null,2)+"\n",actualPin=pin(actualRaw);
 const bundle={schema:"SOURCE_ONLY_SYNTHETIC_W4_BUNDLE_NOT_AUTHORIZATION",complete_START:testStart,complete_actual_input:actualPin,complete_loader:copy(s.loader.pin),complete_profile:copy(s.profile.pin),complete_prior_part853_index:copy(expectedPrior.pin)};
 if(kind==="wrong-prior-pin")bundle.complete_prior_part853_index.bytes++;
 if(kind==="wrong-profile")bundle.complete_profile.blob_sha="0".repeat(40);
 if(kind==="wrong-input-git")bundle.complete_actual_input={...actualPin,blob_sha:"0".repeat(40)};
 if(kind==="outer-guard")memory.set("R1071:WINDOW4_OUTER_ONCE",{status:"SOURCE_ONLY_PRIOR_GUARD"});
 if(kind==="executor-guard")memory.set("FIXED1071_ACTUAL_WINDOW:4",{status:"SOURCE_ONLY_PRIOR_EXECUTOR_GUARD"});
 const bodies=new Map([[actualPin.blob_sha,actualRaw],[expectedPrior.pin.blob_sha,expectedPrior.complete_raw],[s.loader.pin.blob_sha,s.loader.complete_raw]]);
 const set=(key,value)=>{memory.set(key,copy(value));stores.push({key,value:copy(value)});};
 const fixturePart=o=>({complete_index:pin(JSON.stringify({source_only_synthetic:true,ordinal:o})+"\n")});
 const fixtureFile=o=>({complete_receipt:pin(JSON.stringify({source_only_synthetic:true,file:o})+"\n")});
 const stub=async(received,io,options)=>{
  calls.push({complete_input:copy(received),complete_options:copy(options)});
  need(equal(received,actual)&&equal(options,{execute_actual_window_bytes:true}),name+": original loader arguments passed intact");
  need(typeof io.read==="function"&&io.tools===mock.tools&&io.load===mock.load&&io.store===mock.store,name+": original IO callbacks retained");
  if(kind==="loader-throw"){
   for(const o of [853,...newParts,868])set("R1071:PART:"+o,fixturePart(o));
   for(const o of [813,...wholeFiles,817])set("R1071:WHOLE_FILE:"+o,fixtureFile(o));
   set("FIXED1071_ACTUAL_WINDOW:4",{status:"SOURCE_ONLY_SYNTHETIC_STOPPED"});
   for(const key of ["WINDOW_RESULT_PENDING","WINDOW_FAILURE_PENDING","WINDOW_FAILURE_EXPORT_ERROR","WINDOW_IO_PENDING"])set("R1071:"+key+":4",{source_only_synthetic:true,complete_response:{all_fields:["kept",key]}});
   throw stableError("SYNTHETIC_LOADER_STOP_WITH_SAVED_METADATA");
  }
  if(kind==="loader-return-failure")return{schema:"SOURCE_ONLY_SYNTHETIC_LOADER",complete_result:{status:"FAIL_SOURCE_ONLY_CALLBACK",complete_failure:fixtureFile(900).complete_receipt,complete_original_error:{reason:"preserved synthetic failure"}}};
  return{schema:"SOURCE_ONLY_SYNTHETIC_LOADER",complete_result:{status:"PASS_SOURCE_ONLY_CALLBACK",original_part_count:14,finished_whole_file_count:3,complete_part_indexes:newParts.map(o=>({ordinal:o,...fixturePart(o)})),complete_finished_files:wholeFiles.map(o=>({ordinal:o,...fixtureFile(o)})),complete_terminal:pin("SOURCE_ONLY_SYNTHETIC_TERMINAL\n"),deferred_files:[817],next_window_prior_part_ordinals:next,actual_decoder_called:false}};
 };
 function interceptedFunction(text){
  evaluations.push({complete_identity:U.identity(text),whole_source_matches:text===expectedSource});
  need(text===expectedSource,name+": only exact original loader evaluation is intercepted");
  return()=>stub;
 }
 const mock={identity:U,gitBlobSha,load:key=>copy(memory.get(key)),store:set,tools:{
  mcp__codex_apps__github_fetch_blob:async args=>{
   fetches.push(copy(args));
   need(args.repository_full_name==="TrillionniumFoundation/HeptaTorch",name+": fixed repository on mock read");
   if(kind==="wrong-input-git"&&args.blob_sha===bundle.complete_actual_input.blob_sha)return{structuredContent:{content:actualRaw}};
   if(kind==="prior-missing"&&args.blob_sha===expectedPrior.pin.blob_sha)return{structuredContent:{opaque:"FULL_SYNTHETIC_MISSING_BODY_RESPONSE",nested:{retained:[1,2,3]}},content:[{type:"text",text:"no body"}],extra:{complete:true}};
   if(kind==="prior-corrupt"&&args.blob_sha===expectedPrior.pin.blob_sha)return{structuredContent:{content:expectedPrior.complete_raw+"X"},extra:{complete:true}};
   if(kind==="loader-tool-error"&&args.blob_sha===s.loader.pin.blob_sha)throw stableError("SYNTHETIC_READ_TOOL_EXCEPTION");
   if(!bodies.has(args.blob_sha))throw stableError("SYNTHETIC_UNEXPECTED_READ_NO_ORIGINAL_PAYLOAD_ALLOWED");
   return{structuredContent:{content:bodies.get(args.blob_sha)}};
  }},
  publish:async(completeRaw,label)=>{
   const record={label,complete_raw:completeRaw,complete_identity:pin(completeRaw),publication_is_memory_only:true};publications.push(record);
   if(kind==="unknown-outer-publication"){
    set("SOURCE_CONTROL_UNKNOWN_CREATE",{expected:record.complete_identity,complete_tool_response:{unknown:true,fields:["entire synthetic response"]}});
    throw stableError("SYNTHETIC_UNKNOWN_OUTER_PUBLICATION");
   }
   return record.complete_identity;
  }
 };
 const fn=new Function("Function","Error","return ("+source+");")(interceptedFunction,stableError);
 let returned=null,error=null;
 try{returned=await fn(bundle,mock);}catch(e){error={name:e.name,message:String(e),stack:e.stack};}
 const outer=publications.length?JSON.parse(publications[0].complete_raw):null;
 need(fetches.every(f=>f.blob_sha!==JSON.parse(expectedPrior.complete_raw).complete_part.complete_canonical_base64_blob.blob_sha),name+": no saved prior raw/base64 payload read");
 need(evaluations.length<=1&&calls.length<=1&&publications.length<=1,name+": no automatic loader or publication retry");
 if(kind==="outer-guard"||kind==="executor-guard"){
  need(error&&error.message.includes("no restart")&&fetches.length===0&&publications.length===0&&calls.length===0&&stores.length===0,name+": guard refuses before every IO");
 }else if(kind==="success"){
  need(!error&&returned.status==="PASS_SOURCE_ONLY_CALLBACK"&&returned.original_parts===14&&returned.finished_files===3,name+": complete original terminal counts retained");
  need(fetches.length===3&&equal(fetches.map(f=>f.blob_sha),[actualPin.blob_sha,expectedPrior.pin.blob_sha,s.loader.pin.blob_sha]),name+": only full actual-input/prior-index/loader source fetched");
  need(outer.complete_prior_part853.complete_raw===expectedPrior.complete_raw&&equal(outer.complete_prior_part853.complete_index,expectedPrior.pin),name+": full incoming index retained in successful outer");
  need(equal(outer.complete_result.complete_result.complete_part_indexes.filter(p=>next.includes(p.ordinal)).map(p=>p.ordinal),next)&&equal(outer.complete_result.complete_result.complete_finished_files.map(f=>f.ordinal),wholeFiles),name+": all six deferred indexes remain and file817 is not finished");
 }else if(kind==="loader-throw"){
  const failure=outer.complete_result;
  need(returned.status==="FAIL_OUTER_WINDOW4_RECEPTION_STOPPED"&&calls.length===1&&!error,name+": loader failure is preserved as complete outer failure");
  need(equal(failure.complete_saved_part_indexes.map(p=>p.ordinal),newParts)&&equal(failure.complete_saved_whole_file_receipts.map(p=>p.ordinal),wholeFiles),name+": exact current saved populations, prior and next windows excluded");
  need(failure.complete_prior_part853.complete_raw===expectedPrior.complete_raw&&failure.complete_failure_export_error.complete_response.all_fields[1]==="WINDOW_FAILURE_EXPORT_ERROR",name+": prior bytes and complete nested failure metadata retained");
  need(equal(failure.complete_saved_part_indexes.filter(p=>next.includes(p.ordinal)).map(p=>p.ordinal),next),name+": incomplete817's six saved parts preserved after stop");
 }else if(kind==="loader-return-failure"){
  need(!error&&returned.status==="FAIL_SOURCE_ONLY_CALLBACK"&&outer.complete_result.complete_result.complete_original_error.reason==="preserved synthetic failure",name+": returned original failure not upgraded or replaced");
 }else if(kind==="unknown-outer-publication"){
  const saved=memory.get("R1071:WINDOW4_OUTER_ONCE:COMPLETE_OUTER");
  need(error&&error.message.includes("SYNTHETIC_UNKNOWN_OUTER_PUBLICATION")&&saved.complete_raw===publications[0].complete_raw&&equal(saved.complete_identity,U.identity(saved.complete_raw)),name+": complete outer bytes captured before unknown publication outcome");
  need(memory.get("R1071:WINDOW4_OUTER_ONCE").status==="ENTERED_ONCE"&&memory.get("SOURCE_CONTROL_UNKNOWN_CREATE").complete_tool_response.unknown===true,name+": once guard and complete unknown response survive");
 }else{
  need(!error&&returned.status==="FAIL_OUTER_WINDOW4_RECEPTION_STOPPED"&&calls.length===0&&evaluations.length===0,name+": invalid/read-failed input cannot call loader");
  const failure=outer.complete_result;
  if(kind==="prior-missing"||kind==="prior-corrupt"){
   const event=outer.complete_loader_input_reads.at(-1);
   need(event.status==="FAILED_READBACK"&&event.complete_tool_response&&equal(event.complete_tool_response,failure.complete_wrapper_last_read.complete_response),name+": complete unvalidated tool response preserved twice");
   need(failure.complete_prior_part853===null,name+": unverified prior is never recorded as accepted");
  }
  if(kind==="loader-tool-error")need(failure.complete_prior_part853.complete_raw===expectedPrior.complete_raw&&outer.complete_loader_input_reads.at(-1).status==="FAILED_TOOL",name+": accepted prior retained across later tool exception");
  if(["changed-official","empty-prior"].includes(kind))need(failure.error.message.includes("fixed W4 future bare input")&&fetches.length===1,name+": incorrect future bare identity refused before incoming read");
 }
 if(!["outer-guard","executor-guard"].includes(kind)){
  const beforeFetch=fetches.length,beforePublish=publications.length;
  let stopped=false;try{await fn(bundle,mock);}catch(e){stopped=String(e).includes("no restart");}
  need(stopped&&fetches.length===beforeFetch&&publications.length===beforePublish,name+": a second invocation never retries any read or publication");
 }
 observations.push({name,kind,synthetic_only:true,complete_bundle:bundle,complete_return:returned,complete_error:error,complete_reads:fetches,complete_loader_evaluation:evaluations,complete_loader_calls:calls,complete_publications:publications,complete_memory_snapshot:Object.fromEntries(memory),no_real_tools_called:true});
}
for(const kind of ["outer-guard","executor-guard","wrong-profile","wrong-input-git","wrong-window","missing-start","changed-official","empty-prior","wrong-prior-pin","prior-missing","prior-corrupt","loader-tool-error","success","loader-throw","loader-return-failure","unknown-outer-publication"])await exercise("W4_SOURCE_CONTROL_"+kind,kind);
need(observations.length===16,"sixteen finite wrapper protocol controls completed");
return{schema:"heptatorch.main3908.fixed1071.window4-wrapper-source-controls.v1",status:"PASS_SOURCE_ONLY_WRAPPER_PROTOCOL_CONTROLS_ACTUAL_HOLD",check_count:checks.length,complete_checks:checks,complete_observations:observations,complete_wrapper:pin(source),complete_unchanged_loader:s.loader.pin,complete_unchanged_executor:s.executor.pin,mechanism:"The exact complete wrapper body is compiled with explicit lexical Function/Error test dependencies. Only its dynamic evaluation of the complete original loader source is intercepted by an in-memory stub. Real SHA256/Git identity checks remain unchanged. The original loader/executor/decoder are never invoked. Synthetic START fixtures and publications exist only in each control's private Map.",actual_ROOT_GO_generated:false,actual_START_created:false,actual_guard_store_used:false,original_payload_read:false,original_wrapper_invoked_with_real_IO:false,real_tools_called:false,native_or_Torch_executed:false,refs_written:false,qualification:"HOLD"};
}
