async function executeFixedPSScopeFiveCaptureOnlyOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-ps-scope-five-capture-only-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"name":"ps-scope-five-finite-51988009880-160739479268","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51988009880,"run_attempt":1,"job_id":160739479268,"head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","capture_prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"spec":{"run":51988009880,"job":160739479268,"head":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"handoff":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/HANDOFF.json","blob_sha":"48263a5929e5683bbec2d0fbe7b6bc1bc63794ca","bytes":28471,"sha256":"e11ad1fbf93711fe02557ec823a78ca2b248ded14ba13f800da34a4422676085"},"entry":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/read_and_preserve_capture.js","blob_sha":"ec17bb36a6d35f97cd062438b32faeb106536254","bytes":4023,"sha256":"8c3b6c5ae3f497a369709375e6ef5c2a42a054acac27b42105b5abc4ebbe3f1d"},"persist":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-finite-readback-v1/","readback_authority":{"reader":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/authority-bound-source-v1/read_finite_capture.js","blob_sha":"6cd0c3d128f8a3bf8a91bbd15805cd89c57f5f05","bytes":83907,"sha256":"c9a325cd778bc971d83aeeedb6c9aec792be9a6df0511a8ca269aeb7ea24cd5f"},"input_template":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-readback-v1/input-unbound-template.json","blob_sha":"2e8739274e127cef41240ce93f31e2efba50b876","bytes":10001,"sha256":"b5510cc29972b18e2e7c3d2e95f70b1ab7a2948a6f01ef3d2ace1c079543e9e2"},"bound_input":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/input-pending-capture.json","blob_sha":"4a75764dbb152d2980d2b18409d2e6f9d2d2a0af","bytes":12593,"sha256":"bbe312c149b723838e087f041683d4eba84008846e5c926aa1a5d697b0b154ec"},"saver":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-readback-v1/save_result.js","blob_sha":"42a58fbafd308ba915cacba3f2f8cb95cb5557f6","bytes":9130,"sha256":"910471b4021a82506bbcacb5e24f1c8e8f1f726988fc1d1b41680b0f851d47a3"},"registration":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/registered-target.json","blob_sha":"8913df67ac9b2d8780c24a50862cf90dfb3be61f","bytes":26802,"sha256":"27c1b79f4e6c39d8dc7ec67499b1d7f465abafc47d7f298a533fbc87f05246de"},"source_handoff":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/HANDOFF.json","blob_sha":"48263a5929e5683bbec2d0fbe7b6bc1bc63794ca","bytes":28471,"sha256":"e11ad1fbf93711fe02557ec823a78ca2b248ded14ba13f800da34a4422676085"}},"caller_contract":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"8d4a8a31a7924ce201904c4b1d26f9363dc79f57","bytes":11132,"sha256":"6c93101d2a5afb6c2afa806539b856f9a4186bac5a27bea9bcea6e3794fb5e9f"},"release":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-source-v1/root-first-invocation-release.json","blob_sha":"1d5a680ab0fd317d47483952bb4a73ce32215e2d","bytes":16060,"sha256":"2cf7a3c64d870fee8ba5aabf55bcc552fb9c8e25d1ef253bbe31fb1d9701a7d3"},"counterKeys":["PSScopeFiveFinite:51988009880:160739479268:original_log_GETs","PSScopeFiveFinite:51988009880:160739479268:entry_calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/read_and_preserve_capture.js","blob_sha":"ec17bb36a6d35f97cd062438b32faeb106536254","bytes":4023,"sha256":"8c3b6c5ae3f497a369709375e6ef5c2a42a054acac27b42105b5abc4ebbe3f1d"}};
 const FIXED_READBACK_AUTHORITY=FIXED_CONFIG.readback_authority;
 const PARENT_RELEASE=null;
 const PARENT_INTENT=null;
 const CONTROLLER_MODE="CAPTURE_ONLY_NO_ENTRY";
 const KEYS={"original_log_GETs":"PSScopeFiveFinite:51988009880:160739479268:original_log_GETs","entry_calls":"PSScopeFiveFinite:51988009880:160739479268:entry_calls","capture_attempt":"PSScopeFiveFinite:51988009880:160739479268:capture-attempt","entry_attempt":"PSScopeFiveFinite:51988009880:160739479268:entry-attempt","capture_pin_journal":"PSScopeFiveFinite:51988009880:160739479268:capture-pin-journal","reader_pin_journal":"PSScopeFiveFinite:51988009880:160739479268:reader-pin-journal","capture_return":"PSScopeFiveFinite:51988009880:160739479268:capture-return","entry_intent":"PSScopeFiveFinite:51988009880:160739479268:entry-intent","entry_return":"PSScopeFiveFinite:51988009880:160739479268:entry-return","entry_return_pin":"PSScopeFiveFinite:51988009880:160739479268:entry-return-pin","closure":"PSScopeFiveFinite:51988009880:160739479268:closure","closure_pin":"PSScopeFiveFinite:51988009880:160739479268:closure-pin","reservation_publication":"PSScopeFiveFinite:51988009880:160739479268:reservation-publication"};
 const root="continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-v1/";
 const captureKey=KEYS.capture_attempt,entryKey=KEYS.entry_attempt;
 const journalKeys={capture:KEYS.capture_pin_journal,entry:KEYS.reader_pin_journal};
 const jobKey=String(FIXED_CONFIG.spec.run)+":"+String(FIXED_CONFIG.spec.job);
 const definedStateKeys=[KEYS.capture_attempt,KEYS.entry_attempt,KEYS.capture_pin_journal,KEYS.reader_pin_journal,KEYS.capture_return,KEYS.entry_intent,KEYS.entry_return,KEYS.entry_return_pin,KEYS.closure,KEYS.closure_pin];
 function completePin(pin){
  return !!pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"])&&typeof pin.path==="string"&&pin.path.startsWith("continuation/")&&!pin.path.includes("\\")&&pin.path.split("/").every(s=>s!==""&&s!=="."&&s!=="..")&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&!Object.is(pin.bytes,-0);
 }
 function requireFreshCallerState(){
  need(definedStateKeys.every(k=>load(k)===undefined),"any defined prior attempt, journal, return, intent or closure is an unconditional stop");
  need(config.counterKeys.every(k=>Object.is(load(k),0)),"both existing counters must be exact positive zero; undefined and negative zero cannot be initialized or reset here");
 }
 function requireFreshTransportState(){
  const runStops=load("R92:LogGETStops"),jobStops=load("R309:JobLogGETStops");
  need(runStops===undefined||Array.isArray(runStops),"R92 stop list must be absent or an original array");
  need(jobStops===undefined||Array.isArray(jobStops),"R309 stop list must be absent or an original array");
  need(!(runStops||[]).some(x=>String(x)===String(config.spec.run)),"R92 exact run is already closed");
  need(!(jobStops||[]).some(x=>String(x)===jobKey),"R309 exact job is already reserved or closed");
  need(["R309:JobCapture:","R309:JobCaptureIntent:","R309:JobCaptureResponse:","R309:JobTerminalRaw:"].every(prefix=>load(prefix+jobKey)===undefined),"any defined exact-job R309 capture, intent, response or terminal is an unconditional stop");
 }
 need(same(config,FIXED_CONFIG),"the single complete fixed config including all10 target and all6 spec fields");
 need(FIXED_CONFIG.release!==null,"UNBOUND: a future exact published collector invocation release must first be bound into reviewed SOURCE; no actual call is authorized");
 need(completePin(FIXED_CONFIG.release),"bound collector invocation release must be a complete fixed pin");
 need(completePin(FIXED_CONFIG.caller_contract)&&completePin(FIXED_READBACK_AUTHORITY.bound_input)&&completePin(FIXED_CONFIG.handoff)&&completePin(FIXED_CONFIG.entry)&&same(FIXED_SOURCE_PINS.entry,FIXED_CONFIG.entry)&&typeof FIXED_CONFIG.persist==="string"&&FIXED_CONFIG.persist.startsWith("continuation/")&&FIXED_CONFIG.persist.endsWith("/"),"UNBOUND: exact first-target caller contract and complete actual PS5 finite collector bindings must be fixed before invocation");
 need(publication&&typeof publication.commit==="string"&&/^[0-9a-f]{40}$/.test(publication.commit)&&same(load(KEYS.reservation_publication),publication),"complete root publication proof at the sole new-target publication key");
 need(completePin(reservationPin)&&reservationPin.path===root+"root-durable-once-intent.json"&&same(publication.reservation,reservationPin),"publication must bind the complete exact durable reservation pin");
 requireFreshCallerState();
 requireFreshTransportState();
 const reservationRaw=await metadataIO.read(reservationPin);
 need(typeof reservationRaw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(reservationRaw)[k]===reservationPin[k]),"whole durable reservation identity");
 const reservation=JSON.parse(reservationRaw);
 need(reservation.maximum_original_log_GETs===1&&Object.is(reservation.maximum_bound_entry_calls,0)&&Object.is(reservation.previous_durable_counts?.original_log_GETs,0)&&Object.is(reservation.previous_durable_counts?.entry_calls,0),"explicit fresh one-GET and zero-entry budgets");
 need(reservation.controller_mode===CONTROLLER_MODE&&same(reservation.new_state_keys,KEYS)&&reservation.parent_release===null&&reservation.supersedes_unentered_parent_intent===null&&same(reservation.caller_contract,FIXED_CONFIG.caller_contract)&&same(reservation.preserved_finite_readback_authority,FIXED_READBACK_AUTHORITY),"same thirteen registered keys, strict first-invocation null parents and complete PS5 finite readback authority");
 need(same(reservation.target,config.target)&&same(reservation.spec,config.spec)&&same(reservation.fixed_config,config)&&same(reservation.release,config.release),"complete reserved target/spec/config/release");
 need(same(reservation.fixed_sources,FIXED_SOURCE_PINS)&&same(Object.keys(sources).sort(),Object.keys(FIXED_SOURCE_PINS).sort()),"exact reserved SOURCE capsule roles and full pins");
 const observation=reservation.completed_observation,observedRun=observation.run,observedJob=observation.selected_job;
 need(observedRun&&observedJob&&observedRun.status==="completed"&&observedJob.status==="completed","root requires both completed");
 need(observedRun.id===config.target.run_id&&observedRun.head_sha===config.target.head_sha&&observedRun.run_attempt===config.target.run_attempt&&observedRun.path===config.target.workflow_path&&observedRun.name===config.target.workflow_name&&observedRun.head_branch===config.target.ref.slice("refs/heads/".length)&&observedRun.event==="push"&&observedJob.id===config.target.job_id&&observedJob.run_id===config.target.run_id&&observedJob.head_sha===config.target.head_sha&&observedJob.run_attempt===config.target.run_attempt&&observedJob.name===config.target.job_name&&observedJob.workflow_name===config.target.workflow_name&&Array.isArray(observedJob.steps),"complete observed actual target; success is decided by the original full reader");
 for(const [key,source]of Object.entries(sources))need(source&&same(Object.keys(source).sort(),["pin","raw"])&&same(source.pin,FIXED_SOURCE_PINS[key])&&typeof source.raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source capsule "+key);
 requireFreshCallerState();
 requireFreshTransportState();
 need(same(load(KEYS.reservation_publication),publication),"publication proof remains unchanged after the durable reservation read");
 const releaseRaw=await metadataIO.read(config.release);
 need(typeof releaseRaw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(releaseRaw)[k]===config.release[k]),"whole capture-only release identity");
 const release=JSON.parse(releaseRaw);
 need(release.schema==="heptatorch.ps-scope-five.capture-only-release.v1"&&release.status==="APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION"&&release.controller_mode===CONTROLLER_MODE&&release.maximum_original_log_GETs===1&&Object.is(release.maximum_bound_entry_calls,0)&&release.close_target_after_capture===true&&release.saved_capture_read_and_preserve_required===true&&release.read_only_validation_required===true&&release.actual_finite_result===null,"new exact PS5 finite capture-only authorization and required separate complete-original preservation; canonical activation alone cannot authorize this controller");
 need(same(release.target,config.target)&&same(release.spec,config.spec)&&same(release.fixed_sources,FIXED_SOURCE_PINS)&&same(release.state_keys,KEYS)&&release.parent_release===null&&release.supersedes_unentered_parent_intent===null&&same(release.caller_contract,FIXED_CONFIG.caller_contract)&&same(release.preserved_finite_readback_authority,FIXED_READBACK_AUTHORITY),"complete PS5 capture-only release target, sources, first-invocation keys and unchanged readback authority");
 need(release.native_qualification===false&&release.numerical_qualification===false&&release.production_SOURCE_qualification===false&&same(publication.release,config.release),"published release grants capture only and no qualification");
 requireFreshCallerState();
 requireFreshTransportState();
 need(same(load(KEYS.reservation_publication),publication),"publication proof remains unchanged after the capture-only release read");
 store(captureKey,{status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1});
 notify({root_actual_call_reserved:reservationPin,target:config.target,original_GET_limit:1,entry_limit:0,entry_status:"NOT_CALLED",controller_mode:CONTROLLER_MODE});
 const pending={capture:Promise.resolve(),entry:Promise.resolve()},lastJournal={capture:null,entry:null};
 function onSeal(phase,event){
  need(phase==="capture"&&event?.kind==="original-capture-physical-pin"&&completePin(event.pin),"only complete fixed capture physical-pin events; entry journaling is forbidden");
  need(event&&Object.keys(event).every(k=>["schema","kind","pin"].includes(k))&&typeof event.kind==="string"&&event.pin,"metadata-only sealed pin event");
  const pin=event.pin;
  need(typeof pin.path==="string"&&pin.path.startsWith(phase==="capture"?config.spec.prefix:config.persist)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"exact journaled output scope");
  const list=load(journalKeys[phase])||[],ordinal=list.length;
  need(!list.some(row=>row.event.pin.path===pin.path),"one sealed occurrence per physical capture path; identical blobs at distinct paths remain valid");
  const row={ordinal,event,status:"PIN_SEALED_JOURNAL_PENDING",journal:null};
  store(journalKeys[phase],[...list,row]);
  notify({sealed_original_pin:pin,phase,ordinal});
  const task=pending[phase].then(async()=>{
   const journal={schema:"heptatorch.root-actual-sealed-pin-journal.v1",reservation:reservationPin,target:config.target,phase,ordinal,previous:lastJournal[phase],event,raw_evidence_cached:false,original_blob_readback_not_yet_performed:true};
   const jp=await metadataIO.json(root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json",journal);
   need(completePin(jp)&&jp.path===root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(journal,null,2)+"\n")[k]===jp[k]),"complete exact durable pin-journal path and metadata identities");
   lastJournal[phase]=jp;
   const rows=load(journalKeys[phase])||[];
   rows[ordinal]={...rows[ordinal],status:"JOURNAL_DURABLE_BEFORE_ORIGINAL_GET",journal:jp};
   store(journalKeys[phase],rows);notify({sealed_pin_journal:jp,phase,ordinal});
   return jp;
  });
  pending[phase]=task;return task;
 }
 function entryNeverCalled(){
  need(Object.is(load(KEYS.entry_calls),0)&&[KEYS.entry_attempt,KEYS.reader_pin_journal,KEYS.entry_intent,KEYS.entry_return,KEYS.entry_return_pin].every(k=>load(k)===undefined),"combined entry and saver remain NOT_CALLED under the original keys");
 }
 function journaled(pin){
  return completePin(pin)&&(load(journalKeys.capture)||[]).some(row=>row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&same(row.event.pin,pin));
 }
 function terminalProjection(value){
  if(value===null)return null;
  need(value&&same(Object.keys(value.identity||{}).sort(),["blob_sha","bytes","sha256"])&&completePin({path:config.spec.prefix+"complete-terminal.txt",...value.identity}),"complete terminal logical identity");
  if(value.storage==="whole-file"){
   need(same(Object.keys(value).sort(),["identity","pin","storage"])&&value.pin.path===config.spec.prefix+"complete-terminal.txt"&&journaled(value.pin)&&["blob_sha","bytes","sha256"].every(k=>value.identity[k]===value.pin[k]),"whole terminal carrier is its exact journaled physical original");
   return {identity:value.identity,storage:value.storage,bootstrap:value.pin,physical_parts:1};
  }
  need(value.storage==="complete-UTF8-parts"&&same(Object.keys(value).sort(),["identity","manifest","parts","storage"])&&value.manifest.path===config.spec.prefix+"complete-terminal.txt.complete-manifest.json"&&journaled(value.manifest)&&Array.isArray(value.parts)&&value.parts.length>0,"complete terminal multipart bootstrap");
  let offset=0;
  for(let n=0;n<value.parts.length;n++){
   const row=value.parts[n];
   need(row&&same(Object.keys(row).sort(),["byte_offset","ordinal","pin"])&&row.ordinal===n&&row.byte_offset===offset&&row.pin.path===config.spec.prefix+"complete-terminal.txt.parts/"+String(n).padStart(4,"0")+".txt"&&row.pin.bytes>0&&row.pin.bytes<=400000&&journaled(row.pin),"all ordered terminal physical parts retain their exact paths and identities");
   offset+=row.pin.bytes;need(Number.isSafeInteger(offset),"bounded exact terminal byte offset");
  }
  need(offset===value.identity.bytes,"all terminal part byte lengths match its original complete identity");
  return {identity:value.identity,storage:value.storage,bootstrap:value.manifest,physical_parts:value.parts.length,complete_parts_manifest_required_for_readback:true};
 }
 function captureProjection(value){
  need(value&&same(Object.keys(value).sort(),["capture","original_failure_steps","pin_count","status","terminal"])&&value.reused!==true&&value.capture.path===config.spec.prefix+"capture.json"&&journaled(value.capture),"fresh fixed capture return with no opaque body fields");
  need(["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(value.status)&&Number.isSafeInteger(value.pin_count)&&value.pin_count>=3&&Array.isArray(value.original_failure_steps),"fixed capture metadata shape");
  const rows=load(journalKeys.capture)||[];
  need(rows.length===value.pin_count&&rows.every((row,n)=>row.ordinal===n&&row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&completePin(row.journal)),"every returned physical capture path has its own durable journal");
  need(rows.some(row=>row.event.pin.path===config.spec.prefix+"capture-intent.json")&&rows.some(row=>[config.spec.prefix+"complete-tool-response.json",config.spec.prefix+"complete-tool-response.json.complete-manifest.json"].includes(row.event.pin.path)),"complete intent and tool-response bootstrap are retained");
  const terminal=terminalProjection(value.terminal);
  need((value.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION")===!!terminal,"terminal availability never upgrades a transport stop");
  return {schema:"heptatorch.ps-scope-five.capture-only.return-metadata-projection.v1",capture:value.capture,status:value.status,terminal_storage_bootstrap:terminal,physical_pin_count:value.pin_count,original_failure_step_count:value.original_failure_steps.length,complete_original_capture_return:false,complete_capture_metadata_authority:value.capture,qualification_granted:false};
 }
 let bareIO=null,capture=null,error=null;
 try{
  const createIO=Function(sources.noCacheIO.raw+";return createReferenceArtifactNoCacheIO;")();
  const createStore=Function(sources.noCacheIO.raw+";return createReferenceArtifactMetadataOnlyCaptureStore;")();
  bareIO=createIO(H,{fetch:a=>tools.mcp__codex_apps__github_fetch_blob(a),create:a=>tools.mcp__codex_apps__github_create_blob(a)},{write_prefixes:[config.spec.prefix]});
  need(bareIO.evidence_cache_policy.raw_body_cache_bytes===0&&bareIO.evidence_cache_policy.functions_store_evidence_bodies===false,"fixed no-cache IO policy");
  const metadataStore=createStore(load,store),captureIO=bareIO.forCapture(e=>onSeal("capture",e));
  const fetchLog=async args=>{
   entryNeverCalled();
   need(Object.is(load(config.counterKeys[0]),0),"sole original log GET counter remains exact positive zero");
   need(args.repo_full_name===config.target.repository&&args.job_id===config.spec.job,"fixed original log endpoint");
   store(config.counterKeys[0],1);
   notify({original_log_GET_entered_once:true,run:config.spec.run,job:config.spec.job});
   return await tools.mcp__codex_apps__github_fetch_workflow_job_logs(args);
  };
  const captureFactory=Function(sources.captureFactory.raw+";return createCompletedJobCaptureFactory;")();
  const returned=await captureFactory(H,captureIO,G,fetchLog,metadataStore.load,metadataStore.store,[config.spec],notify)(config.spec);
  entryNeverCalled();
  need(load(config.counterKeys[0])===1,"exactly one original log GET entered in this completed capture attempt");
  capture=captureProjection(returned);
  store(KEYS.capture_return,capture);
  store(captureKey,{status:"CLOSED_CAPTURE_ONLY_NO_REPLAY",reservation:reservationPin,capture:capture.capture,original_GETs:load(config.counterKeys[0]),entry_calls:0,entry_status:"NOT_CALLED"});
 }catch(e){
  error=String(e?.stack||e);
  store(captureKey,{status:"CLOSED_NO_REPLAY",reservation:reservationPin,capture:capture?.capture||null,original_GETs:load(config.counterKeys[0]),entry_status:"NOT_CALLED",error});
  notify({root_actual_once_stopped:true,controller_mode:CONTROLLER_MODE,run:config.spec.run,job:config.spec.job,error});
 }
 const settled=await Promise.allSettled([pending.capture]);
 if(settled[0].status==="rejected"&&!error)error="capture pin journal did not complete; CLOSED_NO_REPLAY";
 let entryStatus="NOT_CALLED";
 try{entryNeverCalled();}catch(e){entryStatus="UNEXPECTED_ENTRY_STATE_NO_REPLAY";if(!error)error=String(e?.stack||e);}
 const rows=load(journalKeys.capture)||[];
 const closure={
  schema:"heptatorch.ps-scope-five.root-capture-only-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_CAPTURE_ONLY_NO_REPLAY",
  controller_mode:CONTROLLER_MODE,target:config.target,reservation:reservationPin,reservation_publication:publication,
  parent_release:PARENT_RELEASE,supersedes_unentered_parent_intent:PARENT_INTENT,release:config.release,
  capture_metadata_projection:capture,complete_original_entry_return:false,
  combined_entry_status:entryStatus,entry_intent:null,entry_return:null,entry_result:null,
  original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),saver_calls:0,
  capture_pin_journal:{prefix:root+"journal/capture/",physical_pin_count:rows.length,durable_journal_count:rows.filter(row=>row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET").length,last:lastJournal.capture},
  reader_pin_journal:[],no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  saved_capture_processing:{status:"PENDING_SEPARATE_AUTHORIZED_READ_AND_PRESERVE",preserved_finite_readback_authority:FIXED_READBACK_AUTHORITY,frozen_collector_handoff:config.handoff,frozen_saved_consumer_entry_source:sources.entry.pin,same_call_complete_plain_result_to_original_saver_required:true,all_available_original_bodies_persisted_and_journaled_required:true,original_combined_entry_or_saver_replay_allowed:false,read_only_validation_required:true,actual_finite_result:null},
  original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
  capture_availability_is_not_finite_PASS:true,native_qualification:false,numerical_qualification:false,production_SOURCE_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(captureKey,{status:closure.status,reservation:reservationPin,capture:capture?.capture||null,original_GETs:closure.original_log_GETs,entry_calls:closure.bound_entry_calls,entry_status:entryStatus,error});
 store(KEYS.closure,closure);
 notify({capture_only_target_closed:true,status:closure.status,capture:capture?.capture||null,journal_tail:lastJournal.capture,physical_pin_count:rows.length,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls,entry_status:entryStatus});
 const pin=await metadataIO.json(root+"closure.json",closure);
 need(completePin(pin)&&pin.path===root+"closure.json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(closure,null,2)+"\n")[k]===pin[k]),"complete capture-only closure pin and metadata identities");
 store(KEYS.closure_pin,pin);notify({actual_capture_only_closure:pin,status:closure.status,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls,entry_status:entryStatus});
 return {pin,value:closure};
}
