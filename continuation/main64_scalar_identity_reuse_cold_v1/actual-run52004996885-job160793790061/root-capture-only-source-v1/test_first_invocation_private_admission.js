async function testProductionCaptureOnlyFirstInvocation(H, input) {
  "use strict";
  const need=(ok,message)=>{if(!ok)throw Error("private-production-capture-admission: "+message);};
  const fields=["blob_sha","bytes","sha256"];
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const copy=value=>JSON.parse(JSON.stringify(value));
  const json=value=>JSON.stringify(value,null,2)+"\n";
  const identity=raw=>H.identity(raw);
  const source=input.source, fixed=copy(input.config), keys=copy(input.keys);
  need(source&&typeof source.raw==="string"&&fields.every(k=>identity(source.raw)[k]===source.pin[k]),"whole final UNBOUND SOURCE identity");
  need(fixed.release===null&&fixed.entry&&fixed.handoff&&fixed.readback_authority.bound_input,"complete genuine source bindings, release only remains null");
  need(Object.keys(keys).length===13&&fixed.counterKeys[0]===keys.original_log_GETs&&fixed.counterKeys[1]===keys.entry_calls,"same thirteen original key roles");
  const oldLiteral=" const FIXED_CONFIG="+JSON.stringify(fixed)+";\n";
  need(source.raw.split(oldLiteral).length===2,"one whole exact UNBOUND config literal");
  const root=input.root;
  need(typeof root==="string"&&root.endsWith("/root-capture-only-v1/"),"fixed output root");
  need(input.parent_release&&input.parent_intent,"actual old secondary parent pins supplied as forbidden negative inputs");
  for(const role of ["noCacheIO","captureFactory","entry"]){
    const capsule=input.sources[role];
    need(capsule&&typeof capsule.raw==="string"&&fields.every(k=>identity(capsule.raw)[k]===capsule.pin[k]),"whole genuine SOURCE capsule "+role);
  }
  const rows=[];
  const cases=[
    {name:"explicit_null_parents_reach_first_reservation_store",positive:true},
    ...["reservation","release"].flatMap(place=>["parent_release","supersedes_unentered_parent_intent"].map(field=>({
      name:place+"_"+field+"_missing_yields_undefined_and_rejects",place,field,mode:"missing"}))),
    ...["reservation","release"].flatMap(place=>["parent_release","supersedes_unentered_parent_intent"].map(field=>({
      name:place+"_"+field+"_old_secondary_pin_rejects",place,field,mode:"old"}))),
    {name:"wrong_new_target_rejects",mode:"target"},
    {name:"wrong_actual_entry_source_pin_rejects",mode:"source"}
  ];
  need(cases.length===11,"one positive and ten focused negative cases");
  for(const test of cases){
    let originalProviderCalls=0, metadataCreates=0, fakeMetadataReads=0, notifications=0;
    let factoryCalls=0;
    const stores=[],memory=new Map([[keys.original_log_GETs,0],[keys.entry_calls,0]]);
    const stopped=new Error("PRIVATE_FIXTURE_STOP_AT_FIRST_RESERVATION_STORE");
    const target=copy(fixed.target);
    const release={
      schema:"heptatorch.scalar-identity-reuse.production.capture-only-release.v1",
      status:"APPROVE_EXACT_CAPTURE_ONLY_SOURCE_AFTER_REVIEW_AND_DURABLE_PUBLICATION",
      controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
      close_target_after_capture:true,saved_capture_read_and_preserve_required:true,
      read_only_validation_required:true,actual_production_result:null,
      target,spec:copy(fixed.spec),fixed_sources:copy(input.source_pins),state_keys:copy(keys),
      parent_release:null,supersedes_unentered_parent_intent:null,
      caller_contract:copy(fixed.caller_contract),
      preserved_production_readback_authority:copy(fixed.readback_authority),
      native_qualification:false,numerical_qualification:false,production_SOURCE_qualification:false,
      PRIVATE_FIXTURE:true,external_authority:false
    };
    if(test.place==="release"){
      if(test.mode==="missing")delete release[test.field];
      else release[test.field]=copy(test.field==="parent_release"?input.parent_release:input.parent_intent);
    }
    const releaseRaw=json(release),releasePin={path:root+"PRIVATE_FIXTURE-release.json",...identity(releaseRaw)};
    const config={...copy(fixed),release:releasePin};
    const replacement=" const FIXED_CONFIG="+JSON.stringify(config)+";\n";
    const privateSource=source.raw.replace(oldLiteral,replacement);
    need(privateSource.split(replacement).length===2&&privateSource.replace(replacement,oldLiteral)===source.raw,"only private complete release literal changes");
    const completeRun={id:target.run_id,name:target.workflow_name,head_branch:target.ref.slice("refs/heads/".length),
      head_sha:target.head_sha,run_attempt:target.run_attempt,path:target.workflow_path,event:"push",status:"completed"};
    const completeJob={id:target.job_id,run_id:target.run_id,name:target.job_name,workflow_name:target.workflow_name,
      head_sha:target.head_sha,run_attempt:target.run_attempt,status:"completed",steps:[]};
    const reservation={
      controller_mode:"CAPTURE_ONLY_NO_ENTRY",maximum_original_log_GETs:1,maximum_bound_entry_calls:0,
      previous_durable_counts:{original_log_GETs:0,entry_calls:0},
      new_state_keys:copy(keys),parent_release:null,supersedes_unentered_parent_intent:null,
      caller_contract:copy(fixed.caller_contract),
      preserved_production_readback_authority:copy(fixed.readback_authority),
      target:copy(target),spec:copy(fixed.spec),fixed_config:copy(config),release:copy(releasePin),
      fixed_sources:copy(input.source_pins),
      completed_observation:{run:completeRun,selected_job:completeJob,PRIVATE_FIXTURE:true},
      PRIVATE_FIXTURE:true,actual_permission:false
    };
    if(test.place==="reservation"){
      if(test.mode==="missing")delete reservation[test.field];
      else reservation[test.field]=copy(test.field==="parent_release"?input.parent_release:input.parent_intent);
    }
    const reservationRaw=json(reservation),reservationPin={path:root+"root-durable-once-intent.json",...identity(reservationRaw)};
    const publication={commit:"1111111111111111111111111111111111111111",reservation:reservationPin,release:releasePin,PRIVATE_FIXTURE:true};
    memory.set(keys.reservation_publication,publication);
    const metadataIO={
      read:async pin=>{
        fakeMetadataReads++;
        if(same(pin,reservationPin))return reservationRaw;
        if(same(pin,releasePin))return releaseRaw;
        throw Error("PRIVATE_FIXTURE_UNEXPECTED_METADATA_READ");
      },
      json:async()=>{metadataCreates++;throw Error("PRIVATE_FIXTURE_METADATA_CREATE_FORBIDDEN");}
    };
    const provider=()=>{originalProviderCalls++;throw Error("PRIVATE_FIXTURE_PROVIDER_FORBIDDEN");};
    const privateTools={
      mcp__codex_apps__github_fetch_blob:provider,
      mcp__codex_apps__github_create_blob:provider,
      mcp__codex_apps__github_fetch_workflow_job_logs:provider
    };
    const privateG=new Proxy({}, {get(){factoryCalls++;throw Error("PRIVATE_FIXTURE_CAPTURE_FACTORY_NOT_REACHED");}});
    const privateLoad=key=>memory.get(key);
    const privateStore=(key,value)=>{
      stores.push({key,value});
      if(key!==keys.capture_attempt||value.status!=="ENTERED_ONCE_NO_RETRY"||!same(value.reservation,reservationPin))
        throw Error("PRIVATE_FIXTURE_UNEXPECTED_STORE");
      memory.set(key,value);
      throw stopped;
    };
    const privateNotify=()=>{notifications++;};
    const argumentConfig=copy(config),sourceCapsules=copy(input.sources);
    if(test.mode==="target")argumentConfig.target.job_id++;
    if(test.mode==="source"){
      const current=sourceCapsules.entry.pin.blob_sha;
      sourceCapsules.entry.pin.blob_sha=(current[0]==="0"?"1":"0")+current.slice(1);
    }
    const driver=Function(privateSource+";return executeFixedScalarIdentityReuseProductionCaptureOnlyOnce;")();
    let error=null,reached=false;
    try{
      await driver(H,metadataIO,privateG,privateTools,privateLoad,privateStore,privateNotify,
        argumentConfig,sourceCapsules,reservationPin,publication);
      throw Error("PRIVATE_FIXTURE_UNEXPECTED_CONTROLLER_RETURN");
    }catch(e){reached=e===stopped;error=reached?null:String(e?.message||e);}
    const expectedReads=test.positive||test.place==="release"?2:test.mode==="target"?0:1;
    need(fakeMetadataReads===expectedReads,"exact private metadata read frontier: "+test.name);
    need(originalProviderCalls===0&&metadataCreates===0&&factoryCalls===0&&notifications===0,"no provider, persistence, factory or notification crossed admission boundary");
    need(Object.is(memory.get(keys.original_log_GETs),0)&&Object.is(memory.get(keys.entry_calls),0),"private original counters remain exact positive zero");
    need([keys.entry_attempt,keys.reader_pin_journal,keys.entry_intent,keys.entry_return,
      keys.entry_return_pin,keys.capture_pin_journal,keys.capture_return,keys.closure,keys.closure_pin].every(k=>!memory.has(k)),
      "no capture result, journal, entry or closure state created by admission fixture");
    if(test.positive){
      need(reached&&stores.length===1&&stores[0].key===keys.capture_attempt,"explicit null parents reach only first capture reservation store");
    }else{
      need(!reached&&stores.length===0&&typeof error==="string","negative case rejects before any store");
      const expected=test.place==="reservation"?"strict first-invocation null parents":
        test.place==="release"?"complete production capture-only release target, sources, first-invocation keys":
        test.mode==="target"?"single complete fixed config":"whole fixed source capsule entry";
      need(error.includes(expected),"exact rejection frontier: "+test.name);
    }
    rows.push({name:test.name,passed:true,first_private_reservation_store_reached:reached,
      private_metadata_reads:fakeMetadataReads,private_state_store_attempts:stores.length,
      private_original_GETs:memory.get(keys.original_log_GETs),private_entry_calls:memory.get(keys.entry_calls),
      provider_calls:originalProviderCalls,metadata_CREATEs:metadataCreates,entry_or_saver_calls:0,
      rejection:error,missing_JSON_property_becomes_undefined:test.mode==="missing"});
  }
  return {
    schema:"heptatorch.scalar-identity-reuse.production.capture-only-private-first-invocation-guards.v1",
    status:"PASS_PRIVATE_ADMISSION_ONLY_NO_ACTUAL_PERMISSION",
    source:source.pin,case_count:rows.length,cases:rows,
    private_controller_calls:rows.length,private_bound_source_compilations:rows.length,
    source_binding_for_fixture:"Only full FIXED_CONFIG release literal is privately replaced; nothing is published.",
    synthetic_completed_metadata_is_not_actual_observation:true,
    original_capture_runtime_or_journal_paths_reexecuted:false,
    actual_provider_calls:0,actual_original_GETs:0,actual_entry_calls:0,actual_saver_calls:0,
    actual_target_state_reads:0,actual_target_state_writes:0,
    actual_root_load_store_or_tools_passed:false,
    production_SOURCE_qualification:false,native_qualification:false,numerical_qualification:false
  };
}
