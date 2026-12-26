async function testBoundOnceAdmissionGuards(H, source, fnName, config, sourcePins, capsuleBodies, keys, completedObservation) {
 "use strict";
 const clone=value=>JSON.parse(JSON.stringify(value));
 const sentinel="ISOLATED_STOP_BEFORE_CAPTURE_RESERVATION";
 const all=[];
 const cases=[
  {name:"valid complete admission reaches the isolated pre-capture sentinel",expect:sentinel,reads:1,writes:1},
  {name:"already consumed original counter stops before any read",edit:c=>c.state.set(keys.original_log_GETs,1),expect:"exact positive zero",reads:0,writes:0},
  {name:"undefined original counter is never initialized by the driver",edit:c=>c.state.delete(keys.original_log_GETs),expect:"exact positive zero",reads:0,writes:0},
  {name:"negative-zero original counter is rejected",edit:c=>c.state.set(keys.original_log_GETs,-0),expect:"exact positive zero",reads:0,writes:0},
  {name:"already consumed entry counter stops before any read",edit:c=>c.state.set(keys.entry_calls,1),expect:"exact positive zero",reads:0,writes:0},
  {name:"defined empty capture attempt prevents replay",edit:c=>c.state.set(keys.capture_attempt,{}),expect:"unconditional stop",reads:0,writes:0},
  {name:"defined null entry return prevents replay",edit:c=>c.state.set(keys.entry_return,null),expect:"unconditional stop",reads:0,writes:0},
  {name:"legacy exact run-job capture intent prevents replay",edit:c=>c.state.set("R309:JobCaptureIntent:"+c.jobKey,{}),expect:"exact-job R309",reads:0,writes:0},
  {name:"unrelated legacy bare job key does not substitute for exact run-job identity",edit:c=>c.state.set("R309:JobCaptureIntent:"+config.spec.job,{}),expect:sentinel,reads:1,writes:1},
  {name:"closed exact run is rejected",edit:c=>c.state.set("R92:LogGETStops",[String(config.spec.run)]),expect:"exact run is already closed",reads:0,writes:0},
  {name:"reserved exact run-job stop is rejected",edit:c=>c.state.set("R309:JobLogGETStops",[c.jobKey]),expect:"exact job is already reserved",reads:0,writes:0},
  {name:"malformed job stop list is rejected",edit:c=>c.state.set("R309:JobLogGETStops",{}),expect:"stop list must be absent",reads:0,writes:0},
  {name:"counter mutation during reservation read is rejected",after:c=>c.state.set(keys.original_log_GETs,1),expect:"exact positive zero",reads:1,writes:0},
  {name:"legacy exact run-job mutation during reservation read is rejected",after:c=>c.state.set("R309:JobCaptureResponse:"+c.jobKey,{}),expect:"exact-job R309",reads:1,writes:0},
  {name:"publication mutation during reservation read is rejected",after:c=>c.state.set(keys.reservation_publication,{commit:"b".repeat(40)}),expect:"publication proof remains unchanged",reads:1,writes:0},
  {name:"changed release pin is rejected before any state or read",edit:c=>{c.config.release={...c.config.release,sha256:"0".repeat(64)};},expect:"single complete fixed config",reads:0,writes:0},
  {name:"incomplete job metadata cannot authorize capture",edit:c=>{c.reservation.completed_observation.selected_job.status="queued";},expect:"root requires both completed",reads:1,writes:0},
  {name:"mismatched completed job identity is rejected",edit:c=>{c.reservation.completed_observation.selected_job.id+=1;},expect:"complete observed actual target",reads:1,writes:0},
  {name:"changed SOURCE capsule bytes are rejected",edit:c=>{c.sources.entry.raw+="\n";},expect:"whole fixed source capsule entry",reads:1,writes:0},
  {name:"reservation read with changed bytes is rejected",readSuffix:" ",expect:"whole durable reservation identity",reads:1,writes:0},
  {name:"expanded original endpoint budget is rejected",edit:c=>{c.reservation.maximum_original_log_GETs=2;},expect:"explicit fresh one-call budgets",reads:1,writes:0},
  {name:"mismatched reserved target is rejected",edit:c=>{c.reservation.target.job_id+=1;},expect:"complete reserved target",reads:1,writes:0}
 ];
 const fn=Function(source.raw+";return "+fnName+";")();
 for(const item of cases){
  const state=new Map([[keys.original_log_GETs,0],[keys.entry_calls,0]]);
  const ctx={
   state,config:clone(config),jobKey:String(config.spec.run)+":"+String(config.spec.job),
   sources:Object.fromEntries(Object.entries(sourcePins).map(([role,pin])=>[role,{pin:clone(pin),raw:capsuleBodies[role]}])),
   reservation:{
    maximum_original_log_GETs:1,maximum_bound_entry_calls:1,
    previous_durable_counts:{original_log_GETs:0,entry_calls:0},
    target:clone(config.target),spec:clone(config.spec),fixed_config:clone(config),release:clone(config.release),
    fixed_sources:clone(sourcePins),completed_observation:clone(completedObservation)
   }
  };
  if(item.edit)item.edit(ctx);
  const reservationRaw=JSON.stringify(ctx.reservation,null,2)+"\n";
  const path=config.persist.slice(0,-"root-finite-readback-v1/".length)+"root-once-v1/root-durable-once-intent.json";
  const reservationPin={path,...H.identity(reservationRaw)};
  const publication={commit:"a".repeat(40),reservation:reservationPin,fixture:"isolated in-memory admission only"};
  state.set(keys.reservation_publication,publication);
  let reads=0,writes=0,providers=0,jsonWrites=0,notifies=0,error=null;
  const denyProvider=new Proxy({}, {get(){return ()=>{providers++;throw Error("ISOLATED_PROVIDER_FORBIDDEN");};}});
  const metadataIO={
   read:async pin=>{reads++;if(JSON.stringify(pin)!==JSON.stringify(reservationPin))throw Error("ISOLATED_WRONG_RESERVATION");if(item.after)item.after(ctx);return reservationRaw+(item.readSuffix||"");},
   json:async()=>{jsonWrites++;throw Error("ISOLATED_JSON_WRITE_FORBIDDEN");}
  };
  const fakeStore=()=>{writes++;throw Error(sentinel);};
  try{await fn(H,metadataIO,denyProvider,denyProvider,k=>state.get(k),fakeStore,()=>{notifies++;},ctx.config,ctx.sources,reservationPin,publication);}
  catch(e){error=String(e);}
  const pass=!!error&&error.includes(item.expect)&&reads===item.reads&&writes===item.writes&&providers===0&&jsonWrites===0&&notifies===0;
  all.push({case:item.name,expected_error_fragment:item.expect,error,metadata_fixture_reads:reads,
   denied_fake_state_write_attempts:writes,provider_calls:providers,metadata_writes:jsonWrites,notifications:notifies,pass});
 }
 return {schema:"heptatorch.bound-once.isolated-admission-guards.v1",source:source.pin,
  function_name:fnName,case_count:all.length,all_passed:all.every(row=>row.pass),cases:all,
  execution_scope:"Only SOURCE admission guards against fresh in-memory fixture state; execution is stopped before capture reservation.",
  real_state_reads:0,real_state_writes:0,real_provider_calls:0,original_log_GETs:0,combined_entries:0,
  source_capsules_evaluated:false,capture_factory_invoked:false,reader_invoked:false};
}
