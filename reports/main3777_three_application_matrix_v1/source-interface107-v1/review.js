function reviewMain3777SmallSourceInterfaces(input,U) {
 const old=input.original_contracts.map(JSON.parse),cc=input.current_contracts.map(JSON.parse);
 const check=(x,m)=>{if(!x)throw Error(m);return{name:m,pass:true};},rows=[];
 rows.push(check(JSON.stringify(input.reference_checkout_steps[1])===JSON.stringify(input.reference_checkout_steps[0]),"the complete reference source checkout step is identical"));
 for(let i=0;i<3;i++){
  const c=cc[i],o=old[i],ns=c.historical_application.namespace;
  rows.push(check(JSON.stringify(c.planned_population)===JSON.stringify(o.planned_population),"profile"+i+" exact original entire planned population"));
  const wanted=[...Object.keys(o.local_inputs),"contract.json"].sort(),actual=Object.keys(c.historical_inputs).filter(k=>k.startsWith(ns+"/")).map(x=>x.slice(ns.length+1)).sort();
  rows.push(check(JSON.stringify(actual)===JSON.stringify(wanted),"profile"+i+" complete isolated historical namespace population"));
  for(const n of wanted){const pin=n==="contract.json"?c.historical_application.contract:o.local_inputs[n];rows.push(check(JSON.stringify(c.historical_inputs[ns+"/"+n])===JSON.stringify(pin),"profile"+i+" historical whole file "+n));}
  for(const k of ["budgets","source_gate_timeout_seconds","supervision_seconds","archive","reference","fixed_reference","original_stage_inputs"])if(o[k]!==undefined)rows.push(check(JSON.stringify(c[k])===JSON.stringify(o[k]),"profile"+i+" entire original "+k));
  rows.push(check(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null,"profile"+i+" future application actual identities unset"));
 }
 const s=input.complete_source_checker;
 for(const text of ['sys.argv = argv','finally:\n        sys.argv = old_argv','module.main.__code__ is codes["main"]',
 'original_main_invoked_in_same_process=True','set(old_contract["local_inputs"]) | {"contract.json"}',
 'current_source_and_images_checked_by_later_cold_reader=True','complete_original_report=report',
 'fixture["native_target"] == policy.SOURCE == value["fixture_origin_source"]',
 'result["captured_inputs"] = dict(sorted(reads.rows.items()))'])rows.push(check(s.includes(text),"exact authored interface "+text));
 return {schema:"heptatorch.main3777.application-source-small-preflight.v1",scope:"Small source/field interface check, not complete portable replay or Python",checks:rows,checked:rows.length,source_check:U.identity(s),source_roster:U.identity(input.complete_source_roster),all_pass:true,Python_executed:false,native_executed:false,Torch_executed:false,complete_portable_replay:false};
}
