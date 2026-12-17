function runGuardedBinaryDiagnosticMetadataControls(identity,receiverFactory,oldReceiverFactory,kit,actualPriorJobsRaw,fixtureRunRaw) {
  "use strict";
  const need=(ok,why)=>{if(!ok)throw Error(why);};
  const actual=identity(actualPriorJobsRaw);
  need(actual.bytes===3784&&actual.sha256==="ee0cc44b36c4565ee18e863f12e650d73642cfa89e3afd3995dee53cb3685968",
    "complete original official jobs API observation");
  const deps=JSON.parse(kit.dependenciesRaw),codec=new Function(deps.codec.source)(),
    parseJSON=new Function(deps.lossless_json.source)();
  const receiver=receiverFactory(identity,codec,kit.strictJsonRaw),oldReceiver=oldReceiverFactory(identity,codec,parseJSON),
    c=receiver.contract(kit.contractRaw),original=parseJSON(actualPriorJobsRaw).value;
  need(original.total_count===2&&original.jobs[0].id===154592957450
    &&original.jobs[0].run_id===50135259408&&original.jobs[0].conclusion==="failure"
    &&original.jobs[1].conclusion==="skipped"&&original.jobs[1].steps.length===0,
    "complete actual preceding prepare and skipped-matrix jobs");
  const numbers=original.jobs[0].steps.map(step=>step.number);
  need(JSON.stringify(numbers)==="[1,2,3,4,5,6,7,14,15]","actual complete GitHub ordinal shape");
  const model=JSON.parse(actualPriorJobsRaw);
  for(const job of model.jobs) {
    job.run_id=c.receiving_run;job.run_attempt=c.receiving_attempt;job.head_sha=c.receiving_head;
    job.source_only_fixture_not_current_actual_API=true;
  }
  model.jobs[0].id=c.receiving_job;
  const pageRaw=JSON.stringify(model)+"\n";
  const result=receiver.metadata(fixtureRunRaw,[pageRaw],c);
  need(result.jobs.length===2&&JSON.stringify(result.job.steps)===JSON.stringify(original.jobs[0].steps)
    &&result.jobs[1].conclusion==="skipped","all real original step fields and skipped sibling retained without renumbering");
  let oldError=null;try{oldReceiver.metadata(fixtureRunRaw,[pageRaw],c);}catch(error){oldError=String(error.message||error);}
  need(oldError!==null,"preceding adjacency predicate reproduces the real shape rejection");
  const controls=[];
  for(const [name,value]of [["duplicate_ordinal",7],["descending_ordinal",6],["non_integer_ordinal",14.5]]) {
    const changed=JSON.parse(pageRaw);changed.jobs[0].steps[7].number=value;let error=null;
    try{receiver.metadata(fixtureRunRaw,[JSON.stringify(changed)+"\n"],c);}
    catch(caught){error=String(caught.message||caught);}
    need(error!==null,"changed ordinal was incorrectly accepted: "+name);
    controls.push({name,value,rejected:true,error});
  }
  for(const token of ["1.0","1e0"]) {
    need(pageRaw.includes('"number":1,'),"real raw integer token exists in full API fixture");
    const changedRaw=pageRaw.replace('"number":1,','"number":'+token+',');
    need(changedRaw!==pageRaw,"raw JSON decimal token must remain literal");
    const observed=new Function(kit.strictJsonRaw)()(changedRaw).value.jobs[0].steps[0].number;
    need(observed&&observed.exact_decimal===token,"strict parser retains exact decimal/exponent lexeme");
    let error=null;
    try{receiver.metadata(fixtureRunRaw,[changedRaw],c);}
    catch(caught){error=String(caught.message||caught);}
    need(error!==null,"real raw decimal ordinal was incorrectly accepted");
    controls.push({name:"raw_step_number_"+token,raw_token:token,rejected:true,error,
      complete_mutated_API_raw:changedRaw,complete_mutated_API:identity(changedRaw),
      JSON_stringify_was_not_used_after_token_mutation:true});
  }
  return {schema:"heptatorch.guarded2487.binary-diagnostics-host.actual-step-shape-source-controls.v1",
    status:"PASS_ACTUAL_ORDINAL_SHAPE_AND_FIVE_NEGATIVE_SOURCE_CONTROLS",
    complete_original_API:{blob:"d6e7bdd1d0fc8b9dddefb216a721742838f62eec",...actual},
    complete_original_API_raw:actualPriorJobsRaw,
    original_observed_run:50135259408,original_observed_job:154592957450,
    exact_original_step_numbers:numbers,complete_original_steps:original.jobs[0].steps,
    original_second_job_was_skipped:true,positive_controls:1,negative_controls:5,controls,
    predecessor_adjacency_predicate_rejected_actual_shape:oldError,
    identity_fields_adapted_only_for_source_control:true,source_control_is_not_current_actual_run:true,
    actual_current_original_log_received:false,actual_current_original_diagnostic_received:false,
    Python_executed:false,Node_executed:false,native_or_Torch_executed:false,
    source_only:true,application_qualified:false,public_qualification:"HOLD"};
}
