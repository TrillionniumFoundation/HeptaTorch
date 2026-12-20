async function reviewMain3908Fixed1071Window5Wrapper(input,derived,U,gitBlobSha){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("W5 finite wrapper SOURCE review: "+s);checks.push(s);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),copy=x=>x===undefined?undefined:JSON.parse(JSON.stringify(x)),pin=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
const s=input.complete_inputs,source=derived.complete_after,prior=input.complete_prior_indexes,terminalRaw=s.previous_terminal.complete_raw,expectedPrior=derived.complete_prior_part_index_pins,future=JSON.parse(derived.complete_future_input);
need(eq(pin(source),derived.complete_after_identity)&&eq(pin(derived.complete_before),s.parent_wrapper.pin),"complete candidate and parent wrapper identities");
let inverse=source;for(const e of derived.complete_edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"complete coordinate inverse "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}need(inverse===s.parent_wrapper.complete_raw,"whole W4 wrapper restored");
const readBody=x=>x.slice(x.indexOf("async function read(pin){"),x.indexOf("let result,"));
need(readBody(source)===readBody(s.parent_wrapper.complete_raw),"complete original read/error/raw-response capture body unchanged");
need(source.includes('const key="R1071:WINDOW5_OUTER_ONCE"')&&source.includes('io.load("FIXED1071_ACTUAL_WINDOW:5")'),"two distinct W5 once guards");
need(source.indexOf("io.store(key,{status:")<source.indexOf("await read("),"once guard precedes every read");
need(source.indexOf("const bareIdentity=")<source.indexOf("const terminalRaw=await read(")&&source.indexOf("priorIndexes.push(")<source.indexOf("result=await entry("),"fixed bare identity terminal and six prior captures precede loader");
need(source.includes("const expectedPriorPins="+JSON.stringify(expectedPrior))&&source.includes("expectedTerminalPin="+JSON.stringify(s.previous_terminal.pin)),"exact immutable incoming and previous-terminal pins in complete source");
need(source.split("result=await entry(").length===2&&source.includes('for(let i=868;i<=892;i++)')&&source.includes('for(let i=817;i<=817;i++)'),"one loader call and exact failure snapshot populations");
need(source.includes('original_windows0_and1_and2_and3_and4_restarted:false,window6_started:false'),"prior and future windows remain distinct");
need(source.indexOf('io.store(key+":COMPLETE_OUTER",{complete_raw:raw')<source.indexOf('await io.publish(raw,'),"complete outer captured before publication");
need(s.executor.complete_raw.includes('unknown_create_outcomes_require_read_only_probe:true,no_decoder_or_mutation_retried:true')&&s.executor.complete_raw.includes('for(const ordinal of priorNeeded)')&&s.executor.complete_raw.includes('for(const ordinal of finishing)'),"unchanged original executor controls prior reads and whole completion");
const expectedLoaderSource=s.loader.complete_raw+";return loadMain3908Fixed1071Host;",newParts=Array.from({length:25},(_,i)=>868+i),finishing=[817],outgoing=Array.from({length:11},(_,i)=>882+i),observations=[];
function stableError(message){const e=new Error(message);e.stack="SOURCE_ONLY_SYNTHETIC_ERROR: "+message;return e;}
async function exercise(kind){
 const memory=new Map(),fetches=[],writes=[],published=[],evaluations=[],calls=[],name="W5_SOURCE_CONTROL_"+kind;
 const startRaw=JSON.stringify({schema:"SOURCE_ONLY_SYNTHETIC_START_NOT_ACTUAL",control:name,actual_START_created:false})+"\n",start=pin(startRaw),actual=copy(future);actual.window_input.execution_start=start;
 if(kind==="wrong-window")actual.window_input.window=6;
 if(kind==="missing-start")delete actual.window_input.execution_start;
 if(kind==="changed-official")actual.window_input.complete_official_pins.jobs.sha256="0".repeat(64);
 if(kind==="empty-prior")actual.window_input.prior_part_receipt_pins={};
 if(kind==="missing-input-prior")delete actual.window_input.prior_part_receipt_pins["865"];
 const actualRaw=JSON.stringify(actual,null,2)+"\n",actualPin=pin(actualRaw),bundle={schema:"SOURCE_ONLY_SYNTHETIC_W5_BUNDLE_NOT_AUTHORIZATION",complete_START:start,complete_actual_input:actualPin,complete_loader:copy(s.loader.pin),complete_profile:copy(s.profile.pin),complete_previous_window_terminal:copy(s.previous_terminal.pin),complete_prior_part_indexes:copy(expectedPrior)};
 if(kind==="wrong-profile")bundle.complete_profile.blob_sha="0".repeat(40);
 if(kind==="wrong-input-git")bundle.complete_actual_input.blob_sha="0".repeat(40);
 if(kind==="wrong-terminal-pin")bundle.complete_previous_window_terminal.bytes++;
 if(kind==="wrong-bundle-prior")bundle.complete_prior_part_indexes["865"].sha256="0".repeat(64);
 if(kind==="outer-guard")memory.set("R1071:WINDOW5_OUTER_ONCE",{status:"SOURCE_ONLY_PRIOR_OUTER_GUARD"});
 if(kind==="executor-guard")memory.set("FIXED1071_ACTUAL_WINDOW:5",{status:"SOURCE_ONLY_PRIOR_EXECUTOR_GUARD"});
 const bodies=new Map([[actualPin.blob_sha,actualRaw],[s.previous_terminal.pin.blob_sha,terminalRaw],[s.loader.pin.blob_sha,s.loader.complete_raw],...prior.map(r=>[r.pin.blob_sha,r.complete_raw])]);
 function set(k,v){memory.set(k,copy(v));writes.push({key:k,value:copy(v)});}
 const part=o=>({complete_index:pin(JSON.stringify({source_only:true,part:o})+"\n")}),whole=o=>({complete_receipt:pin(JSON.stringify({source_only:true,file:o})+"\n")});
 const stub=async(received,io,options)=>{
  calls.push({complete_input:copy(received),complete_options:copy(options)});
  need(eq(received,actual)&&eq(options,{execute_actual_window_bytes:true}),name+": complete original loader arguments unchanged");
  need(typeof io.read==="function"&&io.tools===mock.tools&&io.load===mock.load&&io.store===mock.store,name+": original loader IO callbacks unchanged");
  if(kind==="loader-throw"){
   for(const n of [867,...newParts,893])set("R1071:PART:"+n,part(n));
   for(const n of [816,817,818])set("R1071:WHOLE_FILE:"+n,whole(n));
   set("FIXED1071_ACTUAL_WINDOW:5",{status:"SOURCE_ONLY_SYNTHETIC_STOPPED"});
   for(const k of ["WINDOW_RESULT_PENDING","WINDOW_FAILURE_PENDING","WINDOW_FAILURE_EXPORT_ERROR","WINDOW_IO_PENDING"])set("R1071:"+k+":5",{source_only_synthetic:true,complete_response:{all_fields:["kept",k]}});
   throw stableError("SYNTHETIC_LOADER_STOP_WITH_SAVED_METADATA");
  }
  if(kind==="loader-return-failure")return{schema:"SOURCE_ONLY_SYNTHETIC_LOADER",complete_result:{status:"FAIL_SOURCE_ONLY_CALLBACK",complete_failure:whole(999).complete_receipt,complete_original_error:{reason:"preserved synthetic failure"}}};
  return{schema:"SOURCE_ONLY_SYNTHETIC_LOADER",complete_result:{status:"PASS_SOURCE_ONLY_CALLBACK",original_part_count:25,finished_whole_file_count:1,complete_part_indexes:newParts.map(n=>({ordinal:n,...part(n)})),complete_finished_files:finishing.map(n=>({ordinal:n,...whole(n)})),complete_terminal:pin("SOURCE_ONLY_SYNTHETIC_TERMINAL\n"),deferred_files:[818],next_window_prior_part_ordinals:outgoing,actual_decoder_called:false}};
 };
 function interceptedFunction(text){evaluations.push({complete_identity:U.identity(text),whole_source_matches:text===expectedLoaderSource});need(text===expectedLoaderSource,name+": only exact original loader source evaluation intercepted");return()=>stub;}
 const missingResponse={structuredContent:{opaque:"FULL_SYNTHETIC_MISSING_BODY_RESPONSE",nested:{kept:[1,2,3]}},content:[{type:"text",text:"no original body"}],extra:{complete:true}};
 const targetPrior=kind==="prior-first-missing"?862:kind==="prior-middle-missing"||kind==="prior-middle-tool-error"?865:kind==="prior-last-corrupt"?867:null;
 const mock={identity:U,gitBlobSha,load:k=>copy(memory.get(k)),store:set,tools:{mcp__codex_apps__github_fetch_blob:async args=>{
  fetches.push(copy(args));need(args.repository_full_name==="TrillionniumFoundation/HeptaTorch",name+": fixed repository mock read");
  if(kind==="wrong-input-git"&&args.blob_sha===bundle.complete_actual_input.blob_sha)return{structuredContent:{content:actualRaw}};
  if(kind==="terminal-missing"&&args.blob_sha===s.previous_terminal.pin.blob_sha)return copy(missingResponse);
  if(kind==="terminal-corrupt"&&args.blob_sha===s.previous_terminal.pin.blob_sha)return{structuredContent:{content:terminalRaw+"X"},all_response_fields_preserved:true};
  if(targetPrior!==null&&args.blob_sha===expectedPrior[String(targetPrior)].blob_sha){
   if(kind.endsWith("missing"))return copy(missingResponse);
   if(kind==="prior-last-corrupt")return{structuredContent:{content:bodies.get(args.blob_sha)+"X"},all_response_fields_preserved:true};
   if(kind==="prior-middle-tool-error")throw stableError("SYNTHETIC_PRIOR_TOOL_EXCEPTION");
  }
  if(kind==="loader-tool-error"&&args.blob_sha===s.loader.pin.blob_sha)throw stableError("SYNTHETIC_LOADER_SOURCE_TOOL_EXCEPTION");
  if(!bodies.has(args.blob_sha))throw stableError("SYNTHETIC_UNEXPECTED_READ_NO_ORIGINAL_PAYLOAD_ALLOWED");
  return{structuredContent:{content:bodies.get(args.blob_sha)}};
 }},publish:async(raw,label)=>{
  const row={label,complete_raw:raw,complete_identity:pin(raw),publication_is_memory_only:true};published.push(row);
  if(kind==="unknown-outer-publication"){set("SOURCE_CONTROL_UNKNOWN_CREATE",{expected:row.complete_identity,complete_tool_response:{unknown:true,all_fields:["entire synthetic response"]}});throw stableError("SYNTHETIC_UNKNOWN_OUTER_PUBLICATION");}
  return row.complete_identity;
 }};
 const fn=new Function("Function","Error","return ("+source+");")(interceptedFunction,stableError);
 let returned=null,error=null;try{returned=await fn(bundle,mock);}catch(e){error={name:e.name,message:String(e),stack:e.stack};}
 const outer=published.length?JSON.parse(published[0].complete_raw):null;
 const payloadHashes=new Set(prior.map(r=>JSON.parse(r.complete_raw).complete_part.complete_canonical_base64_blob.blob_sha));
 need(fetches.every(r=>!payloadHashes.has(r.blob_sha)),name+": no prior raw/base64 bytes read");
 need(evaluations.length<=1&&calls.length<=1&&published.length<=1,name+": no automatic loader or publication retry");
 if(kind==="outer-guard"||kind==="executor-guard"){
  need(error&&error.message.includes("no restart")&&fetches.length===0&&published.length===0&&calls.length===0&&writes.length===0,name+": preexisting guard refuses all IO");
 }else if(kind==="success"){
  need(!error&&returned.status==="PASS_SOURCE_ONLY_CALLBACK"&&returned.original_parts===25&&returned.finished_files===1,name+": original25/1 terminal counts retained");
  need(fetches.length===9&&eq(fetches.map(x=>x.blob_sha),[actualPin.blob_sha,s.previous_terminal.pin.blob_sha,...prior.map(x=>x.pin.blob_sha),s.loader.pin.blob_sha]),name+": exact input terminal six indexes loader reads");
  need(outer.complete_previous_window_terminal.complete_raw===terminalRaw&&outer.complete_prior_part_indexes.length===6&&outer.complete_prior_part_indexes.every((p,i)=>p.complete_raw===prior[i].complete_raw&&eq(p.complete_index,prior[i].pin)),name+": entire successful prior evidence retained");
  need(eq(outer.complete_result.complete_result.complete_finished_files.map(x=>x.ordinal),[817])&&eq(outer.complete_result.complete_result.next_window_prior_part_ordinals,outgoing),name+": only817 finished and all eleven818 outgoing preserved");
 }else if(kind==="loader-throw"){
  const f=outer.complete_result;need(!error&&returned.status==="FAIL_OUTER_WINDOW5_RECEPTION_STOPPED"&&calls.length===1,name+": original loader throw recorded without retry");
  need(eq(f.complete_saved_part_indexes.map(x=>x.ordinal),newParts)&&eq(f.complete_saved_whole_file_receipts.map(x=>x.ordinal),[817]),name+": exact current failure populations and no false818 completion");
  need(f.complete_prior_part_indexes.length===6&&f.complete_previous_window_terminal.complete_raw===terminalRaw&&f.complete_failure_export_error.complete_response.all_fields[1]==="WINDOW_FAILURE_EXPORT_ERROR",name+": all prior evidence and nested export failure retained");
  need(eq(f.complete_saved_part_indexes.filter(x=>outgoing.includes(x.ordinal)).map(x=>x.ordinal),outgoing),name+": eleven deferred indexes retained after loader stop");
 }else if(kind==="loader-return-failure"){
  need(!error&&returned.status==="FAIL_SOURCE_ONLY_CALLBACK"&&outer.complete_result.complete_result.complete_original_error.reason==="preserved synthetic failure",name+": returned original failure remains unchanged");
 }else if(kind==="unknown-outer-publication"){
  const saved=memory.get("R1071:WINDOW5_OUTER_ONCE:COMPLETE_OUTER");
  need(error&&error.message.includes("SYNTHETIC_UNKNOWN_OUTER_PUBLICATION")&&saved.complete_raw===published[0].complete_raw&&eq(saved.complete_identity,U.identity(saved.complete_raw)),name+": entire outer retained before unknown publication outcome");
  need(memory.get("R1071:WINDOW5_OUTER_ONCE").status==="ENTERED_ONCE"&&memory.get("SOURCE_CONTROL_UNKNOWN_CREATE").complete_tool_response.unknown===true,name+": once guard and entire unknown response retained");
 }else{
  need(!error&&returned.status==="FAIL_OUTER_WINDOW5_RECEPTION_STOPPED"&&calls.length===0&&evaluations.length===0,name+": invalid or failed read cannot invoke loader");
  const f=outer.complete_result;
  if(["terminal-missing","terminal-corrupt","prior-first-missing","prior-middle-missing","prior-last-corrupt"].includes(kind)){
   const event=outer.complete_loader_input_reads.at(-1);need(event.status==="FAILED_READBACK"&&event.complete_tool_response&&eq(event.complete_tool_response,f.complete_wrapper_last_read.complete_response),name+": complete unvalidated tool response preserved");
  }
  if(["terminal-missing","terminal-corrupt"].includes(kind))need(f.complete_previous_window_terminal===null&&f.complete_prior_part_indexes.length===0,name+": no unverified previous terminal accepted");
  if(targetPrior!==null){const n=targetPrior-862;need(f.complete_previous_window_terminal.complete_raw===terminalRaw&&f.complete_prior_part_indexes.length===n&&f.complete_prior_part_indexes.every((p,i)=>p.complete_raw===prior[i].complete_raw),name+": every successful earlier prior capture preserved");}
  if(kind==="prior-middle-tool-error")need(outer.complete_loader_input_reads.at(-1).status==="FAILED_TOOL",name+": original prior tool exception retained");
  if(kind==="loader-tool-error")need(f.complete_prior_part_indexes.length===6&&f.complete_previous_window_terminal.complete_raw===terminalRaw&&outer.complete_loader_input_reads.at(-1).status==="FAILED_TOOL",name+": all prior captures retained across loader-source tool error");
  if(["changed-official","empty-prior","missing-input-prior"].includes(kind))need(f.error.message.includes("fixed W5 future bare input")&&fetches.length===1,name+": wrong bare input rejected before prior read");
 }
 if(!["outer-guard","executor-guard"].includes(kind)){const n=fetches.length,p=published.length;let stopped=false;try{await fn(bundle,mock);}catch(e){stopped=String(e).includes("no restart");}need(stopped&&fetches.length===n&&published.length===p,name+": second invocation cannot retry IO");}
 observations.push({name,kind,synthetic_only:true,complete_bundle:bundle,complete_return:returned,complete_error:error,complete_reads:fetches,complete_evaluations:evaluations,complete_loader_calls:calls,complete_publications:published,complete_memory_snapshot:Object.fromEntries(memory),real_tools_called:false});
}
const kinds=["outer-guard","executor-guard","wrong-profile","wrong-input-git","wrong-window","missing-start","changed-official","empty-prior","missing-input-prior","wrong-bundle-prior","wrong-terminal-pin","terminal-missing","terminal-corrupt","prior-first-missing","prior-middle-missing","prior-last-corrupt","prior-middle-tool-error","loader-tool-error","success","loader-throw","loader-return-failure","unknown-outer-publication"];
for(const kind of kinds)await exercise(kind);
need(observations.length===22,"twenty-two source-only wrapper protocol controls");
return{schema:"heptatorch.main3908.fixed1071.window5-wrapper-source-controls.v1",status:"PASS_SOURCE_ONLY_WRAPPER_PROTOCOL_CONTROLS_ACTUAL_HOLD",checks:checks.length,complete_checks:checks,complete_observations:observations,complete_wrapper:pin(source),complete_unchanged_loader:s.loader.pin,complete_unchanged_executor:s.executor.pin,mechanism:"Only the wrapper's dynamic evaluation of the exact original loader source is replaced by a private in-memory stub. Complete SHA256/Git checks are real. Every synthetic START, guard, publication and response exists in a fresh private Map. The original loader/executor/decoder and real tools are never called.",actual_START_created:false,actual_ROOT_GO_generated:false,actual_guard_store_touched:false,original_payload_read:false,original_pending_reexecuted:false,original_wrapper_invoked_with_real_IO:false,native_or_Torch_executed:false,refs_written:false,qualification:"HOLD"};
}
