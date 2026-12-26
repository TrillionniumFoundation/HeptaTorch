async function executeFixedPSScopeFiveSavedConsumerOnce(H,metadataIO,tools,load,store,notify,config,sources,reservationPin,publication){
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-ps-scope-five-saved-consumer-once: "+m);};
 const same=(a,b)=>{if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));};
 const FIXED_CONFIG={"name":"ps-scope-five-saved-consumer-51988009880-160739479268","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51988009880,"run_attempt":1,"job_id":160739479268,"head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","capture_prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"spec":{"run":51988009880,"job":160739479268,"head":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"handoff":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/HANDOFF.json","blob_sha":"48263a5929e5683bbec2d0fbe7b6bc1bc63794ca","bytes":28471,"sha256":"e11ad1fbf93711fe02557ec823a78ca2b248ded14ba13f800da34a4422676085"},"entry":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/read_and_preserve_capture.js","blob_sha":"ec17bb36a6d35f97cd062438b32faeb106536254","bytes":4023,"sha256":"8c3b6c5ae3f497a369709375e6ef5c2a42a054acac27b42105b5abc4ebbe3f1d"},"persist":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-finite-readback-v1/","caller_contract":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-saved-consumer-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"4b0f74dd9dafc0b39c85e87c7ac020f0aefc839a","bytes":7684,"sha256":"e162e0e4479a37b185531d0eb0e33fc83f886d849b547bf121b91c1ab3ecc791"},"original_caller_contract":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"8d4a8a31a7924ce201904c4b1d26f9363dc79f57","bytes":11132,"sha256":"6c93101d2a5afb6c2afa806539b856f9a4186bac5a27bea9bcea6e3794fb5e9f"},"original_capture_release":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-source-v1/root-first-invocation-release.json","blob_sha":"1d5a680ab0fd317d47483952bb4a73ce32215e2d","bytes":16060,"sha256":"2cf7a3c64d870fee8ba5aabf55bcc552fb9c8e25d1ef253bbe31fb1d9701a7d3"},"release":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-saved-consumer-source-v1/root-first-invocation-release.json","blob_sha":"ba74f00d00a651368552b272584755839056bdc9","bytes":10286,"sha256":"fec1bb2a26fe45fc03b0c4de473960739be4a57bfaa46e05455dc1a1a1ea4471"},"capture":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/capture.json","blob_sha":"1c4f7f795f67328ff6b3cd812270bf37bc084e26","bytes":2539,"sha256":"15df7f4161c4d221d63bf82c8b7abae3f6f0281dec521787ab9513edb51a9edf"},"capture_closure":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-v1/closure.json","blob_sha":"99f670b5389c1789692a6c5b5b513886a97accee","bytes":8767,"sha256":"9403d790eaf51a0004a07451192f12183966b84709fe308413fab4bf1c27001d"},"capture_publication":{"commit":"f51f89539329947ae0e58349855ed821a1f657b8","capture":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/capture.json","blob_sha":"1c4f7f795f67328ff6b3cd812270bf37bc084e26","bytes":2539,"sha256":"15df7f4161c4d221d63bf82c8b7abae3f6f0281dec521787ab9513edb51a9edf"},"closure":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-capture-only-v1/closure.json","blob_sha":"99f670b5389c1789692a6c5b5b513886a97accee","bytes":8767,"sha256":"9403d790eaf51a0004a07451192f12183966b84709fe308413fab4bf1c27001d"}},"counterKeys":["PSScopeFiveSavedConsumer:51988009880:160739479268:entry-calls"]};
 const FIXED_SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"entry":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/read_and_preserve_capture.js","blob_sha":"ec17bb36a6d35f97cd062438b32faeb106536254","bytes":4023,"sha256":"8c3b6c5ae3f497a369709375e6ef5c2a42a054acac27b42105b5abc4ebbe3f1d"}};
 const FIXED_INTENT={"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-saved-consumer-v1/root-durable-once-intent.json","blob_sha":"a852ed942ffa2106fa4c5c55235d46eab44e2c2d","bytes":14843,"sha256":"31b4a81d73c7862773b6e77162c1eb2ce71888d4cd0f7bad5fcb9520845c88d5"};
 const CONTROLLER_MODE="SAVED_CAPTURE_CONSUMER_NO_ORIGINAL_ENDPOINT";
 const KEYS={"entry_calls":"PSScopeFiveSavedConsumer:51988009880:160739479268:entry-calls","attempt":"PSScopeFiveSavedConsumer:51988009880:160739479268:attempt","physical_pin_journal":"PSScopeFiveSavedConsumer:51988009880:160739479268:physical-pin-journal","entry_return":"PSScopeFiveSavedConsumer:51988009880:160739479268:entry-return","entry_return_pin":"PSScopeFiveSavedConsumer:51988009880:160739479268:entry-return-pin","closure":"PSScopeFiveSavedConsumer:51988009880:160739479268:closure","closure_pin":"PSScopeFiveSavedConsumer:51988009880:160739479268:closure-pin","reservation_publication":"PSScopeFiveSavedConsumer:51988009880:160739479268:reservation-publication"};
 const root="continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-saved-consumer-v1/";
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
 need(config.capture.path===config.spec.prefix+"capture.json"&&config.capture_closure.path===config.spec.prefix.slice(0,config.spec.prefix.indexOf("capture/"))+"root-capture-only-v1/closure.json","exact existing PS5 capture and capture-only closure paths");
 need(publication&&typeof publication.commit==="string"&&/^[0-9a-f]{40}$/.test(publication.commit)&&same(publication.reservation,reservationPin)&&same(publication.release,config.release)&&same(load(KEYS.reservation_publication),publication),"separate saved-consumer durable publication proof");
 need(config.capture_publication&&typeof config.capture_publication.commit==="string"&&/^[0-9a-f]{40}$/.test(config.capture_publication.commit)&&same(config.capture_publication.capture,config.capture)&&same(config.capture_publication.closure,config.capture_closure),"fixed root-confirmed complete original capture publication proof");
 requireFreshCallerState();
 const K=await controlJSON(config.caller_contract,"independent eight-key saved-consumer contract");
 need(K.schema==="heptatorch.ps-scope-five.saved-consumer-caller-state-contract.v1"&&K.status==="SOURCE_ONLY_SEPARATE_ONCE_CONSUMER_NO_CALL_AUTHORITY"&&same(K.target,config.target)&&same(K.spec,config.spec)&&same(K.fixed_sources,FIXED_SOURCE_PINS)&&same(K.separate_state_keys,KEYS)&&K.output_root===root&&K.preservation_root===config.persist&&same(K.collector_manifest,config.handoff)&&same(K.original_caller_contract,config.original_caller_contract)&&same(K.original_capture_release,config.original_capture_release),"whole original fixed separate consumer contract, sources and exact eight keys");
 need(K.maximum_saved_entry_calls===1&&Object.is(K.maximum_original_log_GETs,0)&&Object.is(K.maximum_original_combined_entry_calls,0)&&K.release===null&&K.capture===null&&K.capture_closure===null&&K.capture_publication===null&&K.durable_saved_once_intent===null&&K.original_target_must_be_closed_and_published===true&&K.original_target_reopen_or_reset_authorized===false&&K.original_thirteen_state_keys_untouched_by_saved_controller===true&&K.source_only===true,"historical caller contract is not invocation authority; original scope stays closed and untouched");
 const reservation=await controlJSON(reservationPin,"published separate saved-once intent");
 need(reservation.controller_mode===CONTROLLER_MODE&&same(reservation.new_state_keys,KEYS)&&reservation.maximum_saved_entry_calls===1&&Object.is(reservation.maximum_original_log_GETs,0)&&Object.is(reservation.maximum_original_combined_entry_calls,0)&&Object.is(reservation.previous_durable_counts?.entry_calls,0),"one separate saved entry and zero original calls, exact prior counter");
 need(same(reservation.target,config.target)&&same(reservation.spec,config.spec)&&same(reservation.fixed_config,config)&&same(reservation.release,config.release)&&same(reservation.caller_contract,config.caller_contract)&&same(reservation.capture,config.capture)&&same(reservation.capture_closure,config.capture_closure)&&same(reservation.capture_publication,config.capture_publication),"complete fixed reserved target/config and already closed published capture authority");
 need(same(reservation.fixed_sources,FIXED_SOURCE_PINS)&&same(Object.keys(sources).sort(),Object.keys(FIXED_SOURCE_PINS).sort()),"only the two exact whole SOURCE capsule roles");
 for(const [key,source]of Object.entries(sources))need(source&&same(Object.keys(source).sort(),["pin","raw"])&&same(source.pin,FIXED_SOURCE_PINS[key])&&typeof source.raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole fixed source capsule "+key);
 requireFreshCallerState();
 need(same(load(KEYS.reservation_publication),publication),"separate publication proof remains unchanged after intent admission");
 const release=await controlJSON(config.release,"separate saved-consumer invocation release");
 need(release.schema==="heptatorch.ps-scope-five.saved-consumer-release.v1"&&release.status==="APPROVE_EXACT_SAVED_CAPTURE_CONSUMER_AFTER_REVIEW_AND_DURABLE_PUBLICATION"&&release.controller_mode===CONTROLLER_MODE&&release.maximum_saved_entry_calls===1&&Object.is(release.maximum_original_log_GETs,0)&&Object.is(release.maximum_original_combined_entry_calls,0),"exact separate saved-consumer release, never original capture or canonical approval");
 need(same(release.target,config.target)&&same(release.spec,config.spec)&&same(release.fixed_sources,FIXED_SOURCE_PINS)&&same(release.state_keys,KEYS)&&same(release.caller_contract,config.caller_contract)&&same(release.capture,config.capture)&&same(release.capture_closure,config.capture_closure)&&same(release.capture_publication,config.capture_publication),"exact separate release target, sources, state and fixed original capture publication");
 need(release.native_qualification===false&&release.numerical_qualification===false&&release.production_SOURCE_qualification===false,"saved-body preservation grants no production or native qualification");
 const captureClosure=await controlJSON(config.capture_closure,"published original capture-only closure");
 need(captureClosure.schema==="heptatorch.ps-scope-five.root-capture-only-closure.v1"&&["CLOSED_CAPTURE_ONLY_NO_REPLAY","CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY"].includes(captureClosure.status)&&captureClosure.controller_mode==="CAPTURE_ONLY_NO_ENTRY"&&same(captureClosure.target,config.target)&&same(captureClosure.release,config.original_capture_release)&&captureClosure.original_log_GETs===1&&Object.is(captureClosure.bound_entry_calls,0)&&Object.is(captureClosure.saver_calls,0)&&captureClosure.combined_entry_status==="NOT_CALLED","whole original target is CLOSED with one original GET and no original entry/saver");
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
  need(same(Object.keys(event).sort(),["kind","pin","schema"])&&event.schema==="heptatorch.ps-scope-local-identity.finite-save.sealed-pin.v1"&&completePin(event.pin)&&typeof event.kind==="string"&&
   (event.kind==="save-receipt"||/^(complete-derived-metadata|output-index)-(part|manifest)$/.test(event.kind)||/^original-[A-Za-z0-9_]+-(part|manifest)$/.test(event.kind)),
   "unchanged42a complete schema/kind/pin event; no supplied ordinal or raw payload");
  const pin=event.pin;
  need(pin.path.startsWith(config.persist),"all original parts, manifests, derived metadata, index and receipt remain inside the fixed preservation prefix");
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
  const names=["receipt","output_index","complete_result_metadata","original_body_count","status","complete_finite_source_validation","native_qualification","qualification_transferred"];
  need(value&&same(Object.keys(value).sort(),names.slice().sort())&&value.native_qualification===false&&value.qualification_transferred===false,
   "exact unchanged42a eight-field metadata-only return; complete plain finding and original bodies cannot escape");
  need(journaled(value.receipt)&&value.receipt.path===config.persist+"SAVE-RECEIPT.json"&&Number.isSafeInteger(value.original_body_count)&&value.original_body_count>=0&&!Object.is(value.original_body_count,-0)&&typeof value.status==="string"&&typeof value.complete_finite_source_validation==="boolean",
   "journaled receipt and original saver status/counts without a PASS-only filter");
  function storage(descriptor,basename){
   need(descriptor&&same(Object.keys(descriptor).sort(),["identity","manifest","parts","storage"])&&descriptor.storage==="complete-UTF8-parts"&&
    descriptor.identity&&same(Object.keys(descriptor.identity).sort(),["blob_sha","bytes","sha256"])&&
    /^[0-9a-f]{40}$/.test(descriptor.identity.blob_sha)&&/^[0-9a-f]{64}$/.test(descriptor.identity.sha256)&&
    Number.isSafeInteger(descriptor.identity.bytes)&&descriptor.identity.bytes>=0&&!Object.is(descriptor.identity.bytes,-0)&&
    journaled(descriptor.manifest)&&descriptor.manifest.path===config.persist+basename+".complete-manifest.json"&&Array.isArray(descriptor.parts)&&descriptor.parts.length>0,
    "complete original42a metadata storage descriptor and journaled manifest");
   let byteOffset=0;
   for(let n=0;n<descriptor.parts.length;n++){
    const row=descriptor.parts[n];
    need(row&&same(Object.keys(row).sort(),["byte_offset","ordinal","pin"])&&row.ordinal===n&&!Object.is(row.ordinal,-0)&&row.byte_offset===byteOffset&&!Object.is(row.byte_offset,-0)&&
     journaled(row.pin)&&row.pin.path===config.persist+basename+".parts/"+String(n).padStart(4,"0")+".txt",
     "all original storage part locators and local ordinals remain exact");
    byteOffset+=row.pin.bytes;
   }
   need(byteOffset===descriptor.identity.bytes,"complete storage descriptor byte count");
  }
  storage(value.output_index,"OUTPUT-INDEX.json");
  storage(value.complete_result_metadata,"complete-result-metadata.json");
  const rows=load(KEYS.physical_pin_journal)||[];
  need(rows.length>0&&rows.every((row,n)=>row.ordinal===n&&row.status==="JOURNAL_DURABLE_BEFORE_ORIGINAL_GET"&&completePin(row.event.pin)&&completePin(row.journal)),
   "every42a physical event has its locally assigned ordinal and awaited durable journal");
  return Object.fromEntries(names.map(name=>[name,value[name]]));
 }
 let bareIO=null,attemptPin=null,entryReturned=null,entryReturnPin=null,error=null,entryInvoked=false;
 try{
  const attempt={schema:"heptatorch.ps-scope-five.saved-consumer-entry-attempt.v1",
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
  // Pass bareIO, never metadataIO, to the unchanged entry. The complete plain
  // reader result and original bodies remain local inside its same-call42a saver.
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
  schema:"heptatorch.ps-scope-five.root-saved-consumer-closure.v1",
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
