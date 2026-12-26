async function executeFixedNLLThreeFiniteOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-nll-three-finite-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIGS={"path":{"name":"path","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51921494413,"run_attempt":1,"job_id":160529536075,"head_sha":"f9f662a476e5b29945ebe7f174bb282793c3cb10","workflow_path":".github/workflows/hia-nll252-path-order-finite.yml","job_name":"path-order-finite","workflow_name":"HIA NLL252 POSIX path-order finite tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/capture/f9f662a476e5b29945ebe7f174bb282793c3cb10/160529536075/"},"spec":{"run":51921494413,"job":160529536075,"head":"f9f662a476e5b29945ebe7f174bb282793c3cb10","workflow_path":".github/workflows/hia-nll252-path-order-finite.yml","job_name":"path-order-finite","prefix":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/capture/f9f662a476e5b29945ebe7f174bb282793c3cb10/160529536075/"},"handoff":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/HANDOFF.json","blob_sha":"a3d0f691d51af6b26e503f5697228eea637a2074","bytes":38875,"sha256":"690f920cc705fe3ed76747368e96c5a3479171dbf5455d39374017745497d864"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/read_actual_capture.js","blob_sha":"cc396f34a187e247afb4227279487b2869447b25","bytes":5477,"sha256":"2d80fa93edba2bed78c522294813ab5bbb44d6811deac54b7bc21139ada76064"},"persist":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/root-finite-readback-v1/","release":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/root-corrected-collector-release.json","blob_sha":"13c31fdf129ab5b39bf149860e52a21a034878c4","bytes":7643,"sha256":"14a407974bcaf2ba27aea16b7cd895c6c9a58a647c14cf821f0d3a47965d41e4"},"counterKeys":["NLL_reference_artifact_path_order_finite_log_GETs","NLL_reference_artifact_path_order_finite_entry_calls"]},"carrier":{"name":"carrier","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51924662846,"run_attempt":1,"job_id":160539776748,"head_sha":"84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d","workflow_path":".github/workflows/hia-nll252-retained-carrier-finite.yml","job_name":"retained-carrier-finite","workflow_name":"HIA NLL252 retained failure carrier finite tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/capture/84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d/160539776748/"},"spec":{"run":51924662846,"job":160539776748,"head":"84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d","workflow_path":".github/workflows/hia-nll252-retained-carrier-finite.yml","job_name":"retained-carrier-finite","prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/capture/84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d/160539776748/"},"handoff":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/HANDOFF.json","blob_sha":"ac590eed788992e3ef77fa08732a19fa7b707335","bytes":25313,"sha256":"037f43ffefa719e2fd1d9d9a136b58f3cf69de4e5321822b297bb2518dba933f"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/read_actual_capture.js","blob_sha":"ae685541f0ee70a91b13e43efb926df6695e4aba","bytes":5588,"sha256":"d06a9233e64c4b9ea0f2ca83d48ad0ef63ddc683936e6d37cdfe6110ef6389ce"},"persist":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/root-finite-readback-v1/","release":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/root-bound-collector-release.json","blob_sha":"1c8616ca8d192fc064b73c086ce5a20f4e94479a","bytes":9839,"sha256":"e7e4887d217db61139218771e1dcd35439c6a17e3bc6938ecb7e3ebaed8f6484"},"counterKeys":["NLL_retained_carrier_finite_original_log_GETs","NLL_retained_carrier_finite_entry_calls"]},"node":{"name":"node","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51928232940,"run_attempt":1,"job_id":160551077698,"head_sha":"7e6074e31a965a116e211d4e39c584746283ab92","workflow_path":".github/workflows/hia-nll252-retained-hosted-finite.yml","job_name":"retained-hosted-finite","workflow_name":"HIA NLL252 retained carrier HOSTED finite tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/capture/7e6074e31a965a116e211d4e39c584746283ab92/160551077698/"},"spec":{"run":51928232940,"job":160551077698,"head":"7e6074e31a965a116e211d4e39c584746283ab92","workflow_path":".github/workflows/hia-nll252-retained-hosted-finite.yml","job_name":"retained-hosted-finite","prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/capture/7e6074e31a965a116e211d4e39c584746283ab92/160551077698/"},"handoff":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/HANDOFF.json","blob_sha":"356ad27e4098069d22605af8fab6005e39a1671e","bytes":31038,"sha256":"c056e0818e7f70ccc3e21eec851256b29b8bd39a9fd6d52ce4ff98f63cdb215d"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/read_actual_capture.js","blob_sha":"61392dc7fa4d9a3ac7d04f2788061f0f5fef66db","bytes":5733,"sha256":"d19fe09344d7798eeb4686ab26fa23f798737e264ed002a8bc0df59d54bd8e67"},"persist":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/root-finite-readback-v1/","release":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/root-bound-collector-release.json","blob_sha":"64465767a03457eac3c26af1fb950854ab9e27e1","bytes":14347,"sha256":"b7784ed9f5d7712965e6a29c8c129ac34e3f390e468c8c8dadd4e573a0b677bc"},"counterKeys":["NLL_retained_HOSTED_finite_ci_v2_original_GETs","NLL_retained_HOSTED_finite_ci_v2_bound_entry_calls"]}};
 const FIXED_SOURCES={"path":{"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-actual-run51921494413-job160529536075/read_actual_capture.js","blob_sha":"cc396f34a187e247afb4227279487b2869447b25","bytes":5477,"sha256":"2d80fa93edba2bed78c522294813ab5bbb44d6811deac54b7bc21139ada76064"}},"carrier":{"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/read_actual_capture.js","blob_sha":"ae685541f0ee70a91b13e43efb926df6695e4aba","bytes":5588,"sha256":"d06a9233e64c4b9ea0f2ca83d48ad0ef63ddc683936e6d37cdfe6110ef6389ce"}},"node":{"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/finite-actual-run51928232940-job160551077698/read_actual_capture.js","blob_sha":"61392dc7fa4d9a3ac7d04f2788061f0f5fef66db","bytes":5733,"sha256":"d19fe09344d7798eeb4686ab26fa23f798737e264ed002a8bc0df59d54bd8e67"}}};
 need(config&&typeof config.name==="string"&&Object.prototype.hasOwnProperty.call(FIXED_CONFIGS,config.name),"one exact path, carrier or node selector");
 const FIXED_CONFIG=FIXED_CONFIGS[config.name],FIXED_SOURCE_PINS=FIXED_SOURCES[config.name];
 need(same(config,FIXED_CONFIG),"complete fixed eight-field config including all10 target and all6 spec fields");
 const ns="NLLThreeFinite:"+config.name+":"+config.spec.run+":"+config.spec.job,root=config.persist.slice(0,-"root-finite-readback-v1/".length)+"root-once-v1/";
 const captureKey=ns+":capture-attempt",entryKey=ns+":entry-attempt";
 const journalKeys={capture:ns+":capture-pin-journal",entry:ns+":reader-pin-journal"};
 need(publication&&publication.commit&&load("Root:NLLThreeFiniteOnceReservationPublication:"+config.name)?.commit===publication.commit,"published durable root reservation for the selected target");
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
  const intent={schema:"heptatorch.nll-three-finite.root-bound-entry-once-intent.v1",target:config.target,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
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
  schema:"heptatorch.nll-three-finite.root-actual-once-closure.v1",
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
