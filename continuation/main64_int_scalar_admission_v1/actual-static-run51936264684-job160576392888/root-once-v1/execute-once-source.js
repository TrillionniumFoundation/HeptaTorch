async function executeFixedC4IntScalarAdmissionOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const KEYS={"original_log_GET_counter":"C4_int_scalar_admission_original_log_GETs","bound_entry_call_counter":"C4_int_scalar_admission_bound_entry_calls","attempt_record":"C4_int_scalar_admission_attempt_run51936264684_job160576392888_attempt1","capture_pin_journal":"C4_int_scalar_admission_capture_pin_journal_run51936264684_job160576392888_attempt1","save_pin_journal":"C4_int_scalar_admission_save_pin_journal_run51936264684_job160576392888_attempt1","capture_result_metadata":"C4_int_scalar_admission_capture_result_run51936264684_job160576392888_attempt1","entry_result_metadata":"C4_int_scalar_admission_entry_result_run51936264684_job160576392888_attempt1","final_closure_metadata":"C4_int_scalar_admission_closure_run51936264684_job160576392888_attempt1"};
 const root=config.persist.replace("root-original-readback-v1/","root-once-v1/"),attemptKey=KEYS.attempt_record;
 const journalKeys={capture:KEYS.capture_pin_journal,entry:KEYS.save_pin_journal};
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-C4-int-scalar-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"schema":"heptatorch.int-scalar.admission.root-once-config.v1","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51936264684,"run_attempt":1,"job_id":160576392888,"head_sha":"3f5d67b278550676f32dd4998062a5dd46aa4cd7","workflow_path":".github/workflows/hia-int-scalar-static-source.yml","job_name":"int-scalar-static","workflow_name":"HIA current4403 integer scalar C4 SOURCE and eight finite checks","capture_prefix":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/capture/3f5d67b278550676f32dd4998062a5dd46aa4cd7/160576392888/"},"spec":{"run":51936264684,"job":160576392888,"head":"3f5d67b278550676f32dd4998062a5dd46aa4cd7","workflow_path":".github/workflows/hia-int-scalar-static-source.yml","job_name":"int-scalar-static","prefix":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/capture/3f5d67b278550676f32dd4998062a5dd46aa4cd7/160576392888/"},"persist":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/root-original-readback-v1/","release":{"path":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/root-bound-read-and-preserve-release.json","blob_sha":"49a5c3eb92bf218f0a929ea48914a99f055e1378","bytes":17610,"sha256":"d0d2f6de20bd148f51bd0540f66476e4ae6f5850e2e112f338e7d25d6e750cc8"},"counterKeys":["C4_int_scalar_admission_original_log_GETs","C4_int_scalar_admission_bound_entry_calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/read_actual_capture.js","blob_sha":"b608f5ffa732c71bb212e7ceb6056613d1618084","bytes":10766,"sha256":"9b7dfa797aaa9dc727b4a1e980e0088868a770111bd2542c25d04a80c8e067c0"}};
 const FIXED_ATTEMPT_BINDING={"target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51936264684,"run_attempt":1,"job_id":160576392888,"head_sha":"3f5d67b278550676f32dd4998062a5dd46aa4cd7","workflow_path":".github/workflows/hia-int-scalar-static-source.yml","job_name":"int-scalar-static","workflow_name":"HIA current4403 integer scalar C4 SOURCE and eight finite checks","capture_prefix":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/capture/3f5d67b278550676f32dd4998062a5dd46aa4cd7/160576392888/"},"spec":{"run":51936264684,"job":160576392888,"head":"3f5d67b278550676f32dd4998062a5dd46aa4cd7","workflow_path":".github/workflows/hia-int-scalar-static-source.yml","job_name":"int-scalar-static","prefix":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/capture/3f5d67b278550676f32dd4998062a5dd46aa4cd7/160576392888/"},"input":{"path":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/input-pending-capture.json","blob_sha":"38f663ac4ebb4aea2bdffa731f37d18abc788723","bytes":14715,"sha256":"d0a1aae7f975bc2a9be7b4694fe76c66166d001224dee230f9204c40076b7af4"},"entry":{"path":"continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/read_actual_capture.js","blob_sha":"b608f5ffa732c71bb212e7ceb6056613d1618084","bytes":10766,"sha256":"9b7dfa797aaa9dc727b4a1e980e0088868a770111bd2542c25d04a80c8e067c0"},"reader":{"path":"continuation/main64_int_scalar_admission_v1/collector-source-v1/read_static_capture.js","blob_sha":"4bcf37d0c48f4c375e60c6034fe6b52f1ec9bc95","bytes":136668,"sha256":"8171169376366cb20e73302703bc93fa17812af9a986123ca662ccbb4ec600bc"},"saver":{"path":"continuation/main64_int_scalar_admission_v1/collector-source-v1/save_result.js","blob_sha":"acc361bcf0c5f8ece749da46fbeaf1f626e5a22f","bytes":9819,"sha256":"7624fcf68382b7b2b2b3dc63f67aafeab9c556735829f7ffc2ab2b8a22f8043f"},"write_prefixes":["continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/capture/3f5d67b278550676f32dd4998062a5dd46aa4cd7/160576392888/","continuation/main64_int_scalar_admission_v1/actual-static-run51936264684-job160576392888/root-original-readback-v1/"],"on_lost_return":"CLOSED_NO_RETRY"};
 need(same(config,FIXED_CONFIG),"complete fixed config including all10 target and all6 spec fields");
 need(publication&&publication.commit&&load("Root:C4IntScalarAdmissionOnceReservationPublication")?.commit===publication.commit,"published durable root reservation");
 need(load(attemptKey)===undefined,"previous canonical attempt is an unconditional stop");
 need([KEYS.capture_result_metadata,KEYS.entry_result_metadata,KEYS.final_closure_metadata].every(k=>load(k)===undefined),"previous canonical result or closure is an unconditional stop");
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
 store(attemptKey,{...FIXED_ATTEMPT_BINDING,status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1,capture_state:{status:"ENTERED_ONCE_NO_RETRY"},entry_state:null,entry_intent:null,entry_return:null,closure:null});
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
  store(KEYS.capture_result_metadata,capture);
  store(attemptKey,{...load(attemptKey),capture_state:{status:"CLOSED_RETURNED_NO_REPLAY",capture:capture.capture,original_GETs:load(config.counterKeys[0])}});
  const intent={schema:"heptatorch.int-scalar.admission.root-bound-entry-once-intent.v1",target:config.target,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
  entryIntent=await metadataIO.json(root+"entry-intent.json",intent);store(attemptKey,{...load(attemptKey),entry_intent:entryIntent});notify({bound_entry_intent:entryIntent});
  need(load(attemptKey)?.entry_state===null&&load(config.counterKeys[1])===0,"entry remains unused");
  store(attemptKey,{...load(attemptKey),entry_state:{status:"ENTERED_ONCE_NO_RETRY",intent:entryIntent}});store(config.counterKeys[1],1);
  notify({bound_entry_entered_once:true,entry:sources.entry.pin,capture:capture.capture});
  entryResult=await Function(sources.entry.raw)()(bareIO,H,capture.capture,e=>onSeal("entry",e));
  store(KEYS.entry_result_metadata,entryResult);
  entryReturn=await metadataIO.json(root+"entry-return.json",entryResult);
  store(attemptKey,{...load(attemptKey),entry_return:entryReturn,entry_state:{status:"CLOSED_RETURNED_NO_REPLAY",intent:entryIntent,return:entryReturn}});
 }catch(e){
  error=String(e?.stack||e);
  const state=load(attemptKey);
  store(attemptKey,{...state,status:"CLOSED_NO_REPLAY",capture_state:{...state.capture_state,status:"CLOSED_NO_REPLAY",capture:capture?.capture||null,original_GETs:load(config.counterKeys[0]),error},entry_state:state.entry_state?{...state.entry_state,status:"CLOSED_NO_REPLAY",error}:null,error});
  notify({root_actual_once_stopped:true,run:config.spec.run,job:config.spec.job,error});
 }
 await Promise.allSettled([pending.capture,pending.entry]);
 const closure={
  schema:"heptatorch.int-scalar.admission.root-actual-once-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_RETURNED_NO_REPLAY",
  target:config.target,reservation:reservationPin,reservation_publication:publication,
  capture,entry_intent:entryIntent,entry_return:entryReturn,entry_result:entryResult,
  original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),
  capture_pin_journal:load(journalKeys.capture)||[],reader_pin_journal:load(journalKeys.entry)||[],
  no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
  native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(KEYS.final_closure_metadata,{...closure,closure_pin:null});
 const pin=await metadataIO.json(root+"closure.json",closure);
 store(KEYS.final_closure_metadata,{...closure,closure_pin:pin});
 store(attemptKey,{...load(attemptKey),status:closure.status,closure:pin});
 notify({actual_once_closure:pin,status:closure.status,original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls});
 return {pin,value:closure};
}
