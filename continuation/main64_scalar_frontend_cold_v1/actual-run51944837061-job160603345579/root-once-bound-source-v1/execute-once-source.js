async function executeFixedScalarColdOnce(H,metadataIO,G,tools,load,store,notify,config,sources,reservationPin,publication){
 const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51944837061,"run_attempt":1,"job_id":160603345579,"head_sha":"cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/capture/cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f/160603345579/"};
 const SPEC={"run":51944837061,"job":160603345579,"head":"cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/capture/cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f/160603345579/"};
 const SOURCE_PINS={"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureFactory":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"entry":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/read_and_preserve_capture.js","blob_sha":"64912af4810de58692e0fe8cdff7c0ed471ebbfe","bytes":13037,"sha256":"88a60247601b2b4026d309ec24dd68add073fa532a2bbd6fa39fbcd474facadf"}};
 const COLLECTOR_RELEASE={"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/root-bound-collector-release.json","blob_sha":"e827a26ec6f514887a99ab20863990b4b12b6b48","bytes":7878,"sha256":"64e5febc738e2ec5e30c72cf79a90f18e925508951633c9550381a10e5e41be1"}; // Exact root-reviewed collector release; invocation still requires the published durable once reservation.
 const PERSIST="continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/root-original-readback-v1/";
 const COUNTER_KEYS=["Root:ScalarCold:51944837061:160603345579:OriginalLogGETs","Root:ScalarCold:51944837061:160603345579:EntryCalls"];
 const PUBLICATION_KEY="Root:ScalarColdOnceReservationPublication:51944837061:160603345579";
 const ns="ScalarCold:"+SPEC.run+":"+SPEC.job,root=PERSIST.replace("root-original-readback-v1/","root-once-v1/");
 const captureKey=ns+":capture-attempt",entryKey=ns+":entry-attempt";
 const journalKeys={capture:ns+":capture-pin-journal",entry:ns+":reader-pin-journal"};
 const need=(ok,m)=>{if(!ok)throw Error("root-fixed-scalar-cold-once: "+m);};
  function same(a,b) {
    if(typeof a!==typeof b)return false;
    if(Object.is(a,b))return true;
    if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((key,n)=>key===bk[n]&&same(a[key],b[key]));
  }
 function fields(value,names){
  return value!==null&&typeof value==="object"&&!Array.isArray(value)&&
   same(Object.keys(value).sort(),names.slice().sort());
 }
 function safeCount(value){
  return Number.isSafeInteger(value)&&value>=0&&!Object.is(value,-0);
 }
 function validIdentity(value){
  return fields(value,["blob_sha","bytes","sha256"])&&
   typeof value.blob_sha==="string"&&typeof value.sha256==="string"&&
   /^[0-9a-f]{40}$/.test(value.blob_sha)&&/^[0-9a-f]{64}$/.test(value.sha256)&&safeCount(value.bytes);
 }
 function validPin(pin,prefix){
  return fields(pin,["path","blob_sha","bytes","sha256"])&&typeof pin.path==="string"&&
   pin.path.startsWith(prefix)&&!pin.path.includes("\\")&&
   pin.path.split("/").every(s=>s!==""&&s!=="."&&s!=="..")&&
   validIdentity({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
 }
 const jobKey=String(SPEC.run)+":"+String(SPEC.job);
 const PRIOR_STATE_KEYS=[
  captureKey,entryKey,journalKeys.capture,journalKeys.entry,
  ns+":capture-return",ns+":entry-intent",ns+":entry-return",ns+":entry-return-pin",
  ns+":entry-return-pointer-projection",ns+":entry-return-pointer-projection-pin",
  ns+":root-metadata-pins",ns+":closure",ns+":closure-pin",
  ns+":closure-metadata",ns+":closure-carrier",
  "R309:JobCapture:"+jobKey,"R309:JobCaptureIntent:"+jobKey,
  "R309:JobCaptureResponse:"+jobKey,"R309:JobTerminalRaw:"+jobKey
 ];
 function assertUnused(){
  for(const key of PRIOR_STATE_KEYS)
   need(load(key)===undefined,"any prior attempt, journal, return or closure is an unconditional stop: "+key);
  for(const key of COUNTER_KEYS){
   const value=load(key);
   need(value===undefined||Object.is(value,0),"counter must be absent or exact positive zero: "+key);
  }
  const runStops=load("R92:LogGETStops"),jobStops=load("R309:JobLogGETStops");
  need(runStops===undefined||Array.isArray(runStops),"legacy run stop list must be absent or an array");
  need(jobStops===undefined||Array.isArray(jobStops),"job stop list must be absent or an array");
  need(!(runStops||[]).some(value=>String(value)===String(SPEC.run)),"legacy run transport is CLOSED");
  need(!(jobStops||[]).some(value=>String(value)===jobKey),"exact job transport is CLOSED");
 }
 need(COLLECTOR_RELEASE!==null,"UNBOUND collector release; this SOURCE draft cannot authorize an invocation");
 need(validPin(COLLECTOR_RELEASE,""),"a complete fixed collector release pin is required");
 const fixedConfig={target:TARGET,spec:SPEC,persist:PERSIST,counterKeys:COUNTER_KEYS,release:COLLECTOR_RELEASE};
 need(fields(config,["target","spec","persist","counterKeys","release"])&&same(config,fixedConfig),
  "exact fixed config fieldset, target, scopes, counter keys and release");
 need(publication&&/^[0-9a-f]{40}$/.test(publication.commit)&&
  load(PUBLICATION_KEY)?.commit===publication.commit,"published durable root reservation");
 assertUnused();
 need(fields(sources,["noCacheIO","captureFactory","entry"]),"exact three fixed source capsules");
 for(const key of Object.keys(SOURCE_PINS)){
  const source=sources[key];
  need(fields(source,["pin","raw"])&&validPin(source.pin,"")&&same(source.pin,SOURCE_PINS[key])&&
   typeof source.raw==="string","exact pin/raw fixed source capsule "+key);
  const sourceIdentity=H.identity(source.raw);
  need(validIdentity(sourceIdentity)&&same(sourceIdentity,{
   blob_sha:SOURCE_PINS[key].blob_sha,bytes:SOURCE_PINS[key].bytes,sha256:SOURCE_PINS[key].sha256}),
   "whole fixed source three identities "+key);
 }
 need(validPin(reservationPin,root)&&reservationPin.path===root+"root-durable-once-intent.json"&&
  reservationPin.bytes>0,"exact published durable reservation path and four-field pin");
 const reservationRaw=await metadataIO.read(reservationPin);
 need(typeof reservationRaw==="string"&&same(H.identity(reservationRaw),{
  blob_sha:reservationPin.blob_sha,bytes:reservationPin.bytes,sha256:reservationPin.sha256}),
  "whole reservation three identities before parsing");
 const reservation=JSON.parse(reservationRaw);
 need(reservation.maximum_original_log_GETs===1&&reservation.maximum_bound_entry_calls===1&&
  fields(reservation.previous_durable_counts,["original_log_GETs","entry_calls"])&&
  Object.is(reservation.previous_durable_counts.original_log_GETs,0)&&
  Object.is(reservation.previous_durable_counts.entry_calls,0),"explicit fresh exact-zero one-call budgets");
 need(same(reservation.target,TARGET)&&same(reservation.spec,SPEC)&&
  same(reservation.collector_release,COLLECTOR_RELEASE)&&
  fields(reservation.fixed_config,["target","spec","persist","counterKeys","release"])&&
  same(reservation.fixed_config,fixedConfig)&&same(reservation.fixed_sources,SOURCE_PINS),
  "reservation binds the entire fixed config and three source pins");
 const observation=reservation.completed_observation,run=observation&&observation.run,job=observation&&observation.selected_job;
 need(run&&job&&run.status==="completed"&&job.status==="completed"&&
  typeof run.conclusion==="string"&&run.conclusion.length>0&&
  typeof job.conclusion==="string"&&job.conclusion.length>0&&
  run.repository?.full_name===TARGET.repository&&"refs/heads/"+run.head_branch===TARGET.ref&&
  run.event==="push"&&run.id===TARGET.run_id&&run.run_attempt===TARGET.run_attempt&&
  run.head_sha===TARGET.head_sha&&run.path===TARGET.workflow_path&&run.name===TARGET.workflow_name&&
  job.id===TARGET.job_id&&job.run_id===TARGET.run_id&&job.run_attempt===TARGET.run_attempt&&
  job.head_sha===TARGET.head_sha&&"refs/heads/"+job.head_branch===TARGET.ref&&
  job.name===TARGET.job_name&&job.workflow_name===TARGET.workflow_name&&
  SPEC.run===TARGET.run_id&&SPEC.job===TARGET.job_id&&SPEC.head===TARGET.head_sha&&
  SPEC.workflow_path===TARGET.workflow_path&&SPEC.job_name===TARGET.job_name&&
  SPEC.prefix===TARGET.capture_prefix,
  "all ten target relations and completed run/job identity; failure conclusions remain admissible");
 need(Array.isArray(job.steps)&&job.steps.every(step=>step&&typeof step==="object"&&!Array.isArray(step)&&
  Number.isSafeInteger(step.number)&&step.number>0&&typeof step.name==="string"&&step.name.length>0&&
  typeof step.status==="string"&&step.status.length>0&&
  (step.conclusion===null||typeof step.conclusion==="string"))&&
  new Set(job.steps.map(step=>step.number)).size===job.steps.length,
  "complete original step records without invented success; an empty failed-job step list is preserved");
 // No await may occur between this repeated admission and the synchronous reservation/reset below.
 assertUnused();
 store(captureKey,{status:"ENTERED_ONCE_NO_RETRY",reservation:reservationPin,publication,maximum_calls:1});
 store(config.counterKeys[0],0);store(config.counterKeys[1],0);
 notify({root_actual_call_reserved:reservationPin,target:config.target,original_GET_limit:1,entry_limit:1});
 const pending={capture:Promise.resolve(),entry:Promise.resolve()},lastJournal={capture:null,entry:null};
 // Derived root metadata only. Original bodies stay inside fixed71a/77f.
 // metadataIO.put must CREATE then independently whole-GET, matching the cached root IO.
 async function saveMetadata(path,value){
  const raw=JSON.stringify(value,null,2)+"\n";
  const identity=H.identity(raw),limit=400000,created=[];
  async function putMetadata(partPath,text){
   const expected={path:partPath,...H.identity(text)};
   need(expected.bytes<=limit,"bounded complete root metadata part");
   const pin=await metadataIO.put(partPath,text);
   need(same(pin,expected),"root metadata CREATE and whole GET identity");
   const rows=load(ns+":root-metadata-pins")||[];
   store(ns+":root-metadata-pins",[...rows,pin]);
   notify({sealed_root_metadata_pin:pin,original_body:false});
   created.push(pin);return pin;
  }
  if(identity.bytes<=limit){
   const pin=await putMetadata(path,raw);
   return {pin,storage:"whole-file",identity,pins:created};
  }
  const parts=[],wholePieces=[];let start=0,cursor=0,size=0,offset=0;
  async function seal(end){
   const text=raw.slice(start,end),pin=await putMetadata(path+".parts/"+String(parts.length).padStart(4,"0")+".txt",text);
   need(pin.bytes===size,"codepoint-safe root metadata part");
   parts.push({ordinal:parts.length,byte_offset:offset,pin});wholePieces.push(text);offset+=pin.bytes;start=end;size=0;
  }
  while(cursor<raw.length){
   const cp=raw.codePointAt(cursor),width=cp>65535?2:1,bytes=cp<128?1:cp<2048?2:cp<65536?3:4;
   if(size+bytes>limit)await seal(cursor);
   size+=bytes;cursor+=width;
  }
  if(start<raw.length||parts.length===0)await seal(raw.length);
  need(offset===identity.bytes&&wholePieces.join("")===raw,"complete derived metadata byte-for-byte join");
  const manifest={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:path,whole_identity:identity,
   parts,whole_forward_join_verified:true,partial_body_not_substituted:true,original_body:false,logical_whole_blob_created:false};
  const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
  need(H.identity(manifestRaw).bytes<=limit,"bounded metadata bootstrap manifest");
  const pin=await putMetadata(path+".complete-manifest.json",manifestRaw);
  return {pin,storage:"complete-UTF8-parts",identity,parts,pins:created};
 }
 function onSeal(phase,event){
  need(phase==="capture"||phase==="entry","exact journal phase");
  need(event&&typeof event.kind==="string","metadata-only sealed event");
  const keys=Object.keys(event).sort(),isPin=Object.prototype.hasOwnProperty.call(event,"pin");
  const list=load(journalKeys[phase])||[],ordinal=list.length;
  if(phase==="capture"){
   need(same(keys,["kind","pin"])&&event.kind==="original-capture-physical-pin","fixed71a capture event");
  }else if(event.kind==="physical-part"){
   need(same(keys,["context","kind","pin","reused_identical_blob"])&&
    typeof event.reused_identical_blob==="boolean"&&event.context,"fixed77f physical event");
   const c=event.context,ck=Object.keys(c).sort();
   need((same(ck,["byte_offset","label","ordinal"])&&typeof c.label==="string"&&
    Number.isSafeInteger(c.ordinal)&&c.ordinal>=0&&Number.isSafeInteger(c.byte_offset)&&c.byte_offset>=0)||
    (same(ck,["kind"])&&["output-index","output-index-manifest"].includes(c.kind)),"bounded metadata-only77f context");
  }else if(event.kind==="readback-session"){
   need(same(keys,["index","kind","pin"])&&validPin(event.index,PERSIST)&&
    event.pin.path===PERSIST+"READBACK-SESSION.json"&&
    list.some(r=>r.event.pin&&same(r.event.pin,event.index)),"fixed1913 session and prior index pin");
  }else{
   need(event.kind==="complete"&&!isPin&&
    same(keys,["common_report_preserved","index","kind","original_body_roles","physical_paths"])&&
    validPin(event.index,PERSIST)&&Number.isSafeInteger(event.original_body_roles)&&
    event.original_body_roles>=0&&event.original_body_roles<=538&&
    Number.isSafeInteger(event.physical_paths)&&
    event.physical_paths===list.filter(r=>r.event.kind==="physical-part").length&&
    typeof event.common_report_preserved==="boolean"&&
    list.some(r=>r.event.pin&&same(r.event.pin,event.index)),"77f completion marker has no new physical pin");
  }
  if(isPin)need(validPin(event.pin,phase==="capture"?SPEC.prefix:PERSIST),"exact journaled output scope");
  const row={ordinal,event,physical_output_pin:isPin,status:"SEALED_EVENT_JOURNAL_PENDING",journal:null};
  // Append before any await. Later completions reload the current array before replacing only their own row.
  store(journalKeys[phase],[...list,row]);
  notify(isPin?{sealed_original_pin:event.pin,phase,ordinal}:
   {saved_originals_completion_event:event,phase,ordinal,new_physical_pin:false});
  const task=pending[phase].then(async()=>{
   const journal={schema:"heptatorch.root-actual-sealed-pin-journal.v1",reservation:reservationPin,
    target:config.target,phase,ordinal,previous:lastJournal[phase],event,physical_output_pin:isPin,
    raw_evidence_cached:false,original_blob_readback_not_yet_performed:isPin,
    completion_marker_not_a_new_pin:!isPin};
   const journalSaved=await saveMetadata(root+"journal/"+phase+"/"+String(ordinal).padStart(4,"0")+".json",journal),jp=journalSaved.pin;
   need(journalSaved.storage==="whole-file","each individual pin journal is a complete small metadata file");
   lastJournal[phase]=jp;
   const rows=load(journalKeys[phase])||[];
   rows[ordinal]={...rows[ordinal],status:isPin?"JOURNAL_DURABLE_BEFORE_ORIGINAL_GET":"COMPLETION_MARKER_JOURNAL_DURABLE",journal:jp};
   store(journalKeys[phase],rows);notify({sealed_pin_journal:jp,phase,ordinal,physical_output_pin:isPin});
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
   need(Object.is(load(config.counterKeys[0]),0),"sole original log GET unused at exact positive zero");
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
  const intent={schema:"heptatorch.scalar-cold.root-bound-entry-once-intent.v1",target:config.target,reservation:reservationPin,capture:capture.capture,entry:sources.entry.pin,release:config.release,maximum_entry_calls:1,original_GETs:load(config.counterKeys[0]),lost_or_unknown_return:"CLOSED_NO_REPLAY",raw_evidence_cache_bytes:0};
  entryIntent=(await saveMetadata(root+"entry-intent.json",intent)).pin;store(ns+":entry-intent",entryIntent);notify({bound_entry_intent:entryIntent});
  need(load(entryKey)===undefined&&Object.is(load(config.counterKeys[1]),0),"entry attempt absent and counter exact positive zero");
  store(entryKey,{status:"ENTERED_ONCE_NO_RETRY",intent:entryIntent});store(config.counterKeys[1],1);
  notify({bound_entry_entered_once:true,entry:sources.entry.pin,capture:capture.capture});
  let returned=await Function(sources.entry.raw)()(bareIO,H,capture.capture,e=>onSeal("entry",e));
  need(fields(returned,["schema","receipt","index","value","pins","index_parts","finding",
    "diagnostic_originals","qualification_granted","root_must_close_without_retry"])&&
   returned.schema==="heptatorch.main-thread-diagnostic.saved-result.v1"&&
   returned.root_must_close_without_retry===true&&returned.qualification_granted===false,
   "exact fixed1913 return fieldset; retain no original return object");
  need(fields(returned.value,["schema","status","capture","target","actual_reader_invocations",
    "original_body_roles","roles","complete_cold_report","finding","integrity"])&&
   returned.value.schema==="heptatorch.complete-original-reader-persistence.v1"&&
   returned.value.status==="COMPLETE_AVAILABLE_ORIGINAL_BODIES_PRESERVED_WITHOUT_QUALIFICATION"&&
   same(returned.value.capture,capture.capture)&&same(returned.value.target,TARGET)&&
   returned.value.actual_reader_invocations===1&&safeCount(returned.value.original_body_roles)&&
   returned.value.original_body_roles<=538&&Array.isArray(returned.value.roles)&&
   returned.value.roles.length===returned.value.original_body_roles&&
   returned.finding&&returned.finding.schema==="heptatorch.fixed-main4403-main-thread-capture-readback.finding.v1"&&
   ["FIXED_NEW_ARCHIVE_CAPTURE_REQUIRED_REPORT_BODIES_READ_NO_QUALIFICATION",
    "INCOMPLETE_FIXED_NEW_ARCHIVE_CAPTURE_VISIBLE_REPORTS_READ"].includes(returned.finding.status)&&
   same(returned.finding.target,TARGET)&&same(returned.finding.capture,capture.capture)&&
   Array.isArray(returned.finding.roles)&&returned.finding.roles.length===538&&
   returned.finding.roles.filter(row=>row.original_body_verified===true).length===returned.value.original_body_roles,
   "fixed metadata identities and role counts without serializing original finding values");
  const entryRows=load(journalKeys.entry),metadataPins=load(ns+":root-metadata-pins");
  need(Array.isArray(entryRows)&&entryRows.length>2&&Array.isArray(metadataPins),
   "complete durable entry event journal is present");
  for(let n=0;n<entryRows.length;n++){
   const row=entryRows[n],hasPin=row.event&&Object.prototype.hasOwnProperty.call(row.event,"pin");
   need(fields(row,["ordinal","event","physical_output_pin","status","journal"])&&
    Object.is(row.ordinal,n)&&row.physical_output_pin===hasPin&&
    row.status===(hasPin?"JOURNAL_DURABLE_BEFORE_ORIGINAL_GET":"COMPLETION_MARKER_JOURNAL_DURABLE")&&
    validPin(row.journal,root)&&row.journal.path===root+"journal/entry/"+String(n).padStart(4,"0")+".json"&&
    row.journal.bytes<=400000&&metadataPins.filter(pin=>same(pin,row.journal)).length===1,
    "each returned entry event has one completed durable metadata journal");
  }
  const physicalRows=entryRows.filter(row=>row.event.kind==="physical-part");
  const completionRows=entryRows.filter(row=>row.event.kind==="complete");
  const sessionRows=entryRows.filter(row=>row.event.kind==="readback-session");
  need(completionRows.length===1&&sessionRows.length===1&&
   completionRows[0].ordinal===physicalRows.length&&sessionRows[0].ordinal===physicalRows.length+1&&
   entryRows.length===physicalRows.length+2&&
   physicalRows.every((row,n)=>row.ordinal===n)&&
   new Set(physicalRows.map(row=>row.event.pin.path)).size===physicalRows.length,
   "fixed77f physical events then no-pin completion then fixed1913 session");
  const completeRow=completionRows[0],sessionRow=sessionRows[0],indexRow=physicalRows[physicalRows.length-1];
  need(Array.isArray(returned.pins)&&returned.pins.length===physicalRows.length+1&&
   returned.pins.every((pin,n)=>validPin(pin,PERSIST)&&pin.bytes<=400000&&
    same(pin,n<physicalRows.length?physicalRows[n].event.pin:sessionRow.event.pin))&&
   validPin(returned.receipt,PERSIST)&&returned.receipt.path===PERSIST+"READBACK-SESSION.json"&&
   same(returned.receipt,sessionRow.event.pin)&&same(returned.index,indexRow.event.pin)&&
   same(returned.index,completeRow.event.index)&&same(returned.index,sessionRow.event.index)&&
   completeRow.event.original_body_roles===returned.value.original_body_roles&&
   completeRow.event.physical_paths===physicalRows.length&&
   completeRow.event.common_report_preserved===(returned.value.complete_cold_report!==null),
   "all returned physical pins, index and session match the already durable event journals");
  function copyIdentity(value){
   need(validIdentity(value),"explicit three-field carrier identity");
   return {blob_sha:value.blob_sha,bytes:value.bytes,sha256:value.sha256};
  }
  function copyPin(value){
   need(validPin(value,""),"explicit four-field metadata pin");
   return {path:value.path,blob_sha:value.blob_sha,bytes:value.bytes,sha256:value.sha256};
  }
  function projectUTF8Carrier(value,label,accessor){
   need(fields(value,["source_accessor","original_identity","storage_encoding","carrier_identity",
     "carrier_bytes","physical_part_limit","parts","complete_original_preserved","logical_whole_blob_not_created"])&&
    value.source_accessor===accessor&&value.storage_encoding==="utf8"&&
    validIdentity(value.original_identity)&&validIdentity(value.carrier_identity)&&
    same(value.original_identity,value.carrier_identity)&&safeCount(value.carrier_bytes)&&
    value.carrier_bytes>0&&value.carrier_bytes===value.carrier_identity.bytes&&
    value.physical_part_limit===400000&&value.complete_original_preserved===true&&
    value.logical_whole_blob_not_created===true&&Array.isArray(value.parts)&&value.parts.length>0,
    "exact nine-field77f UTF8 metadata carrier "+label);
   const parts=[];let offset=0,firstJournalOrdinal=null,lastJournalOrdinal=null;
   for(let n=0;n<value.parts.length;n++){
    const part=value.parts[n];
    need(fields(part,["ordinal","byte_offset","pin"])&&Object.is(part.ordinal,n)&&
     Object.is(part.byte_offset,offset)&&validPin(part.pin,PERSIST)&&
     part.pin.bytes>0&&part.pin.bytes<=400000&&
     part.pin.path===PERSIST+"bodies/"+label+"/"+String(n).padStart(4,"0")+".utf8.txt",
     "complete ordered metadata part identity "+label);
    const matches=physicalRows.filter(row=>same(row.event.pin,part.pin));
    need(matches.length===1&&same(matches[0].event.context,{label,ordinal:n,byte_offset:offset})&&
     (lastJournalOrdinal===null||matches[0].ordinal===lastJournalOrdinal+1),
     "carrier part and context bound to one consecutive durable journal "+label);
    if(firstJournalOrdinal===null)firstJournalOrdinal=matches[0].ordinal;
    lastJournalOrdinal=matches[0].ordinal;
    parts.push({ordinal:n,byte_offset:offset,pin:copyPin(part.pin)});
    offset+=part.pin.bytes;need(safeCount(offset),"safe complete carrier byte count");
   }
   need(offset===value.carrier_bytes,"all metadata carrier bytes accounted for");
   return {carrier:{
     source_accessor:accessor,original_identity:copyIdentity(value.original_identity),storage_encoding:"utf8",
     carrier_identity:copyIdentity(value.carrier_identity),carrier_bytes:offset,physical_part_limit:400000,
     parts,complete_original_preserved:true,logical_whole_blob_not_created:true},
    first_journal_ordinal:firstJournalOrdinal,last_journal_ordinal:lastJournalOrdinal};
  }
  const findingProjection=projectUTF8Carrier(returned.value.finding,"derived-finding","unchanged-reader-finding");
  let indexStorage,indexBodyIdentity,indexPartCount;
  if(returned.index_parts===null){
   need(returned.index.path===PERSIST+"OUTPUT-INDEX.json"&&
    same(indexRow.event.context,{kind:"output-index"})&&
    findingProjection.last_journal_ordinal+1===indexRow.ordinal,
    "whole index is the next durable physical event after derived finding");
   indexStorage="whole-file";indexBodyIdentity={blob_sha:returned.index.blob_sha,bytes:returned.index.bytes,sha256:returned.index.sha256};
   indexPartCount=1;
  }else{
   const indexProjection=projectUTF8Carrier(returned.index_parts,"output-index","persistence-index");
   need(returned.index.path===PERSIST+"OUTPUT-INDEX.parts.json"&&
    same(indexRow.event.context,{kind:"output-index-manifest"})&&
    indexProjection.carrier.carrier_bytes>400000&&
    findingProjection.last_journal_ordinal+1===indexProjection.first_journal_ordinal&&
    indexProjection.last_journal_ordinal+1===indexRow.ordinal,
    "multipart index and final manifest follow the finding in durable journal order");
   indexStorage="complete-UTF8-parts";indexBodyIdentity=copyIdentity(indexProjection.carrier.carrier_identity);
   indexPartCount=indexProjection.carrier.parts.length;
  }
  // Explicit metadata only. Never copy returned.value, returned.finding, role values or diagnostic reports into store.
  entryResult={schema:"heptatorch.scalar-cold.root-returned-entry-pointer-projection.v1",
   original_return_schema:"heptatorch.main-thread-diagnostic.saved-result.v1",actual_entry_return_received:true,
   receipt:copyPin(returned.receipt),index:copyPin(returned.index),
   index_storage:indexStorage,index_body_identity:copyIdentity(indexBodyIdentity),index_part_count:indexPartCount,
   derived_finding_carrier:findingProjection.carrier,
   original_body_roles:returned.value.original_body_roles,physical_output_paths:returned.pins.length,
   original_reader_status:returned.finding.status,
   persistence_journals:{index:copyPin(indexRow.journal),completion:copyPin(completeRow.journal),
    session:copyPin(sessionRow.journal),derived_finding_first_ordinal:findingProjection.first_journal_ordinal,
    derived_finding_part_count:findingProjection.carrier.parts.length,all_returned_pin_paths_accounted_for:true},
   full_return_object_cached:false,pointer_projection_not_original_entry_return:true,qualification_granted:false};
  returned=null;
  store(ns+":entry-return-pointer-projection",entryResult);
  entryReturn=(await saveMetadata(root+"entry-return-pointer-projection.json",entryResult)).pin;
  store(ns+":entry-return-pointer-projection-pin",entryReturn);
  store(entryKey,{status:"CLOSED_RETURNED_NO_REPLAY",intent:entryIntent,return_pointer_projection:entryReturn});
 }catch(e){
  error=String(e?.stack||e);
  store(captureKey,{status:"CLOSED_NO_REPLAY",reservation:reservationPin,capture:capture?.capture||null,original_GETs:load(config.counterKeys[0]),error});
  if(load(entryKey))store(entryKey,{...load(entryKey),status:"CLOSED_NO_REPLAY",error});
  notify({root_actual_once_stopped:true,run:config.spec.run,job:config.spec.job,error});
 }
 await Promise.allSettled([pending.capture,pending.entry]);
 const closure={
   schema:"heptatorch.scalar-cold.root-actual-once-closure.v1",
   status:error?"CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY":"CLOSED_RETURNED_NO_REPLAY",
   target:config.target,reservation:reservationPin,reservation_publication:publication,
   capture,entry_intent:entryIntent,entry_return_pointer_projection:entryReturn,
   entry_result_pointer_projection:entryResult,full_original_entry_return_not_cached:true,
   original_log_GETs:load(config.counterKeys[0]),bound_entry_calls:load(config.counterKeys[1]),
   capture_pin_journal:load(journalKeys.capture)||[],reader_event_journal:load(journalKeys.entry)||[],
   reader_completion_event_is_not_new_physical_pin:true,
   root_metadata_pins_before_closure:load(ns+":root-metadata-pins")||[],
   no_cache_IO_stats:bareIO?bareIO.stats():null,error,
   original_evidence_global_cache_bytes:0,original_lost_return_must_not_be_retried:true,
   native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"
 };
 store(ns+":closure-metadata",closure);
 const savedClosure=await saveMetadata(root+"closure.json",closure),pin=savedClosure.pin;
 store(ns+":closure-carrier",savedClosure);
 notify({actual_once_closure:pin,carrier:savedClosure,status:closure.status,
  original_log_GETs:closure.original_log_GETs,bound_entry_calls:closure.bound_entry_calls});
 return {pin,carrier:savedClosure,value:closure};
}
