function buildIndependentActive122Workflow(input, identity, H) {
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), clone=x=>JSON.parse(JSON.stringify(x));
  function need(v,label){if(!v)throw Error("active122 workflow: "+label);}
  const dump=x=>JSON.stringify(x,null,2)+"\n";
  const prefix="tests/legacy_f32_leaf202_active122_native3434_v1";
  const path=".github/workflows/hia-affinity3434-active122-application.yml";
  const oldPath=".github/workflows/hia-affinity3434-original-applications.yml";
  const nativePath=".github/workflows/hia-legacy-f32-leaf202-affinity3434-native.yml";
  const common="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
  need(same(identity(input.parent_workflow),{bytes:77633,sha256:"5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"}),"entire immutable 39a workflow");
  need(same(identity(input.native_workflow),{bytes:26697,sha256:"38d52a2dbd6dacd3e4df5085bb37b10902e5b4b0782a183dad17b7e23915848e"}),"entire immutable original native workflow");
  need(input.profile.namespace===prefix && input.production_publication==="926fc8f70accee049e52c4db54fd5d1fafe41ac7","published active122 original namespace");
  const oldFiles=input.profile.complete_files, contract=JSON.parse(oldFiles["contract.json"]);
  need(Object.keys(oldFiles).length===25 && contract.application_workflow_path===null
    && contract.workflow_integration.status==="PENDING_ROOT_INTEGRATION","original unbound 25 files");
  for(const row of input.profile.complete_roster.files || input.profile.complete_roster) {
    const name=row.path.startsWith(prefix+"/")?row.path.slice(prefix.length+1):row.path;
    need(typeof oldFiles[name]==="string" && same(identity(oldFiles[name]),{bytes:row.bytes,sha256:row.sha256}),"complete original profile file "+name);
  }
  const parent=JSON.parse(input.parent_workflow), native=JSON.parse(input.native_workflow);
  need(dump(parent)===input.parent_workflow && dump(native)===input.native_workflow
       && parent.jobs.native.steps.length===36 && native.jobs.native.steps.length===13,"whole JSON/YAML originals");
  const beforeREADME="The complete original archive code retains all staged inputs, raw runtime/Owner evidence, private environment bytes and failures. This candidate has no workflow binding yet and changes none of the frozen three-application files or their36-step workflow. Python/native/Torch execution remains pending. A future bounded result cannot establish completion of the full PyTorch rewrite.";
  const afterREADME="The complete original archive code retains all staged inputs, raw runtime/Owner evidence, private environment bytes and failures. The independent21-step workflow \`"+path+"\` prepares this profile separately from the frozen36-step three-application workflow. It retains the original affinity3434 source checks, compiler/input32/image16 phases and two62-unit cold builds, then consumes those two images in this application. The application itself does not invoke a compiler or linker. This workflow and its production contract are source-reviewed only; no workflow, Python, native or Torch execution is inferred. A future bounded result cannot establish completion of the full PyTorch rewrite.";
  const rt=H.transaction(oldFiles["README.md"]);
  rt.replace(beforeREADME,afterREADME,"bind independent workflow documentation without changing original case or limits");
  const readme=rt.get(), ct=H.transaction(oldFiles["contract.json"]);
  const oldReadmePin='"README.md": '+JSON.stringify(contract.local_inputs["README.md"],null,2).replace(/\n/g,"\n    ");
  const newReadmePin='"README.md": '+JSON.stringify(identity(readme),null,2).replace(/\n/g,"\n    ");
  ct.replace(oldReadmePin,newReadmePin,"pin only revised workflow documentation");
  ct.replace('"application_workflow_path": null','"application_workflow_path": '+JSON.stringify(path),"bind unique independent application workflow path");
  ct.replace('"status": "PENDING_ROOT_INTEGRATION"','"status": "SOURCE_ONLY_INDEPENDENT_WORKFLOW_PREPARED"',"record source-only workflow preparation");
  const newContract=JSON.parse(ct.get()), files={...oldFiles,"README.md":readme,"contract.json":ct.get()};
  need(newContract.qualification==="HOLD" && newContract.runtime_qualified===false
       && newContract.candidate_native===null && newContract.actual_native_run===null
       && newContract.actual_reference_run===null,"future actual identities remain unset");
  const w=clone(parent), wt=H.transaction(input.parent_workflow);
  w.name="Execute complete original active122 on shared affinity3434 cold images";
  wt.wholeAfter(dump(w),"give independent workflow its own name");
  w.on={push:{branches:clone(parent.on.push.branches),paths:[prefix+"/**",path]},workflow_dispatch:clone(parent.on.workflow_dispatch)};
  wt.wholeAfter(dump(w),"trigger only the independent active122 namespace and new workflow");
  w.concurrency={group:parent.concurrency.group.replace("original-applications","active122-application"),"cancel-in-progress":false};
  wt.wholeAfter(dump(w),"use separate noncancelling concurrency group");
  const steps=parent.jobs.native.steps, map=[0,1,2,3,4,7,12,13,14,15,16,17,18,21,23,24,25,26,33,34,35];
  w.jobs.native.steps=map.map(i=>clone(steps[i]));
  wt.wholeAfter(dump(w),"select one original application scaffold and every required native gate/archive step");
  const current=clone(native.jobs.native.steps[0]);
  current.name="Checkout complete affinity3434 gates and the independent active122 profile";
  const sparse=current.with["sparse-checkout"].split("\n");
  for(const item of [prefix,common,path])need(!sparse.includes(item),"fresh selected checkout path "+item);
  current.with["sparse-checkout"]=[...sparse,prefix,common,path].join("\n");
  w.jobs.native.steps[0]=current;
  wt.wholeAfter(dump(w),"include exact original native inputs plus active122 namespace, common and own workflow");
  const changed=[5,6,7,13,18,19,20], transforms=[];
  for(const at of changed) {
    const source=JSON.stringify(w.jobs.native.steps[at]);
    let text=source.replaceAll("legacy_f32_leaf202_catstack99_native3434_v1","legacy_f32_leaf202_active122_native3434_v1")
                   .replaceAll("NORMAL99","ACTIVE122").replaceAll("normal99","active122");
    w.jobs.native.steps[at]=JSON.parse(text);
    transforms.push({new_step:at,original_step:map[at],complete_before:source,complete_after:text});
  }
  wt.wholeAfter(dump(w),"rebind only selected profile names, paths, environment variables, labels and statuses");
  w.jobs.native.steps[13].name="Run all original122 active-binding commands and16 refusals on both actual affinity3434 images and pinned Torch";
  wt.wholeAfter(dump(w),"state the precise original122 application scope");
  const pre=w.jobs.native.steps[5], match=/\nexpected = ([^\n]+)\nfields = /.exec(pre.run);
  need(match && JSON.parse(match[1])[common],"original complete profile preflight pin population");
  const expected={};
  for(const [name,raw] of Object.entries(files))expected[prefix+"/"+name]=identity(raw);
  expected[common]=JSON.parse(match[1])[common];
  need(Object.keys(expected).length===26 && same(expected[common],{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}),"25 profile files plus unchanged original common");
  pre.run=pre.run.replace(match[0],"\nexpected = "+JSON.stringify(expected)+"\nfields = ");
  wt.wholeAfter(dump(w),"pin all 25 complete active122 files and unchanged common in original receiving-source preflight");
  const source=w.jobs.native.steps[7];
  const pin=/== (\{"bytes":11580,"sha256":"445944c50c0cce465e11df1e6ce6623e8b476dcee8c463d077027ef1f3359c4f"\})/.exec(source.run);
  need(pin,"original full common-module source pin");
  source.run=source.run.replace(pin[1],JSON.stringify(identity(files["common.py"])));
  wt.wholeAfter(dump(w),"bind active122 common before the unchanged original900-second source supervisor");
  const unchanged=map.flatMap((original,index)=>index!==0&&!changed.includes(index)?[{original_step:original,current_step:index,identity:identity(JSON.stringify(steps[original]))}]:[]);
  for(const row of unchanged)need(same(steps[row.original_step],w.jobs.native.steps[row.current_step]),"complete original step retained "+row.original_step);
  need(w.jobs.native.steps.length===21 && Object.keys(w.jobs).length===1
       && !("env" in w.jobs.native) && w.jobs.native["timeout-minutes"]===native.jobs.native["timeout-minutes"],"one21-step job with unchanged original timeout and step-local env");
  for(const token of ["catstack99","NORMAL99","normal99","native22","retained_application","shared_application_join",oldPath])
    need(!dump(w).includes(token),"no unrelated old application input "+token);
  const deltas=[rt.finish(prefix+"/README.md"),ct.finish(prefix+"/contract.json"),wt.finish(path)];
  const candidates={[prefix+"/README.md"]:readme,[prefix+"/contract.json"]:ct.get(),[path]:dump(w)};
  return {
    schema:"heptatorch.active122.independent-workflow-source-build.v1",
    status:"PASS_SOURCE_ONLY_INDEPENDENT_ACTIVE122_WORKFLOW_CONSTRUCTION",
    workflow_path:path,original_application_workflow_path:oldPath,original_gate_workflow_path:nativePath,
    production_publication:input.production_publication,parent_workflow_publication:"39a1718248241ca58634e7f2abaada5dd75f2bfc",
    native_gate_publication:"7dc9d95d44b0cbf24b24db2b1d40d42a2e878459",
    files:candidates,complete_contract:newContract,complete_workflow:w,
    whole_source_derivations:deltas,selected_original_step_map:map,complete_unchanged_step_receipts:unchanged,
    profile_step_rebindings:transforms,
    unchanged_profile_files:Object.entries(oldFiles).filter(([name])=>!["README.md","contract.json"].includes(name))
       .map(([name,raw])=>({path:prefix+"/"+name,...identity(raw),complete_bytes_unchanged:files[name]===raw})),
    complete_profile_receiving_pins:expected,
    original_all_budgets_unchanged:true,original_two_cold_builds:2,original_units_per_cold:62,original_compiler_linker_children:126,
    original36_step_workflow_and_other_profiles_changed:false,original122_requests_and16_refusals_changed:false,
    fixed_workflow_hash_in_contract:false,contract_hash_in_workflow:true,circular_pinning:false,
    application_invokes_compiler_or_linker:false,workflow_invokes_original_gate_once_when_executed:true,
    Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,workflow_executed:false,
    qualification:"HOLD"
  };
}