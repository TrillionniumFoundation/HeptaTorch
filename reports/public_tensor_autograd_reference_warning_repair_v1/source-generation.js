function generateLocalGradientWarningRepair(input, U) {
  "use strict";
  const checks = [];
  function need(ok, label) { if (!ok) throw new Error(label); checks.push(label); }
  const id = raw => U.identity(raw), same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const sources = input.complete_sources;
  need(input.schema === "heptatorch.public.reference-warning-repair-input.v1", "fixed repair input schema");
  for (const [role, raw] of Object.entries(sources))
    need(typeof raw === "string" && same(id(raw), input.source_identities[role]), "whole input: " + role);
  const core = JSON.parse(sources.core_candidate);
  need(core.schema === "heptatorch.public.reference-warning-core-source-candidate.v1"
      && core.Python_executed === false && core.Torch_executed === false, "source-only core input");
  const policy = input.complete_policy;
  need(policy.complete_original_log.bytes === 2238281
      && policy.complete_original_log.sha256 === "09b9ed8d2b4699b7c28c020b8e3b31f47be88f192e32087ab0f6e4c13a422925"
      && policy.original_default_filter_printed_warnings === 1
      && policy.global_warning_suppression === false
      && policy.original_strict_empty_stderr_unchanged === true, "fixed real failure and strict policy");
  const files = {}, transforms = [];
  function forward(raw, rows, label) {
    for (const row of rows) {
      need(Number.isSafeInteger(row.offset) && row.offset >= 0
          && raw.slice(row.offset,row.offset + row.before.length) === row.before, "forward coordinate: " + label);
      raw = raw.slice(0,row.offset) + row.after + raw.slice(row.offset + row.before.length);
    }
    return raw;
  }
  function inverse(raw, rows, label) {
    for (const row of [...rows].reverse()) {
      need(raw.slice(row.offset,row.offset + row.after.length) === row.after, "inverse coordinate: " + label);
      raw = raw.slice(0,row.offset) + row.before + raw.slice(row.offset + row.after.length);
    }
    return raw;
  }
  function save(path, before, after, edits) {
    need(!Object.hasOwn(files,path), "unique output: " + path);
    need(forward(before === null ? "" : before,edits,path) === after
        && inverse(after,edits,path) === (before === null ? "" : before), "whole reversible output: " + path);
    files[path] = after;
    transforms.push({path,before:before === null ? null : id(before),after:id(after),complete_edits:edits});
  }
  function replace(state, before, after, label) {
    const offset = state.raw.indexOf(before);
    need(offset >= 0 && state.raw.indexOf(before,offset+1) < 0, "one exact anchor: " + label);
    const row={label,offset,before,after};
    state.raw = state.raw.slice(0,offset)+after+state.raw.slice(offset+before.length);
    state.edits.push(row);
  }
  function delta(before,after,label) {
    if(before===after)return [];
    let a=0; while(a<before.length&&a<after.length&&before[a]===after[a])a++;
    let b=0; while(b<before.length-a&&b<after.length-a&&before[before.length-1-b]===after[after.length-1-b])b++;
    return [{label,offset:a,before:before.slice(a,before.length-b),after:after.slice(a,after.length-b)}];
  }
  function formatted(value, indent) { return JSON.stringify(value,null,2).replace(/\n/g,"\n"+indent); }
  function appendField(state,key,value,label) {
    need(!Object.hasOwn(JSON.parse(state.raw),key), "new explicit JSON field: " + key);
    replace(state,"\n}\n",",\n  "+JSON.stringify(key)+": "+formatted(value,"  ")+"\n}\n",label);
  }
  const branches = [
    {tag:"3777",reference:"tests/public_tensor_autograd_reference_v1",front:"tools/public_tensor_autograd_frontend_v1",
     tests:"tests/public_tensor_autograd_frontend_v1",out:"hia-public-tensor-autograd",
     contract:"reference_contract",frontContract:"frontend_contract",deriv:"source_derivations",workflow:"current_workflow",
     workflowPath:".github/workflows/hia-public-tensor-autograd-frontend.yml"},
    {tag:"3908",reference:"tests/public_tensor_autograd_main3908_reference_v1",front:"tools/public_tensor_autograd_main3908_frontend_v1",
     tests:"tests/public_tensor_autograd_main3908_frontend_v1",out:"hia-public-tensor-autograd-main3908",
     contract:"neg_reference_contract",frontContract:"neg_frontend_contract",deriv:"neg_source_derivations",workflow:"neg_workflow",
     workflowPath:".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml"}
  ];
  for (const b of branches) {
    const beforeContract=JSON.parse(sources[b.contract]), beforeFront=JSON.parse(sources[b.frontContract]);
    need(sources[b.contract]===JSON.stringify(beforeContract,null,2)+"\n"
        && sources[b.frontContract]===JSON.stringify(beforeFront,null,2)+"\n", "unchanged original JSON token spelling: "+b.tag);
    const coreRows=core.complete_core_derivations[b.tag];
    for (const [name,role] of [["reference.py","reference"],["read.py","read"]]) {
      const row=coreRows[role],path=b.reference+"/"+name;
      need(same(id(row.complete_before),beforeContract.complete_reference_files[path]),"complete original reference source: "+path);
      save(path,row.complete_before,row.complete_after,row.complete_edits);
    }
    const controlsPath=b.reference+"/warning_controls.py";
    save(controlsPath,null,core.complete_source_controls,[{label:"new isolated non-Torch controls",offset:0,before:"",after:core.complete_source_controls}]);
    const nextContract=JSON.parse(sources[b.contract]);
    for(const name of ["reference.py","read.py","warning_controls.py"]) {
      const path=b.reference+"/"+name; nextContract.complete_reference_files[path]=id(files[path]);
    }
    need(!Object.hasOwn(nextContract,"local_gradient_warning_observation"),"new reference policy field "+b.tag);
    nextContract.local_gradient_warning_observation=policy;
    const contractRaw=JSON.stringify(nextContract,null,2)+"\n",contractPath=b.reference+"/source-contract.json";
    save(contractPath,sources[b.contract],contractRaw,delta(sources[b.contract],contractRaw,"reference pins and exact warning contract"));
    const beforeD=JSON.parse(sources[b.deriv]), ds={raw:sources[b.deriv],edits:[]};
    need(sources[b.deriv]===JSON.stringify(beforeD,null,2)+"\n","complete original derivation text serialization "+b.tag);
    const rows=b.tag==="3777"?beforeD.complete_file_derivations:beforeD.current3908_integration.complete_file_rebindings;
    for(const [name,role] of [["reference.py","reference"],["read.py","read"]]){
      const key="tests/public_tensor_autograd_reference_v1/"+name,old=rows[key],row=JSON.parse(JSON.stringify(old));
      const patch=coreRows[role],path=b.reference+"/"+name;
      need(row.complete_current===patch.complete_before&&same(row.current_identity,id(patch.complete_before)),"whole historical current row "+path);
      need(forward(row.complete_parent,row.complete_edits,path+" old")===row.complete_current
          && inverse(row.complete_current,row.complete_edits,path+" old")===row.complete_parent,"all prior lineage edits retained "+path);
      row.complete_current=patch.complete_after; row.current_identity=id(patch.complete_after);
      row.complete_edits.push(...patch.complete_edits); row.whole_inverse_equal=true;
      const indent=b.tag==="3777"?"    ":"      ";
      replace(ds,formatted(old,indent),formatted(row,indent),"append exact warning edits to whole existing history "+path);
      need(forward(row.complete_parent,row.complete_edits,path+" current")===row.complete_current
          && inverse(row.complete_current,row.complete_edits,path+" current")===row.complete_parent,"whole new history forward/inverse "+path);
    }
    const extension={policy,complete_new_control_file:{path:controlsPath,identity:id(files[controlsPath])},
      existing_history_rows_changed:2,existing_history_row_population_preserved:true,
      original_fixture_identity:beforeContract.fixture,
      original_supervisor_and_custodian_sources:beforeContract.complete_original_sources,
      complete_parent_journal_and_native_API_unchanged:true,
      source_only:true,Python_executed:false,Torch_executed:false,native_executed:false};
    appendField(ds,"local_gradient_warning_observation",extension,"append explicit source-only warning extension");
    const afterD=JSON.parse(ds.raw);
    need(ds.raw===JSON.stringify(afterD,null,2)+"\n","new derivation serialization "+b.tag);
    if(b.tag==="3777"){
      need(Object.keys(afterD.complete_file_derivations).length===21,"all original21 history rows retained");
      need(same(beforeD.complete_journal_composition,afterD.complete_journal_composition),"entire original journal composition unchanged");
    }else{
      need(afterD.complete_parent_source_derivations===beforeD.complete_parent_source_derivations
           &&same(afterD.parent_source_derivations_identity,beforeD.parent_source_derivations_identity)
           &&same(afterD.negation_extension,beforeD.negation_extension),"exact historical parent and neg extension unchanged");
    }
    const derivPath=b.front+"/source-derivations.json";
    save(derivPath,sources[b.deriv],ds.raw,ds.edits);
    const front=JSON.parse(sources[b.frontContract]);
    for(const name of ["reference.py","read.py","warning_controls.py","source-contract.json"]){
      const path=b.reference+"/"+name;front.production_files[path]=id(files[path]);
    }
    front.production_files[derivPath]=id(files[derivPath]);
    front.reference_contract=id(contractRaw);front.source_derivations=id(files[derivPath]);
    need(same(front.planned_reference.reference_contract,beforeFront.reference_contract),"whole original planned reference pin "+b.tag);
    front.planned_reference.reference_contract=id(contractRaw);
    need(!Object.hasOwn(front,"local_gradient_warning_observation"),"new frontend warning field "+b.tag);
    front.local_gradient_warning_observation={reference_contract:id(contractRaw),policy,
      original_numeric_fixture:beforeContract.fixture,source_controls:front.production_files[controlsPath],
      original_process_and_resource_limits_unchanged:true};
    const frontRaw=JSON.stringify(front,null,2)+"\n",frontPath=b.front+"/contract.json";
    save(frontPath,sources[b.frontContract],frontRaw,delta(sources[b.frontContract],frontRaw,"complete current source and contract cascade"));
    const ws={raw:sources[b.workflow],edits:[]};
    const maps=[...ws.raw.matchAll(/^          pins = (\{[^\n]+\})$/gm)];
    const match=maps.filter(m=>Object.hasOwn(JSON.parse(m[1]),b.reference+"/reference.py"));
    need(match.length===1,"one workflow current source map "+b.tag);
    const pinMap=JSON.parse(match[0][1]),beforeMap=JSON.parse(match[0][1]);
    for(const path of Object.keys(files).filter(path=>path.startsWith(b.reference+"/")||path.startsWith(b.front+"/"))){
      if(path!==controlsPath)need(Object.hasOwn(pinMap,path),"existing workflow source pin "+path);
      if(Object.hasOwn(pinMap,path))need(same(pinMap[path],transforms.find(row=>row.path===path).before),"workflow full before pin "+path);
      pinMap[path]=id(files[path]);
    }
    replace(ws,match[0][0],"          pins = "+JSON.stringify(pinMap),"all affected workflow source pins plus controls");
    const command="          python3.12 -I -S -B .tensor-source/"+b.tests+"/check.py \\\n";
    const newCommand="          python3.12 -I -S -B .tensor-source/"+controlsPath+" \\\n"
      +"            --output \"$RUNNER_TEMP/"+b.out+"/reference-warning-source-controls.json\"\n"+command;
    replace(ws,command,newCommand,"isolated warning controls before the unchanged source and native workflow");
    need(ws.raw.split("\n").filter(x=>/^      -(?: name:|$)/.test(x)).join("\n")===
      sources[b.workflow].split("\n").filter(x=>/^      -(?: name:|$)/.test(x)).join("\n"),"all original workflow steps preserved "+b.tag);
    for(const [path,pin]of Object.entries(beforeMap))if(!Object.hasOwn(files,path))need(same(pinMap[path],pin),"unmodified workflow pin "+path);
    save(b.workflowPath,sources[b.workflow],ws.raw,ws.edits);
  }
  save(input.source_control_workflow_path,null,sources.source_control_workflow,
    [{label:"new finite source-only warning control workflow",offset:0,before:"",after:sources.source_control_workflow}]);
  return {schema:"heptatorch.public.reference-local-gradient-warning-repair.v1",
    status:"PASS_SOURCE_GENERATION_AND_COMPLETE_INVERSES_ONLY",
    checks,check_count:checks.length,complete_production_files:files,complete_transforms:transforms,
    source_control_workflow:input.source_control_workflow_path,
    original_failure_preserved:true,original_numeric_fixtures_changed:false,original_HIA_or_Owner_changed:false,
    old_default_warning_count:1,new_warning_events_are_future_actual_observations:true,
    Python_executed:false,Torch_executed:false,native_executed:false,actual_reference_qualified:false};
}
