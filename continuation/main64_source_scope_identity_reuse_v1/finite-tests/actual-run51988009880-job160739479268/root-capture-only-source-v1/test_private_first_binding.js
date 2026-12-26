async function testPSScopeFivePrivateBinding(H,input){
 "use strict";
 const need=(ok,message)=>{if(!ok)throw Error("private-ps5-binding: "+message);};
 const copy=value=>JSON.parse(JSON.stringify(value));
 const json=value=>JSON.stringify(value,null,2)+"\n";
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pin=(path,raw)=>({path,...H.identity(raw)});
 const fields=["blob_sha","bytes","sha256"];
 function verified(source){need(source&&typeof source.raw==="string"&&fields.every(k=>H.identity(source.raw)[k]===source.pin[k]),"whole selected SOURCE");return source;}
 verified(input.controller);verified(input.entry);
 for(const source of Object.values(input.sources))verified(source);
 const fixed=copy(input.config),keys=copy(input.keys),target=fixed.target;
 need(fixed.release===null&&Object.keys(keys).length===13&&Object.keys(fixed.readback_authority).length===6,"exact unbound PS5 configuration");
 const oldLiteral=" const FIXED_CONFIG="+JSON.stringify(fixed)+";\n";
 need(input.controller.raw.split(oldLiteral).length===2,"complete fixed config literal unique");
 const results=[];
 let controllerCalls=0,entryCalls=0,providerCalls=0,metadataCreates=0,readerCalls=0,saverCalls=0;
 const privateStop="PRIVATE_FIXTURE_STOP_AT_FIRST_RESERVATION_STORE";
 function privateRelease(){
  return {schema:"heptatorch.ps-scope-five.capture-only-release.v1",
   status:"APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION",
   fixture_marker:"PRIVATE_FIXTURE_NOT_AN_ACTUAL_RELEASE",
   controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
   close_target_after_capture:true,saved_capture_read_and_preserve_required:true,
   read_only_validation_required:true,actual_finite_result:null,
   target:fixed.target,spec:fixed.spec,fixed_sources:input.source_pins,state_keys:keys,
   parent_release:null,supersedes_unentered_parent_intent:null,
   caller_contract:fixed.caller_contract,preserved_finite_readback_authority:fixed.readback_authority,
   native_qualification:false,numerical_qualification:false,production_SOURCE_qualification:false};
 }
 async function controllerCase(name,change,expected,expectedReads,expectedStores,unbound=false){
  const release=privateRelease();if(change)change({release});
  const releaseRaw=json(release),releasePin=pin(input.output_root+"PRIVATE_FIXTURE-release.json",releaseRaw);
  const bound={...copy(fixed),release:unbound?null:releasePin};
  const newLiteral=" const FIXED_CONFIG="+JSON.stringify(bound)+";\n";
  const source=unbound?input.controller.raw:input.controller.raw.replace(oldLiteral,newLiteral);
  need(unbound||source.replace(newLiteral,oldLiteral)===input.controller.raw,"fixture only changes the complete release binding literal");
  const publication={commit:"1111111111111111111111111111111111111111",release:releasePin,fixture_marker:"PRIVATE_FIXTURE_NOT_PUBLISHED"};
  const run={id:target.run_id,head_sha:target.head_sha,run_attempt:target.run_attempt,
   path:target.workflow_path,name:target.workflow_name,head_branch:target.ref.slice("refs/heads/".length),
   event:"push",status:"completed",conclusion:"success",fixture_marker:"PRIVATE_FIXTURE_NOT_ACTUAL_METADATA"};
  const job={id:target.job_id,run_id:target.run_id,head_sha:target.head_sha,
   run_attempt:target.run_attempt,name:target.job_name,workflow_name:target.workflow_name,
   status:"completed",conclusion:"success",steps:[],fixture_marker:"PRIVATE_FIXTURE_NOT_ACTUAL_METADATA"};
  const reservation={
   fixture_marker:"PRIVATE_FIXTURE_NOT_AN_ACTUAL_INTENT",
   maximum_original_log_GETs:1,maximum_bound_entry_calls:0,previous_durable_counts:{original_log_GETs:0,entry_calls:0},
   controller_mode:"CAPTURE_ONLY_NO_ENTRY",new_state_keys:keys,parent_release:null,
   supersedes_unentered_parent_intent:null,caller_contract:fixed.caller_contract,
   preserved_finite_readback_authority:fixed.readback_authority,target:fixed.target,
   spec:fixed.spec,fixed_config:bound,release:bound.release,fixed_sources:input.source_pins,
   completed_observation:{run,selected_job:job}};
  const supplied=copy(bound),sources=copy(input.sources);
  if(change)change({reservation,supplied,sources});
  const reservationRaw=json(reservation),reservationPin=pin(input.output_root+"root-durable-once-intent.json",reservationRaw);
  publication.reservation=reservationPin;
  const state=new Map([[keys.original_log_GETs,0],[keys.entry_calls,0],[keys.reservation_publication,publication]]);
  let reads=0,stores=0,loads=0,notifications=0,stop=false,errorText=null;
  const metadataIO={
   read:async p=>{reads++;if(same(p,reservationPin))return reservationRaw;if(same(p,releasePin))return releaseRaw;throw Error("unexpected private metadata read");},
   json:async()=>{metadataCreates++;throw Error("forbidden private metadata CREATE");}
  };
  const forbidden=()=>{providerCalls++;throw Error("forbidden real-provider surrogate");};
  const provider={mcp__codex_apps__github_fetch_blob:forbidden,mcp__codex_apps__github_create_blob:forbidden,mcp__codex_apps__github_fetch_workflow_job_logs:forbidden};
  const getJSON=async()=>{providerCalls++;throw Error("forbidden private runtime metadata provider");};
  const loadPrivate=k=>{loads++;return state.get(k);};
  const storePrivate=(k,v)=>{
   stores++;
   need(k===keys.capture_attempt&&v.status==="ENTERED_ONCE_NO_RETRY"&&v.maximum_calls===1,"only first private capture-attempt reservation");
   need(same(v.reservation,reservationPin)&&same(v.publication,publication),"exact private reservation store");
   state.set(k,v);stop=true;throw Error(privateStop);
  };
  const fn=Function(source+";return executeFixedPSScopeFiveCaptureOnlyOnce;")();
  controllerCalls++;
  try{await fn(H,metadataIO,{getJSON},provider,loadPrivate,storePrivate,()=>{notifications++;},supplied,sources,reservationPin,publication);}
  catch(e){errorText=String(e?.message||e);}
  need(reads===expectedReads&&stores===expectedStores,"exact private admission frontier "+name);
  need(Object.is(state.get(keys.original_log_GETs),0)&&Object.is(state.get(keys.entry_calls),0),"private counters remain positive zero");
  need(notifications===0&&providerCalls===0&&metadataCreates===0,"no capture, provider or notification path "+name);
  if(expected==="STORE")need(stop&&errorText===privateStop,"private positive stops before capture runtime");
  else need(!stop&&typeof errorText==="string"&&errorText.includes(expected),"exact expected rejection "+name);
  if(unbound)need(loads===0,"UNBOUND before all state access");
  results.push({name,passed:true,private_metadata_reads:reads,private_store_attempts:stores,
   first_private_reservation_store_reached:stop,private_original_log_GETs:state.get(keys.original_log_GETs),
   private_entry_calls:state.get(keys.entry_calls),private_notifications:notifications,
   rejection:stop?null:errorText,actual_provider_calls:0,actual_target_state_calls:0});
 }
 await controllerCase("UNBOUND_rejects_before_IO_or_state",null,"UNBOUND:",0,0,true);
 await controllerCase("exact_PS5_six_authorities_and_null_parents_reach_first_private_store",null,"STORE",2,1);
 await controllerCase("reservation_rejects_production_authority_field",v=>{
  if(v.reservation){v.reservation.preserved_production_readback_authority=v.reservation.preserved_finite_readback_authority;delete v.reservation.preserved_finite_readback_authority;}
 },"same thirteen registered keys",1,0);
 await controllerCase("release_rejects_production_authority_field",v=>{
  if(v.release){v.release.preserved_production_readback_authority=v.release.preserved_finite_readback_authority;delete v.release.preserved_finite_readback_authority;}
 },"complete PS5 capture-only release target",2,0);
 await controllerCase("reservation_rejects_wrong_production_caller_contract",v=>{
  if(v.reservation)v.reservation.caller_contract=input.other_target_caller_contract;
 },"same thirteen registered keys",1,0);
 await controllerCase("controller_rejects_other_target_config",v=>{
  if(v.supplied)v.supplied.target=copy(input.other_target);
 },"the single complete fixed config",0,0);
 await controllerCase("controller_rejects_other_target_entry_capsule",v=>{
  if(v.sources)v.sources.entry=copy(input.other_entry);
 },"whole fixed source capsule entry",1,0);
 function entryContext(){
  const fn=Function(input.entry.raw)();
  let reads=0,writes=0,journals=0;
  const IO={
   read:async p=>{reads++;need(same(p,input.entry_fixed.reader),"first independent whole read is exact reader");throw Error("PRIVATE_FIXTURE_FIRST_SOURCE_READ_STOP");},
   put:async()=>{writes++;throw Error("forbidden private evidence CREATE");},
   forCapture:()=>{providerCalls++;throw Error("forbidden capture facade");},
   stats:()=>({private_fixture:true}),
   evidence_cache_policy:{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}
  };
  const capture=pin(target.capture_prefix+"capture.json","PRIVATE_FIXTURE_CAPTURE_PIN_NOT_AN_ACTUAL_CAPTURE\n");
  return {fn,IO,capture,onSeal:async()=>{journals++;throw Error("forbidden private journal");},counts:()=>({reads,writes,journals})};
 }
 async function entryCall(context,capture){
  entryCalls++;try{await context.fn(context.IO,H,capture,context.onSeal);throw Error("entry returned unexpectedly");}
  catch(e){return String(e?.message||e);}
 }
 {
  const c=entryContext(),wrong={...c.capture,path:input.other_target.capture_prefix+"capture.json"};
  const first=await entryCall(c,wrong),second=await entryCall(c,c.capture);
  need(first.includes("exact genuine immutable capture pin before any read")&&second.includes("this entry instance is CLOSED; no retry"),"wrong capture consumes local once before IO");
  need(same(c.counts(),{reads:0,writes:0,journals:0}),"wrong capture and replay no private IO");
  results.push({name:"saved_entry_wrong_target_pin_closes_before_any_IO",passed:true,private_entry_calls:2,...c.counts(),reader_invocations:0,saver_invocations:0,first_rejection:first,replay_rejection:second});
 }
 {
  const c=entryContext(),first=await entryCall(c,c.capture),second=await entryCall(c,c.capture);
  need(first==="PRIVATE_FIXTURE_FIRST_SOURCE_READ_STOP"&&second.includes("this entry instance is CLOSED; no retry"),"first private source-read throw cannot reopen local once");
  need(same(c.counts(),{reads:1,writes:0,journals:0}),"only one private source read");
  results.push({name:"saved_entry_first_source_read_failure_is_not_retried",passed:true,private_entry_calls:2,...c.counts(),reader_invocations:0,saver_invocations:0,first_rejection:first,replay_rejection:second});
 }
 need(results.length===9&&results.every(r=>r.passed)&&controllerCalls===7&&entryCalls===4,"exact nine private binding cases");
 return {schema:"heptatorch.ps-scope-five.capture-only-private-binding-result.v1",
  status:"PASS_PRIVATE_BINDING_ONLY_NO_ACTUAL_PERMISSION",case_count:results.length,cases:results,
  source_controller:input.controller.pin,source_saved_entry:input.entry.pin,
  private_controller_calls:controllerCalls,private_entry_admission_calls:entryCalls,
  actual_provider_calls:providerCalls,actual_metadata_CREATEs:metadataCreates,
  actual_target_state_reads:0,actual_target_state_writes:0,actual_original_log_GETs:0,
  actual_combined_entry_calls:0,actual_reader_calls:readerCalls,actual_saver_calls:saverCalls,
  actual_root_load_store_or_tools_passed:false,unchanged_capture_journal_runtime_paths_rerun:false,
  reader_saver_or_fixture_producer_executed:false,
  synthetic_completed_metadata_and_capture_pin_are_not_actual_evidence:true,
  finite_result_qualification:false,production_SOURCE_qualification:false,native_qualification:false};
}
