async function executeFixedScalarIdentityReuseProductionSavedConsumerOnce(H,metadataIO,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-scalar-identity-reuse-saved-consumer-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"name":"scalar-identity-reuse-production-saved-consumer-52004996885-160793790061","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":52004996885,"run_attempt":1,"job_id":160793790061,"head_sha":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"},"spec":{"run":52004996885,"job":160793790061,"head":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"},"handoff":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/HANDOFF.json","blob_sha":"3e0839ccf4b42ef0c228117964e3031aa771af49","bytes":80546,"sha256":"18092123423f1b69ef71dcd40758cc93ce50a877b1ebbbc49bf26a3fccbfa53a"},"entry":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/read_and_preserve_capture.js","blob_sha":"d7f49490d9db36106fba7c0ddb8f11f6a0bee9ef","bytes":19446,"sha256":"e09b7d2986cc4c444968100abe90746c7243e8bde240b4b779d6ff814babd3d6"},"persist":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-original-readback-v1/","caller_contract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-saved-consumer-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"a14ed7ee7cba0dd90202072413fbc58d02b53cd6","bytes":7294,"sha256":"e895f7877d7475b480f9184ec18d7c9497c674df1e6b669365d6669c664633cf"},"original_caller_contract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"13e553e2907d6ddac4e0b8566451588dd48b0bd5","bytes":7851,"sha256":"a974c05d45f23c4e04b5b6c12fb5ba1e1a67c05331d09dab095dce7d390257d4"},"original_capture_release":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/root-first-invocation-release.json","blob_sha":"92f7e2cef55afe90a599ca1ea2f7c5385c7db4e1","bytes":13449,"sha256":"c9d24669fa46a23585604dce33d857dea4226c03e29d8134c84e66f3f48e61d9"},"release":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-saved-consumer-source-v1/root-first-invocation-release.json","blob_sha":"ff49923e860b6f51ed63b1c533225879b8cc4061","bytes":8933,"sha256":"75a8d3fdbdb9b42ec9c06633a3c3ead6fe91d7891560cedde64b693644542707"},"capture":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/capture.json","blob_sha":"ebfa7fd171c89aef636f09da4b0103328b8b2b6e","bytes":8719,"sha256":"1559c476726b80ebf549260f6e60056289fbb644f64795ee1a392b86a5bb3e7e"},"capture_closure":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-v1/closure.json","blob_sha":"9abbcbee6fee7d31a176b64ce7713ff1fafb97e5","bytes":7994,"sha256":"2553e8e94448230cd605482a478883cbcacbe6b64eb0f3e6909b587f500eb524"},"capture_publication":{"commit":"76006433552a42d38ac95e926edd7e9e9cba8075","capture":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/capture.json","blob_sha":"ebfa7fd171c89aef636f09da4b0103328b8b2b6e","bytes":8719,"sha256":"1559c476726b80ebf549260f6e60056289fbb644f64795ee1a392b86a5bb3e7e"},"closure":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-v1/closure.json","blob_sha":"9abbcbee6fee7d31a176b64ce7713ff1fafb97e5","bytes":7994,"sha256":"2553e8e94448230cd605482a478883cbcacbe6b64eb0f3e6909b587f500eb524"}},"counterKeys":["ScalarIdentityReuseSavedConsumer:52004996885:160793790061:entry-calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"entry":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/read_and_preserve_capture.js","blob_sha":"d7f49490d9db36106fba7c0ddb8f11f6a0bee9ef","bytes":19446,"sha256":"e09b7d2986cc4c444968100abe90746c7243e8bde240b4b779d6ff814babd3d6"}};
 const FIXED_INTENT={"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-saved-consumer-v1/root-durable-once-intent.json","blob_sha":"ddcbdba986494ac2cfd9b568f3eceb1bbd8065e1","bytes":11287,"sha256":"8ce61bf6d814315a173b4e172d5845fa6c71d740aa55e65bc4d132795189a01f"};
 const CONTROLLER_MODE="SAVED_CAPTURE_CONSUMER_NO_ORIGINAL_ENDPOINT";
 const KEYS={"entry_calls":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:entry-calls","attempt":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:attempt","physical_pin_journal":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:physical-pin-journal","entry_return":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:entry-return","entry_return_pin":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:entry-return-pin","closure":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:closure","closure_pin":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:closure-pin","reservation_publication":"ScalarIdentityReuseSavedConsumer:52004996885:160793790061:reservation-publication"};
 const root="continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-saved-consumer-v1/";
 const definedStateKeys=[KEYS.attempt,KEYS.physical_pin_journal,KEYS.entry_return,KEYS.entry_return_pin,KEYS.closure,KEYS.closure_pin];
 function completePin(pin){
  return !!pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"])&&typeof pin.path==="string"&&pin.path.startsWith("continuation/")&&!pin.path.includes("\\")&&pin.path.split("/").every(s=>s!==""&&s!=="."&&s!=="..")&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&!Object.is(pin.bytes,-0);
 }
 function requireFreshCallerState(){
  need(definedStateKeys.every(k=>load(k)===undefined),"any defined separate consumer attempt, journal, return or closure is an unconditional stop");
  need(Object.is(load(KEYS.entry_calls),0),"separate entry counter must already be exact positive zero; undefined and negative zero are not initialized or reset here");
 }
 async function controlJSON(pin,label){
  need(completePin(pin),"complete fixed control metadata pin "+label);
  const raw=await metadataIO.read(pin);
  need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===pin[k]),"whole control metadata identity "+label);
  return JSON.parse(raw);
 }
 need(same(config,FIXED_CONFIG),"one complete fixed saved-consumer config including exact target/spec and source authority");
 need(FIXED_CONFIG.release!==null&&FIXED_CONFIG.capture!==null&&FIXED_CONFIG.capture_closure!==null&&FIXED_CONFIG.capture_publication!==null&&FIXED_INTENT!==null,
  "UNBOUND: genuine published CLOSED capture, separate saved-consumer release and exact durable saved intent must first be bound in reviewed SOURCE; no IO or state is authorized");
 need(completePin(config.release)&&completePin(config.capture)&&completePin(config.capture_closure)&&completePin(FIXED_INTENT)&&same(reservationPin,FIXED_INTENT)&&reservationPin.path===root+"root-durable-once-intent.json","complete independently fixed release/capture/closure/intent pins");
 need(config.capture.path===config.spec.prefix+"capture.json"&&config.capture_closure.path===config.spec.prefix.slice(0,config.spec.prefix.indexOf("capture/"))+"root-capture-only-v1/closure.json","exact existing production capture and capture-only closure paths");
 need(publication&&typeof publication.commit==="string"&&/^[0-9a-f]{40}$/.test(publication.commit)&&same(publication.reservation,reservationPin)&&same(publication.release,config.release)&&same(load(KEYS.reservation_publication),publication),"separate saved-consumer durable publication proof");
 need(config.capture_publication&&typeof config.capture_publication.commit==="string"&&/^[0-9a-f]{40}$/.test(config.capture_publication.commit)&&same(config.capture_publication.capture,config.capture)&&same(config.capture_publication.closure,config.capture_closure),"fixed root-confirmed complete original capture publication proof");
 requireFreshCallerState();
 const K=await controlJSON(config.caller_contract,"independent eight-key saved-consumer contract");
 need(K.schema==="heptatorch.scalar-identity-reuse.production.saved-consumer-caller-state-contract.v1"&&K.status==="SOURCE_ONLY_SEPARATE_ONCE_CONSUMER_NO_CALL_AUTHORITY"&&same(K.target,config.target)&&same(K.spec,config.spec)&&same(K.fixed_sources,FIXED_SOURCE_PINS)&&same(K.separate_state_keys,KEYS)&&K.output_root===root&&K.preservation_root===config.persist&&same(K.collector_manifest,config.handoff)&&same(K.original_caller_contract,config.original_caller_contract)&&same(K.original_capture_release,config.original_capture_release),"whole original fixed separate consumer contract, sources and exact eight keys");
 need(K.maximum_saved_entry_calls===1&&Object.is(K.maximum_original_log_GETs,0)&&Object.is(K.maximum_original_combined_entry_calls,0)&&K.release===null&&K.capture===null&&K.capture_closure===null&&K.capture_publication===null&&K.durable_saved_once_intent===null&&K.original_target_must_be_closed_and_published===true&&K.original_target_reopen_or_reset_authorized===false&&K.original_thirteen_state_keys_untouched_by_saved_controller===true&&K.source_only===true,"historical caller contract is not invocation authority; original scope stays closed and untouched");
 const reservation=await controlJSON(reservationPin,"published separate saved-once intent");
 need(reservation.controller_mode===CONTROLLER_MODE&&same(reservation.new_state_keys,KEYS)&&reservation.maximum_saved_entry_calls===1&&Object.is(reservation.maximum_original_log_GETs,0)&&Object.is(reservation.maximum_original_combined_entry_calls,0)&&Object.is(reservation.previous_durable_counts?.entry_calls,0),"one separate saved entry and zero original calls, exact prior counter");
 need(same(reservation.target,config.target)&&same(reservation.spec,config.spec)&&same(reservation.fixed_config,config)&&same(reservation.release,config.release)&&same(reservation.caller_contract,config.caller_contract)&&same(reservation.capture,config.capture)&&same(reservation.capture_closure,config.capture_closure)&&same(reservation.capture_publication,config.capture_publication),"complete fixed reserved target/config and already closed published capture authority");
 need(same(reservation.fixed_sources,FIXED_SOURCE_PINS)&&same(Object.keys(sources).sort(),Object.keys(FIXED_SOURCE_PINS).sort()),"only the two exact whole SOURCE capsule roles");
 for(const [key,source]of Object.entries(sources))need(source&&same(Object.keys(source).sort(),["pin","raw"])&&same(source.pin,FIXED_SOURCE_PINS[key])&&typeof source.raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source capsule "+key);
 requireFreshCallerState();
 need(same(load(KEYS.reservation_publication),publication),"separate publication proof remains unchanged after intent admission");
 const release=await controlJSON(config.release,"separate saved-consumer invocation release");
 need(release.schema==="heptatorch.scalar-identity-reuse.production.saved-consumer-release.v1"&&release.status==="APPROVE_EXACT_SAVED_CAPTURE_CONSUMER_AFTER_REVIEW_AND_DURABLE_PUBLICATION"&&release.controller_mode===CONTROLLER_MODE&&release.maximum_saved_entry_calls===1&&Object.is(release.maximum_original_log_GETs,0)&&Object.is(release.maximum_original_combined_entry_calls,0),"exact separate saved-consumer release, never original capture or canonical approval");
 need(same(release.target,config.target)&&same(release.spec,config.spec)&&same(release.fixed_sources,FIXED_SOURCE_PINS)&&same(release.state_keys,KEYS)&&same(release.caller_contract,config.caller_contract)&&same(release.capture,config.capture)&&same(release.capture_closure,config.capture_closure)&&same(release.capture_publication,config.capture_publication),"exact separate release target, sources, state and fixed original capture publication");
 need(release.native_qualification===false&&release.numerical_qualification===false&&release.production_SOURCE_qualification===false,"saved-body preservation grants no production or native qualification");
 const captureClosure=await controlJSON(config.capture_closure,"published original capture-only closure");
 need(captureClosure.schema==="heptatorch.scalar-identity-reuse.production.root-capture-only-closure.v1"&&["CLOSED_CAPTURE_ONLY_NO_REPLAY","CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY"].includes(captureClosure.status)&&captureClosure.controller_mode==="CAPTURE_ONLY_NO_ENTRY"&&same(captureClosure.target,config.target)&&same(captureClosure.release,config.original_capture_release)&&captureClosure.original_log_GETs===1&&Object.is(captureClosure.bound_entry_calls,0)&&Object.is(captureClosure.saver_calls,0)&&captureClosure.combined_entry_status==="NOT_CALLED","whole original target is CLOSED with one original GET and no original entry/saver");
 need(captureClosure.capture_metadata_projection===null||same(captureClosure.capture_metadata_projection.capture,config.capture),"any returned capture locator must equal the separately fixed genuine saved capture");
 requireFreshCallerState();
 need(same(load(KEYS.reservation_publication),publication),"separate publication proof unchanged after complete control metadata admission");
 store(KEYS.attempt,{status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1,entry_calls:0});
 notify({root_saved_consumer_reserved:reservationPin,target:config.target,original_GET_limit:0,entry_limit:1,controller_mode:CONTROLLER_MODE});
 const pending={entry:Promise.resolve()},lastJournal={entry:null};
 function journaled(pin){
  return completePin(pin)&&(load(KEYS.physical_pin_journal)||[]).some(row=>row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&same(row.event.pin,pin));
 }
 function onSeal(phase,event){
  need(phase==="entry"&&event&&typeof event==="object"&&!Array.isArray(event),"saved-consumer entry event only");
  let pin=null;
  if(event.kind==="physical-part"){
   need(same(Object.keys(event).sort(),["context","kind","pin","reused_identical_blob"])&&completePin(event.pin)&&typeof event.reused_identical_blob==="boolean"&&event.context&&typeof event.context==="object"&&!Array.isArray(event.context),"complete fixed77f physical-part metadata event");
   const c=event.context,ck=Object.keys(c).sort();
   need(same(ck,["byte_offset","label","ordinal"])&&typeof c.label==="string"&&Number.isSafeInteger(c.ordinal)&&c.ordinal>=0&&Number.isSafeInteger(c.byte_offset)&&c.byte_offset>=0||same(ck,["kind"])&&["output-index","output-index-manifest"].includes(c.kind),"original77f body or output-index context, no raw payload fields");
   pin=event.pin;
  }else if(event.kind==="complete"){
   need(same(Object.keys(event).sort(),["common_report_preserved","index","kind","original_body_roles","physical_paths"])&&completePin(event.index)&&journaled(event.index)&&Number.isSafeInteger(event.original_body_roles)&&event.original_body_roles>=0&&Number.isSafeInteger(event.physical_paths)&&event.physical_paths>=0&&typeof event.common_report_preserved==="boolean","original77f complete metadata event with already journaled index");
  }else{
   need(event.kind==="readback-session"&&same(Object.keys(event).sort(),["index","kind","pin"])&&completePin(event.pin)&&completePin(event.index)&&journaled(event.index),"fixed wrapper receipt event with original saved index");
   pin=event.pin;
  }
  if(pin)need(pin.path.startsWith(config.persist),"all physical originals/aliases/receipt remain inside the fixed preservation prefix");
  const list=load(KEYS.physical_pin_journal)||[],ordinal=list.length;
  need(Array.isArray(list)&&(!pin||!list.some(row=>row.event.pin?.path===pin.path)),"one journaled occurrence per physical preservation path; identical blobs at distinct alias paths remain valid");
  const row={ordinal,event,status:"PIN_SEALED_JOURNAL_PENDING",journal:null};
  store(KEYS.physical_pin_journal,[...list,row]);
  notify({saved_consumer_sealed_event:{kind:event.kind,pin:pin,index:event.index||null},phase,ordinal});
  const task=pending[phase].then(async()=>{
   const journal={schema:"heptatorch.root-actual-sealed-pin-journal.v1",reservation:reservationPin,target:config.target,phase,ordinal,previous:lastJournal[phase],event,raw_evidence_cached:false,original_blob_readback_not_yet_performed:!!pin};
   const jp=await metadataIO.json(root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json",journal);
   need(completePin(jp)&&jp.path===root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(journal,null,2)+"\n")[k]===jp[k]),"complete exact durable pin-journal path and metadata identities");
   lastJournal[phase]=jp;
   const rows=load(KEYS.physical_pin_journal)||[];
   rows[ordinal]={...rows[ordinal],status:"JOURNAL_DURABLE_BEFORE_ORIGINAL_GET",journal:jp};
   store(KEYS.physical_pin_journal,rows);notify({sealed_pin_journal:jp,phase,ordinal});
   return jp;
  });
  pending[phase]=task;return task;
 }
 function resultProjection(value){
  const names=["schema","receipt","index","pins","index_parts","original_body_roles","finding_storage","complete_cold_report_storage","capture","capture_intent","original_reader_status","original_run_conclusion","original_job_conclusion","diagnostic_originals","metadata_only","original_raw_and_full_finding_not_returned","qualification_granted","root_must_close_without_retry"];
  need(value&&same(Object.keys(value).sort(),names.slice().sort())&&value.schema==="heptatorch.main-thread-diagnostic.saved-capture-consumption-metadata.v1"&&value.metadata_only===true&&value.original_raw_and_full_finding_not_returned===true&&value.qualification_granted===false&&value.root_must_close_without_retry===true,"exact frozen d7 metadata-only return; full findings and raw originals cannot escape");
  need(same(value.capture,config.capture)&&completePin(value.capture_intent)&&value.capture_intent.path===config.spec.prefix+"capture-intent.json"&&journaled(value.receipt)&&journaled(value.index)&&value.receipt.path===config.persist+"READBACK-SESSION.json","same capture and complete journaled receipt/index locators");
  const rows=load(KEYS.physical_pin_journal)||[],physical=rows.filter(row=>row.event.pin);
  need(Array.isArray(value.pins)&&value.pins.length===physical.length&&value.pins.every(pin=>journaled(pin))&&new Set(value.pins.map(pin=>pin.path)).size===value.pins.length&&rows.every((row,n)=>row.ordinal===n&&row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&completePin(row.journal)),"all returned physical paths and alias pins have awaited durable journals");
  need(Number.isSafeInteger(value.original_body_roles)&&value.original_body_roles>=0&&value.finding_storage&&Array.isArray(value.diagnostic_originals),"complete preservation metadata without a PASS-only filter");
  return Object.fromEntries(names.map(name=>[name,value[name]]));
 }
 let bareIO=null,attemptPin=null,entryReturned=null,entryReturnPin=null,error=null,entryInvoked=false;
 try{
  const attempt={schema:"heptatorch.scalar-identity-reuse.production.saved-consumer-entry-attempt.v1",
   status:"DURABLE_ATTEMPT_BEFORE_SAVED_ENTRY",controller_mode:CONTROLLER_MODE,
   target:config.target,reservation:reservationPin,reservation_publication:publication,release:config.release,
   caller_contract:config.caller_contract,entry:config.entry,capture:config.capture,
   capture_closure:config.capture_closure,capture_publication:config.capture_publication,
   maximum_saved_entry_calls:1,maximum_original_log_GETs:0,maximum_original_combined_entry_calls:0,
   original_thirteen_state_keys_untouched:true,on_exception_or_unknown_return:"CLOSED_NO_RETRY",
   native_qualification:false,production_SOURCE_qualification:false};
  attemptPin=await metadataIO.json(root+"entry-attempt.json",attempt);
  need(completePin(attemptPin)&&attemptPin.path===root+"entry-attempt.json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(attempt,null,2)+"\n")[k]===attemptPin[k]),"complete durable saved attempt before entry");
  store(KEYS.attempt,{status:"DURABLE_ATTEMPT_BEFORE_ENTRY",reservation:reservationPin,publication,attempt:attemptPin,maximum_calls:1,entry_calls:0});
  notify({saved_consumer_attempt_durable:attemptPin,original_log_GET_limit:0,entry_limit:1});
  // The root caller supplies the same one-request transport queue to metadataIO
  // and these Git tools. The queue never locks this outer entry/onSeal chain.
  const createIO=Function(sources.noCacheIO.raw+";return createReferenceArtifactNoCacheIO;")();
  bareIO=createIO(H,{fetch:a=>tools.mcp__codex_apps__github_fetch_blob(a),create:a=>tools.mcp__codex_apps__github_create_blob(a)},{write_prefixes:[config.persist]});
  need(bareIO.evidence_cache_policy.raw_body_cache_bytes===0&&bareIO.evidence_cache_policy.functions_store_evidence_bodies===false,"fixed no-cache IO policy");
  const entry=Function(sources.entry.raw)();
  need(!entryInvoked&&Object.is(load(KEYS.entry_calls),0)&&same(load(KEYS.reservation_publication),publication),"separate entry remains uncalled and its publication proof unchanged");
  entryInvoked=true;
  store(KEYS.entry_calls,1);
  store(KEYS.attempt,{status:"SAVED_ENTRY_ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,attempt:attemptPin,maximum_calls:1,entry_calls:1});
  notify({saved_consumer_entry_entered_once:true,target:config.target,entry:sources.entry.pin,original_log_GETs:0});
  // Pass bareIO, never metadataIO, to the unchanged entry. The full finding and
  // original getter bodies remain local inside its same-call reader/77f saver.
  const returned=await entry(bareIO,H,config.capture,e=>onSeal("entry",e));
  need(load(KEYS.entry_calls)===1,"exactly one separate saved entry entered");
  entryReturned=resultProjection(returned);
  store(KEYS.entry_return,entryReturned);
  entryReturnPin=await metadataIO.json(root+"entry-return.json",entryReturned);
  need(completePin(entryReturnPin)&&entryReturnPin.path===root+"entry-return.json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(entryReturned,null,2)+"\n")[k]===entryReturnPin[k]),"complete metadata-only saved-entry return pin");
  store(KEYS.entry_return_pin,entryReturnPin);
  store(KEYS.attempt,{status:"CLOSED_SAVED_CONSUMER_NO_REPLAY",reservation:reservationPin,attempt:attemptPin,entry_return:entryReturnPin,entry_calls:1,original_log_GETs:0});
 }catch(e){
  error=String(e?.stack||e);
  store(KEYS.attempt,{status:"CLOSED_NO_REPLAY",reservation:reservationPin,attempt:attemptPin,entry_calls:load(KEYS.entry_calls),original_log_GETs:0,error});
  notify({root_saved_consumer_stopped:true,controller_mode:CONTROLLER_MODE,run:config.spec.run,job:config.spec.job,error});
 }
 const settled=await Promise.allSettled([pending.entry]);
 if(settled[0].status==="rejected"&&!error)error="saved-entry pin journal did not complete; CLOSED_NO_REPLAY";
 const rows=load(KEYS.physical_pin_journal)||[],physical=rows.filter(row=>row.event.pin);
 const closure={
  schema:"heptatorch.scalar-identity-reuse.production.root-saved-consumer-closure.v1",
  status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_SAVED_CONSUMER_NO_REPLAY",
  controller_mode:CONTROLLER_MODE,target:config.target,spec:config.spec,
  caller_contract:config.caller_contract,reservation:reservationPin,reservation_publication:publication,release:config.release,
  capture:config.capture,original_capture_closure:config.capture_closure,original_capture_publication:config.capture_publication,
  saved_entry_source:sources.entry.pin,durable_entry_attempt:attemptPin,
  entry_return:entryReturned,entry_return_pin:entryReturnPin,entry_calls:load(KEYS.entry_calls),
  original_log_GETs:0,original_combined_entry_calls:0,original_thirteen_state_keys_read_or_written:false,
  physical_pin_journal:{prefix:root+"journal/entry/",event_count:rows.length,physical_pin_count:physical.length,
   durable_journal_count:rows.filter(row=>row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET").length,last:lastJournal.entry},
  no_cache_IO_stats:bareIO?bareIO.stats():null,error,
  complete_finding_or_raw_originals_stored_in_global_state:false,original_evidence_global_cache_bytes:0,
  original_lost_return_must_not_be_retried:true,any_failure_or_unknown_saved_return_permanently_closed:true,
  saved_available_original_bodies_only:true,native_qualification:false,numerical_qualification:false,
  production_SOURCE_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(KEYS.attempt,{status:closure.status,reservation:reservationPin,attempt:attemptPin,entry_return:entryReturnPin,entry_calls:closure.entry_calls,original_log_GETs:0,error});
 store(KEYS.closure,closure);
 notify({saved_consumer_closed:true,status:closure.status,entry_return:entryReturnPin,journal_tail:lastJournal.entry,physical_pin_count:physical.length,entry_calls:closure.entry_calls,original_log_GETs:0});
 const pin=await metadataIO.json(root+"closure.json",closure);
 need(completePin(pin)&&pin.path===root+"closure.json"&&["blob_sha","bytes","sha256"].every(k=>H.identity(JSON.stringify(closure,null,2)+"\n")[k]===pin[k]),"complete saved-consumer closure pin and metadata identities");
 store(KEYS.closure_pin,pin);notify({saved_consumer_closure:pin,status:closure.status,entry_calls:closure.entry_calls,original_log_GETs:0});
 return {pin,value:closure};
}
