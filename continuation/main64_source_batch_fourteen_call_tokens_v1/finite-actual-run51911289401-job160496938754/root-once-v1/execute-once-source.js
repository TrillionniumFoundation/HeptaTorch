async function executeFixedCallFiniteOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const ns="FourteenCallTokenFinite:"+config.spec.run+":"+config.spec.job,root=config.persist.replace("root-finite-readback-v1/","root-once-v1/");
 const captureKey=ns+":capture-attempt",entryKey=ns+":entry-attempt";
 const journalKeys={capture:ns+":capture-pin-journal",entry:ns+":reader-pin-journal"};
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-CALL-once: "+m);};
 need(publication&&publication.commit&&load("Root:CallFiniteOnceReservationPublication")?.commit===publication.commit,"published durable root reservation");
 need(!load(captureKey)&&!load(entryKey),"previous attempt is an unconditional stop");
 const reservation=JSON.parse(await metadataIO.read(reservationPin));
 need(reservation.maximum_original_log_GETs===1&&reservation.maximum_bound_entry_calls===1&&reservation.previous_durable_counts.original_log_GETs===0&&reservation.previous_durable_counts.entry_calls===0,"explicit fresh one-call budgets");
 need(reservation.target.run_id===config.spec.run&&reservation.target.job_id===config.spec.job&&reservation.target.head_sha===config.spec.head,"exact reserved target");
 const observation=reservation.completed_observation;
 need(observation.run.status==="completed"&&observation.selected_job.status==="completed","root requires both completed");
 for(const [key,source]of Object.entries(sources))need(["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source "+key);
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
  const intent={schema:"heptatorch.fourteen-call-token.root-bound-entry-once-intent.v1",target:config.target,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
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
  schema:"heptatorch.fourteen-call-token.root-actual-once-closure.v1",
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
