async function testPrivateCaptureOnlyEndToEnd(H, source, config, sourcePins, capsuleBodies, keys, parentRelease, parentIntent) {
 "use strict";
 const need=(ok,message)=>{if(!ok)throw Error("PRIVATE_FIXTURE capture-only end-to-end: "+message);};
 const clone=value=>JSON.parse(JSON.stringify(value));
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const sameID=(a,b)=>!!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const encode=value=>JSON.stringify(value,null,2)+"\n";
 const fieldset=(value,names)=>equal(Object.keys(value).sort(),names.slice().sort());
 need(source&&typeof source.raw==="string"&&sameID(H.identity(source.raw),source.pin),"whole fixed controller");
 need(config.release===null&&Object.keys(keys).length===13,"UNBOUND controller and original thirteen keys");
 need(fieldset(sourcePins,["noCacheIO","captureFactory","entry"]),"exact source capsule roles");
 for(const role of Object.keys(sourcePins))need(typeof capsuleBodies[role]==="string"&&sameID(H.identity(capsuleBodies[role]),sourcePins[role]),"whole fixed source capsule "+role);
 const root=config.persist.slice(0,-"root-finite-readback-v1/".length)+"root-capture-only-v1/";
 const oldLiteral=" const FIXED_CONFIG="+JSON.stringify(config)+";";
 need(source.raw.split(oldLiteral).length===2,"one full UNBOUND config literal");
 const terminal="PRIVATE_FIXTURE_TERMINAL_BODY_ONLY__not_actual_finite_output\n";
 const terminalMarker="PRIVATE_FIXTURE_TERMINAL_BODY_ONLY__";
 const cases=[];
 for(const mode of ["complete-four-originals","transport-stop-no-terminal","journal-whole-read-failure"]){
  const checks=[],events=[],git=new Map(),state=new Map();
  const check=(ok,label)=>{checks.push({label,pass:!!ok});need(ok,mode+": "+label);};
  const record=(kind,details={})=>{events.push({ordinal:events.length,kind,...details});};
  const counts={source_reads:0,run_jobs_metadata_reads:0,original_log_GETs:0,
   capture_CREATES:0,capture_whole_GETs:0,metadata_CREATES:0,metadata_whole_GETs:0,
   metadata_whole_GET_failures:0,combined_entry_calls:0,saver_calls:0,real_provider_calls:0};
  const observedRun={id:config.target.run_id,head_sha:config.target.head_sha,
   run_attempt:config.target.run_attempt,path:config.target.workflow_path,name:config.target.workflow_name,
   head_branch:config.target.ref.slice("refs/heads/".length),event:"push",status:"completed",
   conclusion:"success",PRIVATE_FIXTURE:true};
  const observedJob={id:config.target.job_id,run_id:config.target.run_id,head_sha:config.target.head_sha,
   run_attempt:config.target.run_attempt,name:config.target.job_name,workflow_name:config.target.workflow_name,
   status:"completed",conclusion:"success",steps:[
    {number:2,name:"Verify complete fixed finite SOURCE identities",status:"completed",conclusion:"success"},
    {number:3,name:"Run twelve scalar pure identity contract tests",status:"completed",conclusion:"success"}],
   PRIVATE_FIXTURE:true};
  const authority={
   schema:"heptatorch.scalar-source.two-function-identity-reuse.capture-only-release.v1",
   status:"APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION",
   controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
   close_target_after_capture:true,read_only_validation_required:true,actual_finite_result:null,
   target:clone(config.target),spec:clone(config.spec),fixed_sources:clone(sourcePins),state_keys:clone(keys),
   parent_release:clone(parentRelease),supersedes_unentered_parent_intent:clone(parentIntent),
   preserved_finite_contract_source:clone(parentRelease),native_qualification:false,numerical_qualification:false,
   production_SOURCE_qualification:false,PRIVATE_FIXTURE:true,not_published_or_valid_for_actual_invocation:true
  };
  const releaseRaw=encode(authority),releasePin={path:root+"PRIVATE_FIXTURE-release.json",...H.identity(releaseRaw)};
  const fixedConfig={...clone(config),release:releasePin};
  const nextLiteral=" const FIXED_CONFIG="+JSON.stringify(fixedConfig)+";";
  const trialRaw=source.raw.replace(oldLiteral,nextLiteral);
  check(trialRaw.split(nextLiteral).length===2&&trialRaw.replace(nextLiteral,oldLiteral)===source.raw,
   "private source changes only the complete release binding literal and reverses exactly");
  const reservation={controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
   previous_durable_counts:{original_log_GETs:0,entry_calls:0},target:clone(config.target),spec:clone(config.spec),
   fixed_config:clone(fixedConfig),release:clone(releasePin),fixed_sources:clone(sourcePins),new_state_keys:clone(keys),
   parent_release:clone(parentRelease),supersedes_unentered_parent_intent:clone(parentIntent),
   completed_observation:{run:observedRun,selected_job:observedJob,PRIVATE_FIXTURE:true},PRIVATE_FIXTURE:true};
  const reservationRaw=encode(reservation),reservationPin={path:root+"root-durable-once-intent.json",...H.identity(reservationRaw)};
  const publication={commit:"f".repeat(40),reservation:reservationPin,release:releasePin,PRIVATE_FIXTURE:true};
  git.set(releasePin.blob_sha,releaseRaw);git.set(reservationPin.blob_sha,reservationRaw);
  state.set(keys.original_log_GETs,0);state.set(keys.entry_calls,0);state.set(keys.reservation_publication,publication);
  const get=key=>state.get(key);
  const put=(key,value)=>{record("private-state-write",{key});state.set(key,value);};
  const notify=value=>{
   if(value.sealed_original_pin)record("physical-pin-notified",{pin:clone(value.sealed_original_pin),phase:value.phase,physical_ordinal:value.ordinal});
   else if(value.sealed_pin_journal)record("durable-journal-notified",{pin:clone(value.sealed_pin_journal),phase:value.phase,physical_ordinal:value.ordinal});
   else if(value.capture_only_target_closed)record("target-closed-before-closure-persistence",{status:value.status});
   else if(value.actual_capture_only_closure)record("closure-notified",{pin:clone(value.actual_capture_only_closure)});
   else record("private-notification",{fields:Object.keys(value)});
  };
  const simulatedGitCreate=async(raw,category,path=null)=>{
   need(typeof raw==="string","mock Git CREATE accepts complete text");
   const id=H.identity(raw);
   if(git.has(id.blob_sha))need(git.get(id.blob_sha)===raw,"same Git identity has same full fixture bytes");
   git.set(id.blob_sha,raw);record(category,{path,identity:id});
   return {structuredContent:{sha:id.blob_sha}};
  };
  const simulatedGitFetch=async(pin,category,path=null,fail=false)=>{
   record(category,{path,blob_sha:pin.blob_sha,PRIVATE_FIXTURE:true});
   if(fail){counts.metadata_whole_GET_failures++;throw Error("PRIVATE_FIXTURE_JOURNAL_WHOLE_GET_FAILURE");}
   need(git.has(pin.blob_sha),"mock whole GET must reference an already retained fixture body");
   const raw=git.get(pin.blob_sha);
   need(sameID(H.identity(raw),pin),"mock whole GET complete identities");
   return {structuredContent:{content:raw}};
  };
  const privateTools=new Proxy({
   mcp__codex_apps__github_create_blob:async args=>{
    need(args.repository_full_name===config.target.repository&&args.encoding==="utf-8","exact mock Git CREATE arguments");
    counts.capture_CREATES++;
    return await simulatedGitCreate(args.content,"capture-original-CREATE");
   },
   mcp__codex_apps__github_fetch_blob:async args=>{
    need(args.repository_full_name===config.target.repository&&git.has(args.blob_sha),"exact mock whole Git request");
    counts.capture_whole_GETs++;
    return await simulatedGitFetch({blob_sha:args.blob_sha,...H.identity(git.get(args.blob_sha))},"capture-original-whole-GET");
   },
   mcp__codex_apps__github_fetch_workflow_job_logs:async args=>{
    need(args.repo_full_name===config.target.repository&&args.job_id===config.spec.job,"exact mock original endpoint");
    counts.original_log_GETs++;record("private-original-job-log-call",{run:config.spec.run,job:config.spec.job});
    need(counts.original_log_GETs===1,"mock original endpoint cannot be dispatched twice");
    if(mode==="transport-stop-no-terminal")throw Error("PRIVATE_FIXTURE_LOG_TRANSPORT_FAILURE");
    return {structuredContent:{content:terminal},PRIVATE_FIXTURE:true};
   }
  },{get(object,key){if(!Object.prototype.hasOwnProperty.call(object,key))throw Error("PRIVATE_FIXTURE_UNEXPECTED_TOOL "+String(key));return object[key];}});
  const privateG={getJSON:async path=>{
   counts.run_jobs_metadata_reads++;record("private-run-jobs-metadata",{path});
   if(path==="/actions/runs/"+config.spec.run)return clone(observedRun);
   if(path==="/actions/runs/"+config.spec.run+"/jobs?per_page=100")return {total_count:1,jobs:[clone(observedJob)],PRIVATE_FIXTURE:true};
   throw Error("PRIVATE_FIXTURE_UNEXPECTED_METADATA_PATH");
  }};
  const privateMetadataIO={
   read:async pin=>{
    counts.source_reads++;record("private-admission-source-whole-read",{pin:clone(pin)});
    need(equal(pin,reservationPin)||equal(pin,releasePin),"only private reservation and release may be read");
    const raw=git.get(pin.blob_sha);need(typeof raw==="string"&&sameID(H.identity(raw),pin),"whole private authority identity");return raw;
   },
   json:async(path,value)=>{
    const journalPrefix=root+"journal/capture/";
    need(path===root+"closure.json"||(path.startsWith(journalPrefix)&&/^[0-9]{4}\.json$/.test(path.slice(journalPrefix.length))),"only metadata journal or closure writes");
    const raw=encode(value),pin={path,...H.identity(raw)};
    counts.metadata_CREATES++;await simulatedGitCreate(raw,"metadata-CREATE",path);
    counts.metadata_whole_GETs++;
    const fail=mode==="journal-whole-read-failure"&&path===root+"journal/capture/0001.json";
    const got=await simulatedGitFetch(pin,"metadata-whole-GET",path,fail);
    need(got.structuredContent.content===raw&&sameID(H.identity(got.structuredContent.content),pin),"whole metadata CREATE readback before durable return");
    return pin;
   }
  };
  const capsules=Object.fromEntries(Object.entries(sourcePins).map(([role,pin])=>[role,{pin:clone(pin),raw:capsuleBodies[role]}]));
  const fn=Function(trialRaw+";return executeFixedScalarTwoFunctionIdentityTwelveCaptureOnlyOnce;")();
  const returned=await fn(H,privateMetadataIO,privateG,privateTools,get,put,notify,fixedConfig,capsules,reservationPin,publication);
  check(returned&&fieldset(returned,["pin","value"])&&sameID(H.identity(encode(returned.value)),returned.pin)
   &&returned.pin.path===root+"closure.json"&&git.get(returned.pin.blob_sha)===encode(returned.value),"complete returned metadata closure and whole persisted bytes");
  check(counts.source_reads===2&&counts.run_jobs_metadata_reads===2,"both whole authority reads and exact fresh run/jobs requests occurred");
  check(counts.original_log_GETs===1&&Object.is(get(keys.original_log_GETs),1),"sole original endpoint entered once after original counter increment");
  check(Object.is(get(keys.entry_calls),0)&&returned.value.bound_entry_calls===0&&returned.value.saver_calls===0
   &&returned.value.combined_entry_status==="NOT_CALLED","entry and saver remain zero and explicitly NOT_CALLED");
  const neverKeys=["entry_attempt","reader_pin_journal","entry_intent","entry_return","entry_return_pin"];
  check(neverKeys.every(role=>get(keys[role])===undefined),"all five original entry-related state keys remain absent");
  check(equal(get(keys.reservation_publication),publication)&&equal(get(keys.closure),returned.value)
   &&equal(get(keys.closure_pin),returned.pin),"original publication and original closure keys retain exact metadata");
  const captureAttempt=get(keys.capture_attempt),journal=get(keys.capture_pin_journal);
  check(captureAttempt&&captureAttempt.status.startsWith("CLOSED")&&captureAttempt.original_GETs===1
   &&captureAttempt.entry_calls===0&&Array.isArray(journal),"same original capture attempt is permanently closed");
  const sharedPrefix=keys.original_log_GETs.slice(0,-"original_log_GETs".length);
  check([...state.keys()].filter(k=>k.startsWith(sharedPrefix)).every(k=>Object.values(keys).includes(k)),"no alternate target key family introduced");
  check(!JSON.stringify([...state.values()]).includes(terminalMarker),"raw fixture terminal never enters target metadata state");
  const jobKey=String(config.spec.run)+":"+String(config.spec.job);
  check(get("R309:JobLogGETStops").includes(jobKey)&&get("R309:JobCaptureIntent:"+jobKey),"legacy exact-job stop and intent remain installed");
  check(get("R309:JobCaptureResponse:"+jobKey)?.raw_body_cache_omitted===true,"fixed 71a blocks original response storage");
  const physical=events.filter(e=>e.kind==="physical-pin-notified");
  check(physical.length===journal.length&&physical.every((e,n)=>e.physical_ordinal===n
   &&equal(e.pin,journal[n].event.pin)),"every sealed physical path was synchronously notified and appended to the same journal");
  for(let n=0;n<journal.length;n++){
   const row=journal[n],pin=row.event.pin,notified=physical[n];
   const create=events.find(e=>e.kind==="capture-original-CREATE"&&sameID(e.identity,pin));
   const journalPath=root+"journal/capture/"+String(n).padStart(4,"0")+".json";
   const jcreate=events.find(e=>e.kind==="metadata-CREATE"&&e.path===journalPath);
   const jget=events.find(e=>e.kind==="metadata-whole-GET"&&e.path===journalPath);
   const durable=events.find(e=>e.kind==="durable-journal-notified"&&e.physical_ordinal===n);
   const originalGet=events.find(e=>e.kind==="capture-original-whole-GET"&&e.blob_sha===pin.blob_sha);
   check(create&&create.ordinal<notified.ordinal&&notified.ordinal<jcreate.ordinal&&jcreate.ordinal<jget.ordinal,
    "physical "+n+" is notified before its serialized journal CREATE and whole GET");
   if(mode==="journal-whole-read-failure"&&n===1){
    check(row.status==="PIN_SEALED_JOURNAL_PENDING"&&row.journal===null&&!durable&&!originalGet,
     "failed journal whole read prevents durable acknowledgment and original whole GET");
   }else{
    check(row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&durable&&originalGet
     &&jget.ordinal<durable.ordinal&&durable.ordinal<originalGet.ordinal,
     "physical "+n+" original whole GET occurs only after durable journal acknowledgment");
    const jvalue=JSON.parse(git.get(row.journal.blob_sha));
    check(jvalue.ordinal===n&&equal(jvalue.event.pin,pin)&&equal(jvalue.previous,n===0?null:journal[n-1].journal)
     &&sameID(H.identity(encode(jvalue)),row.journal),"physical "+n+" has a complete linked journal identity");
   }
  }
  const closeNotice=events.find(e=>e.kind==="target-closed-before-closure-persistence");
  const closeCreate=events.find(e=>e.kind==="metadata-CREATE"&&e.path===root+"closure.json");
  check(closeNotice&&closeCreate&&closeNotice.ordinal<closeCreate.ordinal,"same target is closed and notified before closure persistence");
  const projection=returned.value.capture_metadata_projection;
  if(mode==="journal-whole-read-failure"){
   check(returned.value.status==="CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY"&&projection===null
    &&String(returned.value.error).includes("PRIVATE_FIXTURE_JOURNAL_WHOLE_GET_FAILURE"),
    "journal failure is retained as incomplete closure without fabricated capture return");
   check(physical.length===2&&counts.capture_CREATES===2&&counts.capture_whole_GETs===1
    &&counts.metadata_whole_GET_failures===1,"journal failure stops after two actual mock physical CREATEs and one successful original whole GET");
   check(get(keys.capture_return)===undefined&&returned.value.capture_pin_journal.durable_journal_count===1,
    "failed capture does not synthesize a returned capture or second durable journal");
  }else{
   check(projection&&fieldset(projection,["schema","capture","status","terminal_storage_bootstrap",
    "physical_pin_count","original_failure_step_count","complete_original_capture_return",
    "complete_capture_metadata_authority","qualification_granted"]),"exact metadata projection fieldset without opaque return values");
   check(projection.complete_original_capture_return===false&&projection.qualification_granted===false
    &&equal(projection.complete_capture_metadata_authority,projection.capture)
    &&equal(get(keys.capture_return),projection),"projection links full saved capture authority and grants no qualification");
   const capture=JSON.parse(git.get(projection.capture.blob_sha));
   check(capture.log_GET_count===1&&capture.status===projection.status&&capture.qualification_claimed===false,
    "whole saved capture.json retains original metadata and one-GET count");
   const wrapper=JSON.parse(git.get(capture.wrapper.pin.blob_sha));
   if(mode==="complete-four-originals"){
    check(physical.length===4&&equal(physical.map(e=>e.pin.path),[
     config.spec.prefix+"capture-intent.json",config.spec.prefix+"complete-tool-response.json",
     config.spec.prefix+"complete-terminal.txt",config.spec.prefix+"capture.json"]),"complete small capture preserves exactly four original paths in source order");
    check(projection.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"
     &&fieldset(projection.terminal_storage_bootstrap,["identity","storage","bootstrap","physical_parts"])
     &&projection.terminal_storage_bootstrap.storage==="whole-file"&&projection.terminal_storage_bootstrap.physical_parts===1,
     "complete terminal projection exposes only original identity and physical bootstrap");
    check(wrapper.structuredContent.content===terminal&&git.get(capture.terminal.pin.blob_sha)===terminal
     &&sameID(capture.terminal.identity,H.identity(terminal)),"exact PRIVATE_FIXTURE terminal and full wrapper retained unchanged");
    check(counts.capture_CREATES===4&&counts.capture_whole_GETs===4&&counts.metadata_CREATES===5&&counts.metadata_whole_GETs===5,
     "four physical captures, four journals and one closure are completely read back");
    check(get("R309:JobTerminalRaw:"+jobKey)?.raw_body_cache_omitted===true,"fixed 71a blocks original terminal storage");
   }else{
    check(physical.length===3&&projection.status==="TRANSPORT_STOP_NO_QUALIFICATION"
     &&projection.terminal_storage_bootstrap===null&&capture.terminal===null,
     "transport stop preserves three available originals without synthesizing a terminal");
    check(wrapper.isError===true&&wrapper.transport_error==="Error: PRIVATE_FIXTURE_LOG_TRANSPORT_FAILURE"
     &&typeof capture.transport_stop_reason==="string","complete transport failure wrapper and reason remain preserved");
    check(!physical.some(e=>e.pin.path===config.spec.prefix+"complete-terminal.txt")
     &&get("R309:JobTerminalRaw:"+jobKey)===undefined,"no missing terminal carrier or raw-body state fabricated");
   }
   check(returned.value.status==="CLOSED_CAPTURE_ONLY_NO_REPLAY"&&returned.value.error===null
    &&returned.value.capture_availability_is_not_finite_PASS===true,"normal capture completion closes target without any finite-result claim");
  }
  const beforeBlocked=clone(counts),beforeEvents=events.length;
  let blocked=null;
  try{await fn(H,privateMetadataIO,privateG,privateTools,get,put,notify,fixedConfig,capsules,reservationPin,publication);}
  catch(e){blocked=String(e);}
  check(blocked&&blocked.includes("unconditional stop")&&equal(counts,beforeBlocked)&&events.length===beforeEvents,
   "same private closed target rejects re-entry before any further read, write, notification or endpoint");
  check(returned.value.read_only_validation.finite_result===null&&returned.value.native_qualification===false
   &&returned.value.numerical_qualification===false&&returned.value.production_SOURCE_qualification===false,
   "all qualification remains absent pending separate saved-original assessment");
  cases.push({mode,pass:checks.every(c=>c.pass),checks,counts,
   closure_status:returned.value.status,capture_status:projection?.status||null,
   original_target_state_keys:Object.fromEntries(Object.entries(keys).map(([role,key])=>[role,{key,present:state.has(key)}])),
   physical_paths:physical.map(e=>e.pin.path),journal_durable_count:returned.value.capture_pin_journal.durable_journal_count,
   event_trace:events,
   reentry_blocked_before_IO:true,actual_original_or_target_access:false,
   fixture_raw_not_returned:true});
 }
 return {schema:"heptatorch.scalar-source.two-function-identity-reuse.capture-only.private-end-to-end.v1",
  status:cases.every(c=>c.pass)?"PASS_THREE_PRIVATE_RUNTIME_PATHS_ONLY":"FAIL_PRIVATE_RUNTIME_PATH",
  source:source.pin,source_capsules:sourcePins,case_count:cases.length,cases,
  actual_global_state_reads:0,actual_global_state_writes:0,real_provider_calls:0,
  actual_original_log_GETs:0,actual_entry_calls:0,actual_saver_calls:0,
  real_71a_and_dd7_functions_used_with_private_capabilities:true,
  private_bound_copy_is_not_new_release_or_actual_permission:true,
  production_finite_output_read:false,qualification_granted:false,
  limitations:["Only three small whole-file private capture paths; no multipart performance or quota claim.",
   "Mock Git and metadata persistence exercise the source order but do not prove hosted transport durability or current root state.",
   "The three blocked re-entry checks are admission tests; no second mock original endpoint is dispatched."]};
}
