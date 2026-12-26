async function executeFixedRequiresGradStaticOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const ns="RequiresGradAttributeStatic:"+config.spec.run+":"+config.spec.job,root=config.persist.replace("root-original-readback-v1/","root-once-v1/");
 const captureKey=ns+":capture-attempt",entryKey=ns+":entry-attempt";
 const journalKeys={capture:ns+":capture-pin-journal",entry:ns+":reader-pin-journal"};
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-requires-grad-static-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"schema":"heptatorch.requires-grad-attribute.root-once-config.v1","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51917116053,"run_attempt":1,"job_id":160515496418,"head_sha":"31b8eb0b5a66e67ba323484cf9b77b85af2e88c3","workflow_path":".github/workflows/hia-requires-grad-attribute-static-source.yml","job_name":"requires-grad-static","workflow_name":"HIA current4403 requires_grad attribute static SOURCE verification","step_name":"Verify complete pins and run isolated requires_grad SOURCE checker","capture_prefix":"continuation/main64_requires_grad_attribute_component_v1/actual-static-run51917116053-job160515496418/capture/31b8eb0b5a66e67ba323484cf9b77b85af2e88c3/160515496418/"},"spec":{"run":51917116053,"job":160515496418,"head":"31b8eb0b5a66e67ba323484cf9b77b85af2e88c3","workflow_path":".github/workflows/hia-requires-grad-attribute-static-source.yml","job_name":"requires-grad-static","prefix":"continuation/main64_requires_grad_attribute_component_v1/actual-static-run51917116053-job160515496418/capture/31b8eb0b5a66e67ba323484cf9b77b85af2e88c3/160515496418/"},"persist":"continuation/main64_requires_grad_attribute_component_v1/actual-static-run51917116053-job160515496418/root-original-readback-v1/","release":{"path":"continuation/main64_requires_grad_attribute_component_v1/actual-static-run51917116053-job160515496418/root-static-collector-release.json","blob_sha":"cea549951c6e7c24394b39ec555a8097012abb39","bytes":6825,"sha256":"6a018ad55f56803081855850aed79b6c0ba355fcab920a362faa1259ecdfe4d2"},"counterKeys":["requires_grad_attribute_actual_static_GETs","requires_grad_attribute_actual_static_entry_calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/main64_requires_grad_attribute_component_v1/actual-static-run51917116053-job160515496418/read_actual_capture.js","blob_sha":"d98814732161d1b5b84a2e2c3af380b77ea8268c","bytes":6272,"sha256":"e57da0683ce3fedc67e12859857be9c3cc2188fea7d7343e4c7038c08f4affec"}};
 need(same(config,FIXED_CONFIG),"complete fixed config including all11 target and all6 spec fields");
 need(publication&&publication.commit&&load("Root:RequiresGradAttributeStaticOnceReservationPublication")?.commit===publication.commit,"published durable root reservation");
 need(!load(captureKey)&&!load(entryKey),"previous attempt is an unconditional stop");
 need(Object.values(journalKeys).every(k=>load(k)===undefined||(Array.isArray(load(k))&&load(k).length===0)),"previous sealed-pin journal is an unconditional stop");
 need(config.counterKeys.every(k=>load(k)===undefined||Object.is(load(k),0)),"nonzero or invalid existing counters cannot be reset");
 need(reservationPin&&reservationPin.path===root+"root-durable-once-intent.json","exact published reservation path");
 const reservationRaw=await metadataIO.read(reservationPin);
 need(typeof reservationRaw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(reservationRaw)[k]===reservationPin[k]),"whole durable reservation identity");
 const reservation=JSON.parse(reservationRaw);
 need(reservation.maximum_original_log_GETs===1&&reservation.maximum_bound_entry_calls===1&&Object.is(reservation.previous_durable_counts.original_log_GETs,0)&&Object.is(reservation.previous_durable_counts.entry_calls,0),"explicit fresh one-call budgets");
 need(same(reservation.target,config.target)&&same(reservation.spec,config.spec)&&same(reservation.fixed_config,config)&&same(reservation.release,config.release),"complete reserved target/spec/config/release");
 need(same(reservation.fixed_sources,FIXED_SOURCE_PINS)&&same(Object.keys(sources).sort(),Object.keys(FIXED_SOURCE_PINS).sort()),"exact reserved SOURCE capsule roles and full pins");
 const observation=reservation.completed_observation,observedRun=observation.run,observedJob=observation.selected_job;
 need(observedRun&&observedJob&&observedRun.status==="completed"&&observedJob.status==="completed","root requires both completed");
 need(observedRun.id===config.target.run_id&&observedRun.head_sha===config.target.head_sha&&observedRun.run_attempt===config.target.run_attempt&&observedRun.path===config.target.workflow_path&&observedRun.name===config.target.workflow_name&&observedRun.head_branch===config.target.ref.slice("refs/heads/".length)&&observedRun.event==="push"&&observedJob.id===config.target.job_id&&observedJob.run_id===config.target.run_id&&observedJob.head_sha===config.target.head_sha&&observedJob.run_attempt===config.target.run_attempt&&observedJob.name===config.target.job_name&&observedJob.workflow_name===config.target.workflow_name&&Array.isArray(observedJob.steps),"complete observed actual target; success is decided by the original full reader");
 for(const [key,source]of Object.entries(sources))need(source&&same(Object.keys(source).sort(),["pin","raw"])&&same(source.pin,FIXED_SOURCE_PINS[key])&&typeof source.raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source capsule "+key);
 store(captureKey,{status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1});
 store(config.counterKeys[0],0);store(config.counterKeys[1],0);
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
   need(load(config.counterKeys[0])===0,"sole original log GET unused");
   need(args.repo_full_name===config.target.repository&&args.job_id===config.spec.job,"fixed original log endpoint");
   store(config.counterKeys[0],1);
   notify({original_log_GET_entered_once:true,run:config.spec.run,job:config.spec.job});
   return await tools.mcp__codex_apps__github_fetch_workflow_job_logs(args);
  };
  const captureFactory=Function(sources.captureFactory.raw+";return createCompletedJobCaptureFactory;")();
  capture=await captureFactory(H,captureIO,G,fetchLog,metadataStore.load,metadataStore.store,[config.spec],notify)(config.spec);
  need(capture&&capture.reused!==true&&capture.capture?.path===config.spec.prefix+"capture.json","new returned original capture");
  store(ns+":capture-return",capture);
  store(captureKey,{status:"CLOSED_RETURNED_NO_REPLAY",reservation:reservationPin,capture:capture.capture,original_GETs:load(config.counterKeys[0])});
  const intent={schema:"heptatorch.requires-grad-attribute.root-bound-entry-once-intent.v1",target:config.target,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
  entryIntent=await metadataIO.json(root+"entry-intent.json",intent);store(ns+":entry-intent",entryIntent);notify({bound_entry_intent:entryIntent});
  need(!load(entryKey)&&load(config.counterKeys[1])===0,"entry remains unused");
  store(entryKey,{status:"ENTERED_ONCE_NO_RETRY",intent:entryIntent});store(config.counterKeys[1],1);
  notify({bound_entry_entered_once:true,entry:sources.entry.pin,capture:capture.capture});
  entryResult=await Function(sources.entry.raw)()(bareIO,H,capture.capture,e=>onSeal("entry",e));
  store(ns+":entry-return",entryResult);
  entryReturn=await metadataIO.json(root+"entry-return.json",entryResult);store(ns+":entry-return-pin",entryReturn);
  store(entryKey,{status:"CLOSED_RETURNED_NO_REPLAY",intent:entryIntent,return:entryReturn});
 }catch(e){
  error=String(e?.stack||e);
  store(captureKey,{status:"CLOSED_NO_REPLAY",reservation:reservationPin,capture:capture?.capture||null,original_GETs:load(config.counterKeys[0]),error});
  if(load(entryKey))store(entryKey,{...load(entryKey),status:"CLOSED_NO_REPLAY",error});
  notify({root_actual_once_stopped:true,run:config.spec.run,job:config.spec.job,error});
 }
 await Promise.allSettled([pending.capture,pending.entry]);
 const closure={
  schema:"heptatorch.requires-grad-attribute.root-actual-once-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_RETURNED_NO_REPLAY",
  target:config.target,reservation:reservationPin,reservation_publication:publication,
  capture,entry_intent:entryIntent,entry_return:entryReturn,entry_result:entryResult,
  original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),
  capture_pin_journal:load(journalKeys.capture)||[],reader_pin_journal:load(journalKeys.entry)||[],
  no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
  native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(ns+":closure",closure);
 const pin=await metadataIO.json(root+"closure.json",closure);
 store(ns+":closure-pin",pin);notify({actual_once_closure:pin,status:closure.status,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls});
 return {pin,value:closure};
}
