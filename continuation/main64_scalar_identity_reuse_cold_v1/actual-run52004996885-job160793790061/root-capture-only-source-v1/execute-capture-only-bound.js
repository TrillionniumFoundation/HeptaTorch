async function executeFixedScalarIdentityReuseProductionCaptureOnlyOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-scalar-identity-reuse-production-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"name":"scalar-identity-reuse-production-52004996885-160793790061","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":52004996885,"run_attempt":1,"job_id":160793790061,"head_sha":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"},"spec":{"run":52004996885,"job":160793790061,"head":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"},"handoff":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/HANDOFF.json","blob_sha":"3e0839ccf4b42ef0c228117964e3031aa771af49","bytes":80546,"sha256":"18092123423f1b69ef71dcd40758cc93ce50a877b1ebbbc49bf26a3fccbfa53a"},"entry":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/read_and_preserve_capture.js","blob_sha":"d7f49490d9db36106fba7c0ddb8f11f6a0bee9ef","bytes":19446,"sha256":"e09b7d2986cc4c444968100abe90746c7243e8bde240b4b779d6ff814babd3d6"},"persist":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-original-readback-v1/","readback_authority":{"future_binding_plan":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/future-actual-binding-plan.json","blob_sha":"907e846c665fcb9fbf969e6250d5e6a3d496592d","bytes":5074,"sha256":"7cfc23b3e4ccf708a168ae4c1c6a05d412fe2bb70b6a07ea3169586628f4901e"},"reader":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/read_capture.js","blob_sha":"e4494db2d7462dea71e3ee3fd7986b15101c5558","bytes":73252,"sha256":"277cebae388617d5825edae7988418acd8da40a1e0ccdfdf8d039c337144ad19"},"input_template":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/input-template.json","blob_sha":"424c952cd116cfd11fa70dc8ccde02bdd318ebb0","bytes":42736,"sha256":"3f4406e2dbcd2598dd3958bcc17299dc923656261ef22f173d62ac8a17eb0232"},"bound_input":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/input-pending-capture.json","blob_sha":"811419b95deb1e44e1b26f1608cab21148b409ec","bytes":53789,"sha256":"87e6329d95bcb7e3b65da8cf9860f4c98b38478f5a30b7eb9eca016caa68549e"}},"caller_contract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"13e553e2907d6ddac4e0b8566451588dd48b0bd5","bytes":7851,"sha256":"a974c05d45f23c4e04b5b6c12fb5ba1e1a67c05331d09dab095dce7d390257d4"},"release":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/root-first-invocation-release.json","blob_sha":"92f7e2cef55afe90a599ca1ea2f7c5385c7db4e1","bytes":13449,"sha256":"c9d24669fa46a23585604dce33d857dea4226c03e29d8134c84e66f3f48e61d9"},"counterKeys":["ScalarIdentityReuseProduction:52004996885:160793790061:original_log_GETs","ScalarIdentityReuseProduction:52004996885:160793790061:entry_calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/read_and_preserve_capture.js","blob_sha":"d7f49490d9db36106fba7c0ddb8f11f6a0bee9ef","bytes":19446,"sha256":"e09b7d2986cc4c444968100abe90746c7243e8bde240b4b779d6ff814babd3d6"}};
 const FIXED_READBACK_AUTHORITY=FIXED_CONFIG.readback_authority;
 const PARENT_RELEASE=null;
 const PARENT_INTENT=null;
 const CONTROLLER_MODE="CAPTURE_ONLY_NO_ENTRY";
 const KEYS={"original_log_GETs":"ScalarIdentityReuseProduction:52004996885:160793790061:original_log_GETs","entry_calls":"ScalarIdentityReuseProduction:52004996885:160793790061:entry_calls","capture_attempt":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-attempt","entry_attempt":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-attempt","capture_pin_journal":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-pin-journal","reader_pin_journal":"ScalarIdentityReuseProduction:52004996885:160793790061:reader-pin-journal","capture_return":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-return","entry_intent":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-intent","entry_return":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-return","entry_return_pin":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-return-pin","closure":"ScalarIdentityReuseProduction:52004996885:160793790061:closure","closure_pin":"ScalarIdentityReuseProduction:52004996885:160793790061:closure-pin","reservation_publication":"ScalarIdentityReuseProduction:52004996885:160793790061:reservation-publication"};
 const root="continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-v1/";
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
 need(completePin(FIXED_CONFIG.caller_contract)&&completePin(FIXED_READBACK_AUTHORITY.bound_input)&&completePin(FIXED_CONFIG.handoff)&&completePin(FIXED_CONFIG.entry)&&same(FIXED_SOURCE_PINS.entry,FIXED_CONFIG.entry)&&typeof FIXED_CONFIG.persist==="string"&&FIXED_CONFIG.persist.startsWith("continuation/")&&FIXED_CONFIG.persist.endsWith("/"),"UNBOUND: exact first-target caller contract and complete actual production collector bindings must be fixed before invocation");
 need(publication&&typeof publication.commit==="string"&&/^[0-9a-f]{40}$/.test(publication.commit)&&same(load(KEYS.reservation_publication),publication),"complete root publication proof at the sole new-target publication key");
 need(completePin(reservationPin)&&reservationPin.path===root+"root-durable-once-intent.json"&&same(publication.reservation,reservationPin),"publication must bind the complete exact durable reservation pin");
 requireFreshCallerState();
 requireFreshTransportState();
 const reservationRaw=await metadataIO.read(reservationPin);
 need(typeof reservationRaw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(reservationRaw)[k]===reservationPin[k]),"whole durable reservation identity");
 const reservation=JSON.parse(reservationRaw);
 need(reservation.maximum_original_log_GETs===1&&Object.is(reservation.maximum_bound_entry_calls,0)&&Object.is(reservation.previous_durable_counts?.original_log_GETs,0)&&Object.is(reservation.previous_durable_counts?.entry_calls,0),"explicit fresh one-GET and zero-entry budgets");
 need(reservation.controller_mode===CONTROLLER_MODE&&same(reservation.new_state_keys,KEYS)&&reservation.parent_release===null&&reservation.supersedes_unentered_parent_intent===null&&same(reservation.caller_contract,FIXED_CONFIG.caller_contract)&&same(reservation.preserved_production_readback_authority,FIXED_READBACK_AUTHORITY),"same thirteen registered keys, strict first-invocation null parents and complete production readback authority");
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
 need(release.schema==="heptatorch.scalar-identity-reuse.production.capture-only-release.v1"&&release.status==="APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION"&&release.controller_mode===CONTROLLER_MODE&&release.maximum_original_log_GETs===1&&Object.is(release.maximum_bound_entry_calls,0)&&release.close_target_after_capture===true&&release.saved_capture_read_and_preserve_required===true&&release.read_only_validation_required===true&&release.actual_production_result===null,"new exact production capture-only authorization and required separate complete-original preservation; canonical activation alone cannot authorize this controller");
 need(same(release.target,config.target)&&same(release.spec,config.spec)&&same(release.fixed_sources,FIXED_SOURCE_PINS)&&same(release.state_keys,KEYS)&&release.parent_release===null&&release.supersedes_unentered_parent_intent===null&&same(release.caller_contract,FIXED_CONFIG.caller_contract)&&same(release.preserved_production_readback_authority,FIXED_READBACK_AUTHORITY),"complete production capture-only release target, sources, first-invocation keys and unchanged readback authority");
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
  return {schema:"heptatorch.scalar-identity-reuse.production.capture-only.return-metadata-projection.v1",capture:value.capture,status:value.status,terminal_storage_bootstrap:terminal,physical_pin_count:value.pin_count,original_failure_step_count:value.original_failure_steps.length,complete_original_capture_return:false,complete_capture_metadata_authority:value.capture,qualification_granted:false};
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
  schema:"heptatorch.scalar-identity-reuse.production.root-capture-only-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_CAPTURE_ONLY_NO_REPLAY",
  controller_mode:CONTROLLER_MODE,target:config.target,reservation:reservationPin,reservation_publication:publication,
  parent_release:PARENT_RELEASE,supersedes_unentered_parent_intent:PARENT_INTENT,release:config.release,
  capture_metadata_projection:capture,complete_original_entry_return:false,
  combined_entry_status:entryStatus,entry_intent:null,entry_return:null,entry_result:null,
  original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),saver_calls:0,
  capture_pin_journal:{prefix:root+"journal/capture/",physical_pin_count:rows.length,durable_journal_count:rows.filter(row=>row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET").length,last:lastJournal.capture},
  reader_pin_journal:[],no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  saved_capture_processing:{status:"PENDING_SEPARATE_AUTHORIZED_READ_AND_PRESERVE",preserved_production_readback_authority:FIXED_READBACK_AUTHORITY,frozen_collector_handoff:config.handoff,frozen_combined_entry_source:sources.entry.pin,getters_consumed_once_in_same_authorized_invocation_required:true,all_complete_original_bodies_persisted_and_journaled_required:true,original_combined_entry_or_saver_replay_allowed:false,read_only_validation_required:true,production_result:null},
  original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
  capture_availability_is_not_production_PASS:true,native_qualification:false,numerical_qualification:false,production_SOURCE_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(captureKey,{status:closure.status,reservation:reservationPin,capture:capture?.capture||null,original_GETs:closure.original_log_GETs,entry_calls:closure.bound_entry_calls,entry_status:entryStatus,error});
 store(KEYS.closure,closure);
 notify({capture_only_target_closed:true,status:closure.status,capture:capture?.capture||null,journal_tail:lastJournal.capture,physical_pin_count:rows.length,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls,entry_status:entryStatus});
 const pin=await metadataIO.json(root+"closure.json",closure);
 need(completePin(pin)&&pin.path===root+"closure.json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(closure,null,2)+"\n")[k]===pin[k]),"complete capture-only closure pin and metadata identities");
 store(KEYS.closure_pin,pin);notify({actual_capture_only_closure:pin,status:closure.status,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls,entry_status:entryStatus});
 return {pin,value:closure};
}
