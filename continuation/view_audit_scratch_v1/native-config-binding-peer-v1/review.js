function reviewNativeConfigBindingSuccessor(U,I,read){
 const checks=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),files=[],functions=[];
 function need(v,m){if(!v)throw Error(m);checks.push(m);}
 need(I.schema==="heptatorch.view-audit-scratch.native-config-peer-input.v1","fixed complete peer interface");
 const B={};
 for(const name of Object.keys(I.inputs).sort()){
  const p=I.inputs[name],raw=read(p);
  need(typeof raw==="string"&&eq(U.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole immutable input "+name);
  B[name]=raw;
 }
 function replace(raw,e,reverse,label){const a=reverse?e.after:e.before,b=reverse?e.before:e.after;
  need(a.length>0&&raw.split(a).length===2,"unique whole literal "+label);
  return raw.replace(a,b);}
 function fn(raw,name){
  const lines=raw.split(/(?<=\n)/),at=lines.findIndex(x=>new RegExp("^def "+name+"\\(").test(x));
  need(at>=0,"complete original function "+name);let end=at+1;
  while(end<lines.length&&(!lines[end].trim()||/^[ \t]/.test(lines[end])))end++;
  return lines.slice(at,end).join("");
 }
 const source=JSON.parse(B.source),oldPair={bytes:13317010,sha256:"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb"};
 need(source.complete_source_identity.bytes===13317527&&source.complete_source_identity.sha256==="ef9d4a34d9b09aa9f5f963924f47776aa01ae3290d1744f4c7f1cd76bde33ad4"&&source.native_execution_enabled===false,"actual R8 source without activation");
 for(const role of ["fresh","workspace"]){const config=JSON.parse(B["before:"+role]);
  need(config.candidate_source.bytes===13317100&&config.candidate_source.sha256==="be4e137f02607c316b6b38cf9beda9d53a08656d416e997639a3e35c0c98490c","actual R7 configuration source pair "+role);
  need(config.schema==="heptatorch.training-unified.fresh-toolchain.v1"&&config.native_image_qualification_transferred===false&&config.activation_control_cases===25,"original strict configuration metadata "+role);}
 const V=JSON.parse(B.generator_inverse),insert={before:V.unique_insertion_before,after:V.unique_insertion_after};
 need(B.generator===V.complete_after,"whole reviewed generator after");
 need(eq(U.identity(V.complete_before),{blob_sha:V.before.blob_sha,bytes:V.before.bytes,sha256:V.before.sha256}),"whole generator before identity");
 need(replace(V.complete_before,insert,false,"generator")===B.generator&&replace(B.generator,insert,true,"generator")===V.complete_before,"complete generator insertion inverse");
 const prefix="    const completeConfigControls=",start=B.generator.indexOf(prefix)+prefix.length,end=B.generator.indexOf(';\n    for(const role of ["activation_controls.py"',start);
 need(B.generator.split(prefix).length===2&&end>start,"single complete control helper");
 const helper=JSON.parse(B.generator.slice(start,end));
 need(eq(U.identity(helper),I.approved_helper_identity),"complete independently reviewed helper body");
 const counts={"activate_source.py":2,"activate_source_workspace.py":2,"activation_controls.py":5,"activation_workspace_controls.py":3};
 for(const role of Object.keys(counts)){
  const before=B["before:"+role],after=B["after:"+role],edits=I.independent_literal_edits[role],isBinder=role.startsWith("activate_source");
  need(edits.length===counts[role],"exact independent edit population "+role);
  if(isBinder)need(eq(edits,[
   {before:'config["candidate_source"]["bytes"] == '+oldPair.bytes,after:'config["candidate_source"]["bytes"] == '+source.complete_source_identity.bytes},
   {before:oldPair.sha256,after:source.complete_source_identity.sha256}
  ]),"only exact current source byte/digest literals "+role);
  let x=before;for(const e of edits)x=replace(x,e,false,role);
  need(x===after,"entire actual afterimage equals independent reconstruction "+role);
  for(const e of edits.slice().reverse())x=replace(x,e,true,role);
  need(x===before,"entire original module byte inverse "+role);
  const oldNames=[...before.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]),newNames=[...after.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]),changed=[];
  need(oldNames.every(n=>newNames.includes(n)),"no original Python function removed "+role);
  need(eq(newNames.filter(n=>!oldNames.includes(n)),isBinder?[]:["run_config_controls"]),"only intended additional helper "+role);
  for(const name of oldNames){const a=fn(before,name),b=fn(after,name),same=a===b;if(!same)changed.push(name);
   functions.push({role,name,before:U.identity(a),after:U.identity(b),whole_unchanged:same});}
  need(eq(changed,isBinder?["bind_config"]:["main"]),"only intended old function changes "+role);
  if(isBinder){
   const f=fn(after,"bind_config");
   for(const s of ['args.toolchain_contract_sha256','config["schema"] == "heptatorch.training-unified.fresh-toolchain.v1"','config["native_image_qualification_transferred"] is False','inputs.bind(Path(__file__), config["activation_controller"])','return config, raw'])need(f.includes(s),"original strict binder gate "+role+" "+s);
  }else{
   need(fn(before,"run")===fn(after,"run")&&fn(after,"run").includes("C.need(len(rows) == 25"),"original25 complete transition controls "+role);
   need(fn(after,"run_config_controls")===helper.trimStart()+"\n","entire helper identical in actual module "+role);
  }
  files.push({role,before:I.inputs["before:"+role],after:I.inputs["after:"+role],complete_edits:edits,whole_forward_equal:true,whole_inverse_equal:true});
 }
 need(fn(B["before:activation_workspace_controls.py"],"run_workspace_controls")===fn(B["after:activation_workspace_controls.py"],"run_workspace_controls")&&fn(B["after:activation_workspace_controls.py"],"run_workspace_controls").includes("C.need(len(rows) == 12"),"original12 complete workspace root controls");
 const workspace=fn(B["after:activate_source_workspace.py"],"bind_config");
 for(const s of ['config["original_fresh_toolchain_contract"]','set(config) == set(original) | extra','config["active_repository"] == "GITHUB_WORKSPACE/.native-active"','C.encode(restored) == original_raw'])need(workspace.includes(s),"whole workspace original inverse retained "+s);
 const calls=[...helper.matchAll(/execute\("([^"]+)"/g)].map(m=>m[1]),pairs=[...helper.matchAll(/\("(old-R[57]-source-pair)"/g)].map(m=>m[1]);
 need(eq(calls,I.seven_named_control_calls)&&eq(pairs,["old-R5-source-pair","old-R7-source-pair"]),"exact9 prospective binder cases");
 for(const r of I.helper_requirements)need(helper.includes(r.complete_literal),"strict file-IO helper mechanism "+r.name);
 for(const s of ['"exact expected SHA-256"','"complete expected byte identity"','"whole input and physical identity unchanged"','raw, fact = regular(path, expected)'])need(B["before:common.py"].includes(s),"actual immutable reader predicate "+s);
 const outcome=JSON.parse(B.failure_outcome);
 need(outcome.run_id===50993774404&&outcome.job_id===157430904539&&outcome.failed_step===5&&outcome.failure_site.function==="bind_config"&&outcome.exception_message==="complete own4005 job/toolchain configuration"&&outcome.actual_compiler===false&&outcome.actual_native===false,"actual R7 observed configuration failure");
 need(B.failure_log.includes("ValueError: complete own4005 job/toolchain configuration")&&B.failure_log.includes("in bind_config"),"complete actual terminal confirms failure");
 return {schema:"heptatorch.view-audit-scratch.native-config-peer-review.v1",status:"PASS_COMPLETE_SOURCE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,complete_inputs:I.inputs,
  actual_R7_failure:outcome,complete_file_inverses:files,complete_function_preservation:functions,complete_reviewed_helper:helper,complete_reviewed_helper_identity:U.identity(helper),
  complete_generator_inverse:I.inputs.generator_inverse,
  all_schema_qualification_controller_hash_gates_preserved:true,no_acceptance_branch_added_to_production_binder:true,
  original25_transition_controls_whole_unchanged:true,original12_workspace_controls_whole_unchanged:true,
  expected_binder_controls_per_module:9,expected_admissions_per_module:1,expected_refusals_per_module:8,
  actual_new_CPython_execution:false,actual_new_file_IO_controls_executed:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
}