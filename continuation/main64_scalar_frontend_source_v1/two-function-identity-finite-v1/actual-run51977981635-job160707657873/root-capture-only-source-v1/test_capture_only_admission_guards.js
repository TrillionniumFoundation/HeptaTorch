async function testCaptureOnlyAdmissionGuards(H, source, config, sourcePins, capsuleBodies, keys, completedObservation, parentRelease, parentIntent) {
 "use strict";
 const need=(ok,message)=>{if(!ok)throw Error("isolated capture-only guard fixture: "+message);};
 const clone=value=>JSON.parse(JSON.stringify(value));
 const idKeys=["blob_sha","bytes","sha256"],sentinel="ISOLATED_STOP_BEFORE_CAPTURE_RESERVATION";
 need(source&&typeof source.raw==="string"&&idKeys.every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole UNBOUND controller source");
 need(config.release===null&&Object.keys(keys).length===13,"literal-null source and inherited thirteen keys");
 const oldLiteral=" const FIXED_CONFIG="+JSON.stringify(config)+";";
 need(source.raw.split(oldLiteral).length===2,"one complete unbound config literal");
 const root=config.persist.slice(0,-"root-finite-readback-v1/".length)+"root-capture-only-v1/";
 const fnName="executeFixedScalarTwoFunctionIdentityTwelveCaptureOnlyOnce";
 const cases=[
  {name:"literal-null source cannot read or reserve",mode:"unbound",expect:"UNBOUND:",reads:0,writes:0},
  {name:"caller cannot fill the UNBOUND release argument",mode:"unbound-caller-substitution",expect:"single complete fixed config",reads:0,writes:0},
  {name:"valid isolated capture-only authority reaches only the pre-capture sentinel",expect:sentinel,reads:2,writes:1},
  {name:"original counter one is already consumed",edit:c=>c.state.set(keys.original_log_GETs,1),expect:"exact positive zero",reads:0,writes:0},
  {name:"original counter absent is not initialized",edit:c=>c.state.delete(keys.original_log_GETs),expect:"exact positive zero",reads:0,writes:0},
  {name:"original counter null is not zero",edit:c=>c.state.set(keys.original_log_GETs,null),expect:"exact positive zero",reads:0,writes:0},
  {name:"original counter negative zero is rejected",edit:c=>c.state.set(keys.original_log_GETs,-0),expect:"exact positive zero",reads:0,writes:0},
  {name:"entry counter one cannot be bypassed by capture-only mode",edit:c=>c.state.set(keys.entry_calls,1),expect:"exact positive zero",reads:0,writes:0},
  {name:"entry counter absent is not initialized",edit:c=>c.state.delete(keys.entry_calls),expect:"exact positive zero",reads:0,writes:0},
  {name:"entry counter null is rejected",edit:c=>c.state.set(keys.entry_calls,null),expect:"exact positive zero",reads:0,writes:0},
  {name:"entry counter negative zero is rejected",edit:c=>c.state.set(keys.entry_calls,-0),expect:"exact positive zero",reads:0,writes:0},
  {name:"closed exact run is rejected",edit:c=>c.state.set("R92:LogGETStops",[String(config.spec.run)]),expect:"exact run is already closed",reads:0,writes:0},
  {name:"closed exact run-job is rejected",edit:c=>c.state.set("R309:JobLogGETStops",[c.jobKey]),expect:"exact job is already reserved",reads:0,writes:0},
  {name:"malformed run stop list is rejected",edit:c=>c.state.set("R92:LogGETStops",{}),expect:"stop list must be absent",reads:0,writes:0},
  {name:"malformed job stop list is rejected",edit:c=>c.state.set("R309:JobLogGETStops",{}),expect:"stop list must be absent",reads:0,writes:0},
  {name:"unrelated bare job intent is not this run-job identity",edit:c=>c.state.set("R309:JobCaptureIntent:"+config.spec.job,{}),expect:sentinel,reads:2,writes:1},
  {name:"caller cannot change the fixed release pin",edit:c=>{c.config.release.sha256="0".repeat(64);},expect:"single complete fixed config",reads:0,writes:0},
  {name:"caller cannot expand the complete fixed config fieldset",edit:c=>{c.config.extra=true;},expect:"single complete fixed config",reads:0,writes:0},
  {name:"reservation wrong bytes are rejected",reservationSuffix:" ",expect:"whole durable reservation identity",reads:1,writes:0},
  {name:"release wrong bytes are rejected",releaseSuffix:" ",expect:"whole capture-only release identity",reads:2,writes:0},
  {name:"expanded original endpoint reservation budget is rejected",edit:c=>{c.reservation.maximum_original_log_GETs=2;},expect:"explicit fresh one-GET and zero-entry budgets",reads:1,writes:0},
  {name:"old one-entry reservation is rejected",edit:c=>{c.reservation.maximum_bound_entry_calls=1;},expect:"explicit fresh one-GET and zero-entry budgets",reads:1,writes:0},
  {name:"negative-zero entry reservation budget is rejected",edit:c=>{c.reservation.maximum_bound_entry_calls=-0;},encodeNegativeZero:true,expect:"explicit fresh one-GET and zero-entry budgets",reads:1,writes:0},
  {name:"new state-key family cannot replace the inherited keys",edit:c=>{c.reservation.new_state_keys.entry_calls+=":other";},expect:"same thirteen keys",reads:1,writes:0},
  {name:"parent intent provenance must remain exact",edit:c=>{c.reservation.supersedes_unentered_parent_intent.sha256="0".repeat(64);},expect:"same thirteen keys",reads:1,writes:0},
  {name:"reserved target mismatch is rejected",edit:c=>{c.reservation.target.job_id+=1;},expect:"complete reserved target",reads:1,writes:0},
  {name:"incomplete run observation is rejected",edit:c=>{c.reservation.completed_observation.run.status="queued";},expect:"root requires both completed",reads:1,writes:0},
  {name:"incomplete job observation is rejected",edit:c=>{c.reservation.completed_observation.selected_job.status="queued";},expect:"root requires both completed",reads:1,writes:0},
  {name:"completed wrong job identity is rejected",edit:c=>{c.reservation.completed_observation.selected_job.id+=1;},expect:"complete observed actual target",reads:1,writes:0},
  {name:"completed wrong run workflow name is rejected",edit:c=>{c.reservation.completed_observation.run.name="other";},expect:"complete observed actual target",reads:1,writes:0},
  {name:"completed wrong branch is rejected",edit:c=>{c.reservation.completed_observation.run.head_branch="other";},expect:"complete observed actual target",reads:1,writes:0},
  {name:"completed wrong event is rejected",edit:c=>{c.reservation.completed_observation.run.event="workflow_dispatch";},expect:"complete observed actual target",reads:1,writes:0},
  {name:"completed wrong job workflow name is rejected",edit:c=>{c.reservation.completed_observation.selected_job.workflow_name="other";},expect:"complete observed actual target",reads:1,writes:0},
  {name:"steps must remain an actual array",edit:c=>{c.reservation.completed_observation.selected_job.steps=null;},expect:"complete observed actual target",reads:1,writes:0},
  {name:"changed original entry SOURCE is rejected despite never being called",edit:c=>{c.sources.entry.raw+="\n";},expect:"whole fixed source capsule entry",reads:1,writes:0},
  {name:"SOURCE capsule fieldset cannot hide a body or callable",edit:c=>{c.sources.captureFactory.extra=true;},expect:"whole fixed source capsule captureFactory",reads:1,writes:0},
  {name:"old collector-release schema is not capture-only authority",authority:r=>{r.schema="heptatorch.source-identity-finite.root-bound-collector-release.v1";},expect:"new exact capture-only authorization",reads:2,writes:0},
  {name:"a draft release is not an invocation approval",authority:r=>{r.status="SOURCE_PENDING_REVIEW";},expect:"new exact capture-only authorization",reads:2,writes:0},
  {name:"new authority cannot allow a combined entry",authority:r=>{r.maximum_bound_entry_calls=1;},expect:"new exact capture-only authorization",reads:2,writes:0},
  {name:"new authority cannot drop independent read-only verification",authority:r=>{r.read_only_validation_required=false;},expect:"new exact capture-only authorization",reads:2,writes:0},
  {name:"new authority cannot supply a finite result",authority:r=>{r.actual_finite_result={status:"PASS"};},expect:"new exact capture-only authorization",reads:2,writes:0},
  {name:"new authority cannot replace the inherited state keys",authority:r=>{r.state_keys.capture_attempt+=":other";},expect:"complete capture-only release target",reads:2,writes:0},
  {name:"new authority cannot grant native qualification",authority:r=>{r.native_qualification=true;},expect:"published release grants capture only",reads:2,writes:0}
 ];
 for(const role of ["capture_attempt","entry_attempt","capture_pin_journal","reader_pin_journal","capture_return","entry_intent","entry_return","entry_return_pin","closure","closure_pin"]){
  cases.push({name:"defined null "+role+" is an unconditional stop",edit:c=>c.state.set(keys[role],null),expect:"unconditional stop",reads:0,writes:0});
 }
 for(const prefix of ["R309:JobCapture:","R309:JobCaptureIntent:","R309:JobCaptureResponse:","R309:JobTerminalRaw:"]){
  cases.push({name:"defined exact-job marker "+prefix+" cannot be bypassed",edit:c=>c.state.set(prefix+c.jobKey,null),expect:"exact-job R309",reads:0,writes:0});
 }
 for(const phase of ["reservation","release"]){
  const reads=phase==="reservation"?1:2;
  cases.push({name:"original counter mutation during "+phase+" read is rejected",afterPhase:phase,after:c=>c.state.set(keys.original_log_GETs,1),expect:"exact positive zero",reads,writes:0});
  cases.push({name:"entry counter mutation during "+phase+" read is rejected",afterPhase:phase,after:c=>c.state.set(keys.entry_calls,1),expect:"exact positive zero",reads,writes:0});
  cases.push({name:"legacy capture mutation during "+phase+" read is rejected",afterPhase:phase,after:c=>c.state.set("R309:JobCaptureResponse:"+c.jobKey,{}),expect:"exact-job R309",reads,writes:0});
  cases.push({name:"publication mutation during "+phase+" read is rejected",afterPhase:phase,after:c=>c.state.set(keys.reservation_publication,{commit:"b".repeat(40)}),expect:"publication proof remains unchanged",reads,writes:0});
 }
 const rows=[];
 for(const item of cases){
  const authority={
   schema:"heptatorch.scalar-source.two-function-identity-reuse.capture-only-release.v1",
   status:"APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION",
   controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
   close_target_after_capture:true,read_only_validation_required:true,actual_finite_result:null,
   target:clone(config.target),spec:clone(config.spec),fixed_sources:clone(sourcePins),state_keys:clone(keys),
   parent_release:clone(parentRelease),supersedes_unentered_parent_intent:clone(parentIntent),
   preserved_finite_contract_source:clone(parentRelease),native_qualification:false,
   numerical_qualification:false,production_SOURCE_qualification:false,
   isolated_fixture_only:true,not_a_published_invocation_authority:true
  };
  if(item.authority)item.authority(authority);
  const releaseRaw=JSON.stringify(authority,null,2)+"\n";
  const releasePin={path:root+"isolated-fixture-release.json",...H.identity(releaseRaw)};
  const fixedConfig={...clone(config),release:releasePin};
  const trialLiteral=" const FIXED_CONFIG="+JSON.stringify(fixedConfig)+";";
  const trialRaw=source.raw.replace(oldLiteral,trialLiteral);
  need(trialRaw.split(trialLiteral).length===2&&trialRaw.replace(trialLiteral,oldLiteral)===source.raw,"only complete config literal changes in the private guard fixture");
  const state=new Map([[keys.original_log_GETs,0],[keys.entry_calls,0]]);
  const ctx={state,config:clone(fixedConfig),jobKey:String(config.spec.run)+":"+String(config.spec.job),
   sources:Object.fromEntries(Object.entries(sourcePins).map(([role,pin])=>[role,{pin:clone(pin),raw:capsuleBodies[role]}])),
   reservation:{
    controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
    previous_durable_counts:{original_log_GETs:0,entry_calls:0},target:clone(config.target),spec:clone(config.spec),
    fixed_config:clone(fixedConfig),release:clone(releasePin),fixed_sources:clone(sourcePins),
    new_state_keys:clone(keys),parent_release:clone(parentRelease),
    supersedes_unentered_parent_intent:clone(parentIntent),completed_observation:clone(completedObservation)
   }
  };
  if(item.edit)item.edit(ctx);
  let reservationRaw=JSON.stringify(ctx.reservation,null,2)+"\n";
  if(item.encodeNegativeZero){
   const token='"maximum_bound_entry_calls": 0';
   need(reservationRaw.split(token).length===2,"one exact finite negative-zero fixture field");
   reservationRaw=reservationRaw.replace(token,'"maximum_bound_entry_calls": -0');
  }
  const reservationPin={path:root+"root-durable-once-intent.json",...H.identity(reservationRaw)};
  const publication={commit:"a".repeat(40),reservation:reservationPin,release:clone(releasePin),fixture:"private in-memory admission; never published"};
  state.set(keys.reservation_publication,publication);
  let reads=0,writes=0,providers=0,jsonWrites=0,notifies=0,error=null;
  const denied=new Proxy({}, {get(){return ()=>{providers++;throw Error("ISOLATED_PROVIDER_FORBIDDEN");};}});
  const metadataIO={
   read:async pin=>{
    reads++;
    const phase=pin.path===reservationPin.path?"reservation":pin.path===releasePin.path?"release":null;
    if(!phase)throw Error("ISOLATED_UNEXPECTED_READ");
    const expected=phase==="reservation"?reservationPin:releasePin;
    need(JSON.stringify(pin)===JSON.stringify(expected),"exact isolated whole SOURCE pin");
    if(item.after&&item.afterPhase===phase)item.after(ctx);
    return phase==="reservation"?reservationRaw+(item.reservationSuffix||""):releaseRaw+(item.releaseSuffix||"");
   },
   json:async()=>{jsonWrites++;throw Error("ISOLATED_METADATA_WRITE_FORBIDDEN");}
  };
  const fakeStore=()=>{writes++;throw Error(sentinel);};
  const chosenRaw=item.mode?source.raw:trialRaw;
  const chosenConfig=item.mode==="unbound"?clone(config):ctx.config;
  const fn=Function(chosenRaw+";return "+fnName+";")();
  try{await fn(H,metadataIO,denied,denied,key=>state.get(key),fakeStore,()=>{notifies++;},chosenConfig,ctx.sources,reservationPin,publication);}
  catch(e){error=String(e);}
  const pass=typeof error==="string"&&error.includes(item.expect)&&reads===item.reads&&writes===item.writes&&providers===0&&jsonWrites===0&&notifies===0;
  rows.push({case:item.name,expected_error_fragment:item.expect,error,private_metadata_fixture_reads:reads,
   denied_private_state_write_attempts:writes,provider_calls:providers,metadata_writes:jsonWrites,
   notifications:notifies,pass});
 }
 return {schema:"heptatorch.scalar-source.two-function-identity-reuse.capture-only.isolated-admission-guards.v1",
  source:source.pin,function_name:fnName,case_count:rows.length,all_passed:rows.every(row=>row.pass),cases:rows,
  scope:"Only complete SOURCE admission against private maps and strings. Every passing positive control stops at the first capture-reservation store, before notify, source factories or providers.",
  literal_null_controller_called_only_with_private_test_state:true,private_literal_bound_copy_is_not_authority:true,
  root_state_reads:0,root_state_writes:0,provider_calls:0,original_log_GETs:0,combined_entry_calls:0,saver_calls:0,
  source_capsules_evaluated:false,capture_factory_invoked:false,capture_or_persistence_runtime_tested:false,
  no_finite_or_native_or_performance_qualification:true};
}
