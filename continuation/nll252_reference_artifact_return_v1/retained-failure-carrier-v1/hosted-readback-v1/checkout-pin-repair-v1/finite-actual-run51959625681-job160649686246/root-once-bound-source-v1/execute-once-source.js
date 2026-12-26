async function executeFixedNewRetainedHostedNodeFiniteOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-new-retained-hosted-node-finite-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"name":"retained-hosted-node-checkout-repair-51959625681-160649686246","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51959625681,"run_attempt":1,"job_id":160649686246,"head_sha":"68f6e83d5ba1c499e72ecac4da4630529e74c4b7","workflow_path":".github/workflows/hia-nll252-retained-hosted-finite.yml","job_name":"retained-hosted-finite","workflow_name":"HIA NLL252 retained carrier HOSTED finite tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/capture/68f6e83d5ba1c499e72ecac4da4630529e74c4b7/160649686246/"},"spec":{"run":51959625681,"job":160649686246,"head":"68f6e83d5ba1c499e72ecac4da4630529e74c4b7","workflow_path":".github/workflows/hia-nll252-retained-hosted-finite.yml","job_name":"retained-hosted-finite","prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/capture/68f6e83d5ba1c499e72ecac4da4630529e74c4b7/160649686246/"},"handoff":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/HANDOFF.json","blob_sha":"9cf3c2745b5b41ae8285bcbb0eb889d334e780d8","bytes":33365,"sha256":"2371b866991c89d4fa70c6d5906bfc3a5bff140e87813b3c7c8e0d789d0be08d"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/read_actual_capture.js","blob_sha":"845a71aff3b13389fceefd9f165041113fb7ab9e","bytes":5894,"sha256":"922bc19913fdc7acc11c3b0f51c6ff8df10ed8e96ae5464d896cf06e5b93722f"},"persist":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/root-finite-readback-v1/","release":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/root-bound-collector-release.json","blob_sha":"e920c15701d4600d65203851fb8279a988c59158","bytes":17853,"sha256":"048ad0cb4be20f1b4fcf29c943614a8d121e1858a5dfc96458ef6145ed7bfb40"},"counterKeys":["NLLRetainedHostedNodeFinite:51959625681:160649686246:original_log_GETs","NLLRetainedHostedNodeFinite:51959625681:160649686246:entry_calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/read_actual_capture.js","blob_sha":"845a71aff3b13389fceefd9f165041113fb7ab9e","bytes":5894,"sha256":"922bc19913fdc7acc11c3b0f51c6ff8df10ed8e96ae5464d896cf06e5b93722f"}};
 const FIXED_ENTRY_INPUT={"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/input-pending-capture.json","blob_sha":"a1dbaa4103ac008f84fc3689863922f5b84f70a2","bytes":13753,"sha256":"6e879e3eac53f68f0a33b607ffa28f1436d4b23b0c9db7d0bb78bffd2002f5e0"};
 const KEYS={"original_log_GETs":"NLLRetainedHostedNodeFinite:51959625681:160649686246:original_log_GETs","entry_calls":"NLLRetainedHostedNodeFinite:51959625681:160649686246:entry_calls","capture_attempt":"NLLRetainedHostedNodeFinite:51959625681:160649686246:capture-attempt","entry_attempt":"NLLRetainedHostedNodeFinite:51959625681:160649686246:entry-attempt","capture_pin_journal":"NLLRetainedHostedNodeFinite:51959625681:160649686246:capture-pin-journal","reader_pin_journal":"NLLRetainedHostedNodeFinite:51959625681:160649686246:reader-pin-journal","capture_return":"NLLRetainedHostedNodeFinite:51959625681:160649686246:capture-return","entry_intent":"NLLRetainedHostedNodeFinite:51959625681:160649686246:entry-intent","entry_return":"NLLRetainedHostedNodeFinite:51959625681:160649686246:entry-return","entry_return_pin":"NLLRetainedHostedNodeFinite:51959625681:160649686246:entry-return-pin","closure":"NLLRetainedHostedNodeFinite:51959625681:160649686246:closure","closure_pin":"NLLRetainedHostedNodeFinite:51959625681:160649686246:closure-pin","reservation_publication":"NLLRetainedHostedNodeFinite:51959625681:160649686246:reservation-publication"};
 const root="continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/checkout-pin-repair-v1/finite-actual-run51959625681-job160649686246/root-once-v1/";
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
 need(publication&&typeof publication.commit==="string"&&/^[0-9a-f]{40}$/.test(publication.commit)&&same(load(KEYS.reservation_publication),publication),"complete root publication proof at the sole new-target publication key");
 need(completePin(reservationPin)&&reservationPin.path===root+"root-durable-once-intent.json"&&same(publication.reservation,reservationPin),"publication must bind the complete exact durable reservation pin");
 requireFreshCallerState();
 requireFreshTransportState();
 const reservationRaw=await metadataIO.read(reservationPin);
 need(typeof reservationRaw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(reservationRaw)[k]===reservationPin[k]),"whole durable reservation identity");
 const reservation=JSON.parse(reservationRaw);
 need(reservation.maximum_original_log_GETs===1&&reservation.maximum_bound_entry_calls===1&&Object.is(reservation.previous_durable_counts?.original_log_GETs,0)&&Object.is(reservation.previous_durable_counts?.entry_calls,0),"explicit fresh one-call budgets");
 need(same(reservation.target,config.target)&&same(reservation.spec,config.spec)&&same(reservation.fixed_config,config)&&same(reservation.release,config.release),"complete reserved target/spec/config/release");
 need(same(reservation.fixed_sources,FIXED_SOURCE_PINS)&&same(Object.keys(sources).sort(),Object.keys(FIXED_SOURCE_PINS).sort()),"exact reserved SOURCE capsule roles and full pins");
 const observation=reservation.completed_observation,observedRun=observation.run,observedJob=observation.selected_job;
 need(observedRun&&observedJob&&observedRun.status==="completed"&&observedJob.status==="completed","root requires both completed");
 need(observedRun.id===config.target.run_id&&observedRun.head_sha===config.target.head_sha&&observedRun.run_attempt===config.target.run_attempt&&observedRun.path===config.target.workflow_path&&observedRun.name===config.target.workflow_name&&observedRun.head_branch===config.target.ref.slice("refs/heads/".length)&&observedRun.event==="push"&&observedJob.id===config.target.job_id&&observedJob.run_id===config.target.run_id&&observedJob.head_sha===config.target.head_sha&&observedJob.run_attempt===config.target.run_attempt&&observedJob.name===config.target.job_name&&observedJob.workflow_name===config.target.workflow_name&&Array.isArray(observedJob.steps),"complete observed actual target; success is decided by the original full reader");
 for(const [key,source]of Object.entries(sources))need(source&&same(Object.keys(source).sort(),["pin","raw"])&&same(source.pin,FIXED_SOURCE_PINS[key])&&typeof source.raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source capsule "+key);
 requireFreshCallerState();
 requireFreshTransportState();
 need(same(load(KEYS.reservation_publication),publication),"publication proof remains unchanged after the durable reservation read");
 store(captureKey,{status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1});
 notify({root_actual_call_reserved:reservationPin,target:config.target,original_GET_limit:1,entry_limit:1});
 const pending={capture:Promise.resolve(),entry:Promise.resolve()},lastJournal={capture:null,entry:null};
 function onSeal(phase,event){
  need(event&&Object.keys(event).every(k=>["schema","kind","pin"].includes(k))&&typeof event.kind==="string"&&event.pin,"metadata-only sealed pin event");
  const pin=event.pin;
  need(typeof pin.path==="string"&&pin.path.startsWith(phase==="capture"?config.spec.prefix:config.persist)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"exact journaled output scope");
  const list=load(journalKeys[phase])||[],ordinal=list.length;
  const row={ordinal,event,status:"PIN_SEALED_JOURNAL_PENDING",journal:null};
  store(journalKeys[phase],[...list,row]);
  notify({sealed_original_pin:pin,phase,ordinal});
  const task=pending[phase].then(async()=>{
   const journal={schema:"heptatorch.root-actual-sealed-pin-journal.v1",reservation:reservationPin,target:config.target,phase,ordinal,previous:lastJournal[phase],event,raw_evidence_cached:false,original_blob_readback_not_yet_performed:true};
   const jp=await metadataIO.json(root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json",journal);
   lastJournal[phase]=jp;
   const rows=load(journalKeys[phase])||[];
   rows[ordinal]={...rows[ordinal],status:"JOURNAL_DURABLE_BEFORE_ORIGINAL_GET",journal:jp};
   store(journalKeys[phase],rows);notify({sealed_pin_journal:jp,phase,ordinal});
   return jp;
  });
  pending[phase]=task;return task;
 }
 let bareIO=null,capture=null,entryResult=null,entryReturn=null,entryIntent=null,error=null;
 try{
  const createIO=Function(sources.noCacheIO.raw+";return createReferenceArtifactNoCacheIO;")();
  const createStore=Function(sources.noCacheIO.raw+";return createReferenceArtifactMetadataOnlyCaptureStore;")();
  bareIO=createIO(H,{fetch:a=>tools.mcp__codex_apps__github_fetch_blob(a),create:a=>tools.mcp__codex_apps__github_create_blob(a)},{write_prefixes:[config.spec.prefix,config.persist]});
  need(bareIO.evidence_cache_policy.raw_body_cache_bytes===0&&bareIO.evidence_cache_policy.functions_store_evidence_bodies===false,"fixed no-cache IO policy");
  const metadataStore=createStore(load,store),captureIO=bareIO.forCapture(e=>onSeal("capture",e));
  const fetchLog=async args=>{
   need(Object.is(load(config.counterKeys[0]),0),"sole original log GET counter remains exact positive zero");
   need(args.repo_full_name===config.target.repository&&args.job_id===config.spec.job,"fixed original log endpoint");
   store(config.counterKeys[0],1);
   notify({original_log_GET_entered_once:true,run:config.spec.run,job:config.spec.job});
   return await tools.mcp__codex_apps__github_fetch_workflow_job_logs(args);
  };
  const captureFactory=Function(sources.captureFactory.raw+";return createCompletedJobCaptureFactory;")();
  capture=await captureFactory(H,captureIO,G,fetchLog,metadataStore.load,metadataStore.store,[config.spec],notify)(config.spec);
  need(capture&&capture.reused!==true&&capture.capture?.path===config.spec.prefix+"capture.json","new returned original capture");
  store(KEYS.capture_return,capture);
  store(captureKey,{status:"CLOSED_RETURNED_NO_REPLAY",reservation:reservationPin,capture:capture.capture,original_GETs:load(config.counterKeys[0])});
  const intent={schema:"heptatorch.nll252.retained-hosted-node.checkout-repair.root-bound-entry-once-intent.v1",target:config.target,spec:config.spec,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,input:FIXED_ENTRY_INPUT,fixed_sources:FIXED_SOURCE_PINS,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
  entryIntent=await metadataIO.json(root+"entry-intent.json",intent);store(KEYS.entry_intent,entryIntent);notify({bound_entry_intent:entryIntent});
  need(load(entryKey)===undefined&&Object.is(load(config.counterKeys[1]),0)&&[KEYS.reader_pin_journal,KEYS.entry_return,KEYS.entry_return_pin,KEYS.closure,KEYS.closure_pin].every(k=>load(k)===undefined),"entry remains unused with no defined result, journal or closure");
  store(entryKey,{status:"ENTERED_ONCE_NO_RETRY",intent:entryIntent});store(config.counterKeys[1],1);
  notify({bound_entry_entered_once:true,entry:sources.entry.pin,capture:capture.capture});
  entryResult=await Function(sources.entry.raw)()(bareIO,H,capture.capture,e=>onSeal("entry",e));
  store(KEYS.entry_return,entryResult);
  entryReturn=await metadataIO.json(root+"entry-return.json",entryResult);store(KEYS.entry_return_pin,entryReturn);
  store(entryKey,{status:"CLOSED_RETURNED_NO_REPLAY",intent:entryIntent,return:entryReturn});
 }catch(e){
  error=String(e?.stack||e);
  store(captureKey,{status:"CLOSED_NO_REPLAY",reservation:reservationPin,capture:capture?.capture||null,original_GETs:load(config.counterKeys[0]),error});
  if(load(entryKey))store(entryKey,{...load(entryKey),status:"CLOSED_NO_REPLAY",error});
  notify({root_actual_once_stopped:true,run:config.spec.run,job:config.spec.job,error});
 }
 await Promise.allSettled([pending.capture,pending.entry]);
 const closure={
  schema:"heptatorch.nll252.retained-hosted-node.checkout-repair.root-actual-once-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_RETURNED_NO_REPLAY",
  target:config.target,reservation:reservationPin,reservation_publication:publication,
  capture,entry_intent:entryIntent,entry_return:entryReturn,entry_result:entryResult,
  original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),
  capture_pin_journal:load(journalKeys.capture)||[],reader_pin_journal:load(journalKeys.entry)||[],
  no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
  native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(KEYS.closure,closure);
 const pin=await metadataIO.json(root+"closure.json",closure);
 store(KEYS.closure_pin,pin);notify({actual_once_closure:pin,status:closure.status,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls});
 return {pin,value:closure};
}
