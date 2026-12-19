function generateBool25ExistingImageWorkflow(input,U){
  const need=(v,m)=>{if(!v)throw Error("Bool25 existing-image workflow: "+m);};
  const id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const clone=x=>JSON.parse(JSON.stringify(x));
  const fixed={
    prepared:{bytes:1577821,sha256:"702fc739b7bdf10e855506611b29f996f8d9c30ae7525d8549486d8b2e7d897f"},
    builder:{bytes:11348,sha256:"abc38996f49cca42bbe696c0dd1851baf9fb81e90bca94bab97d4a53a682caa5"},
    workflow:{bytes:50786,sha256:"9468b8ca3cc02ea220fb47c6382558daf61e0187e35d649c7f5b32c42d9d972d"},
    admission:{bytes:3492,sha256:"63f003dd9ec36a77bf65da7685c95449be1a74d34a0791bb5e43028376818035"},
    diagnostic:{bytes:20284,sha256:"53d3f67f88df8eda45d154f66585fbd3f32d3d342a06e56840773d7418abac9d"}
  };
  for(const [key,pin]of Object.entries(fixed))need(same(id(input[key+"_raw"]),pin),"whole immutable "+key);
  const prepared=JSON.parse(input.prepared_raw);
  const finalize=new Function(input.builder_raw+"\nreturn finalizeBool25ExistingImagesApplication;")();
  const application=finalize(prepared,{admission_raw:input.admission_raw,diagnostic_raw:input.diagnostic_raw},U);
  const NS="tests/bool_not25_existing_images3435_v1",OLD="tests/bool_not25_native3435_v1";
  const WF=".github/workflows/hia-bool-not3435-existing-images-native25.yml";
  need(application.namespace===NS&&application.files.length===29,"complete finalized application and two actual inputs");
  const files=Object.fromEntries(application.files.map(r=>{need(same(id(r.content),{bytes:r.bytes,sha256:r.sha256}),"whole finalized file");return[r.path,r.content];}));
  const originalContract=files[NS+"/contract.json"],contract=JSON.parse(originalContract);
  const beforeStatus='"status": "SOURCE_PREPARED_NO_WORKFLOW_CREATED"';
  const afterStatus='"status": "SOURCE_AND_WORKFLOW_FROZEN_APPLICATION_EXECUTION_PENDING"';
  need(originalContract.split(beforeStatus).length===2,"one source-only workflow preparation status");
  files[NS+"/contract.json"]=originalContract.replace(beforeStatus,afterStatus);
  need(files[NS+"/contract.json"].split(afterStatus).length===2&&files[NS+"/contract.json"].replace(afterStatus,beforeStatus)===originalContract,"complete contract workflow-only inverse");
  const contractLedger={before:id(originalContract),after:id(files[NS+"/contract.json"]),at:originalContract.indexOf(beforeStatus),before_text:beforeStatus,after_text:afterStatus,all_other_fields_unchanged:true};
  const sourcePrefix="reports/legacy_f32_leaf202_3434_v1/source-v1/";
  const componentPrefix="tools/current_runtime/bool_not3435_v1/";
  const sourceNames=[0,1,2,3].map(i=>sourcePrefix+"aggregate.part-"+i+".hepta").concat(["compose.py","source-lock.json","wrapper.hepta"].map(n=>componentPrefix+n));
  const sourcePins=Object.fromEntries(sourceNames.map(n=>{need(contract.producer_inputs[n],"whole original source asset");return[n,contract.producer_inputs[n]];}));
  for(const n of ["compose.py","source-lock.json","wrapper.hepta"]){
    need(same(id(input.complete_component_sources[n]),sourcePins[componentPrefix+n]),"complete exact original component "+n);
  }
  const sourceLock=JSON.parse(input.complete_component_sources["source-lock.json"]);
  need(same(sourceLock.source,contract.source)&&sourceLock.parent.bytes===11274792&&sourceLock.parent.sha256==="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718","fixed source-only parent and result");
  const parent=JSON.parse(input.workflow_raw),old=parent.jobs.native.steps,steps=[],derivations=[];
  need(old.length===21&&parent.jobs.native["timeout-minutes"]===360,"whole original job and limit");
  const E={BOOL3435_NOT25_ROOT:"$"+"{{ runner.temp }}/hia-bool3435-existing-images-not25",
    BOOL3435_NOT25_PRIVATE:"$"+"{{ runner.temp }}/hia-bool3435-existing-images-not25-private",
    BOOL3435_NOT25_ARTIFACT:"$"+"{{ runner.temp }}/hia-bool3435-existing-images-not25-artifact"};
  function derive(i,fields){
    const row=clone(old[i]);
    const delta=[];
    for(const[k,v]of Object.entries(fields)){delta.push({key:k,existed:Object.prototype.hasOwnProperty.call(row,k),before:row[k]??null,after:clone(v)});row[k]=clone(v);}
    const back=clone(row);for(const d of delta.slice().reverse()){if(d.existed)back[d.key]=d.before;else delete back[d.key];}
    need(same(back,old[i]),"whole original step object inverse "+i);
    derivations.push({original_index:i,new_index:steps.length,complete_original:old[i],complete_current:row,complete_field_edits:delta,whole_object_inverse:true});
    steps.push(row);return row;
  }
  const COMMON="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
  const commonPin={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
  const checkout=clone(old[0]["with"]);
  checkout["sparse-checkout"]=[NS,COMMON,WF].join("\n")+"\n";
  derive(0,{name:"Checkout exact existing-image Bool25 application and complete source custody","with":checkout});
  const fixedSourceCheckout=clone(old[3]);
  fixedSourceCheckout.name="Checkout the exact original3434 source pieces and original Bool3435 source-only composer";
  fixedSourceCheckout["with"]={ref:"3ae87b3da2f15b868b42129f029454540bf30716",path:".source/bool3435-original","persist-credentials":false,"fetch-depth":1,"sparse-checkout-cone-mode":false,"sparse-checkout":sourceNames.map(n=>"/"+n).join("\n")+"\n"};
  steps.push(fixedSourceCheckout);
  steps.push(clone(old[3]));
  const expected=Object.fromEntries(Object.entries(files).map(([n,c])=>[n,id(c)]));
  expected[COMMON]=commonPin;
  for(const[n,p]of Object.entries(sourcePins))expected[".source/bool3435-original/"+n]=p;
  for(const[n,p]of Object.entries(contract.original_stage_inputs))expected[".toolchain/affinity3434-reference-base/"+n]=p;
  const oldExpected=old[5].run.match(/^expected = (.+)$/m);
  need(oldExpected&&oldExpected.length===2,"one full original source pin literal");
  let pinRun=old[5].run.replace(oldExpected[0],"expected = "+JSON.stringify(expected));
  pinRun=pinRun.replace("PASS_COMPLETE_BOOL_NOT25_APPLICATION_RECEIVING_SOURCE_PINS","PASS_COMPLETE_BOOL_NOT25_EXISTING_IMAGE_APPLICATION_SOURCE_PINS");
  derive(5,{name:"Verify all final application actual-receipt and immutable source-only input bytes",run:pinRun,id:"bool_not25_pins"});
  derive(6,{name:"Stage the same17 fixed reference inputs and final29 Bool25 files",env:E,run:old[6].run.split(OLD).join(NS)});
  let sourceCheck=old[7].run.split(OLD).join(NS);
  sourceCheck=sourceCheck.replace("complete bool-not25 source admission before any native compiler or reference child","complete bool-not25 source admission before any received image or reference child");
  sourceCheck=sourceCheck.replace("historical3434_gate_workflow_remains_an_immutable_source_dependency=True,\n    actual_bool3435_gate_and_application_share_this_workflow=True,",
    "historical3435_build_evidence_is_preserved_as_history=True,\n    actual_native_images_must_equal_the_two_complete_received_original_images=True,\n    native_images_built_in_this_workflow=False,\n    original_failed_application_qualification_transferred=False,");
  need(sourceCheck!==old[7].run&&!sourceCheck.includes("actual_bool3435_gate_and_application_share_this_workflow=True"),"source context does not claim a fresh build");
  derive(7,{name:"Run original complete source admission under unchanged900-second supervision",env:E,run:sourceCheck,id:"bool_not25_source"});

  need(same(id(input.complete_reconstruction_run),{bytes:5209,sha256:"822612dd92ca9e9b6f1da1d75d1840d9706fc867aa8a54fd337745dc9448a0c1"}),"whole bounded original source-only reconstruction program");
  steps.push({name:"Reconstruct exact original Bool3435 HIA source without compiling either image",
    id:"bool_not25_reuse_source","timeout-minutes":15,env:E,run:input.complete_reconstruction_run});
  steps.push({name:"Receive the complete fixed successful artifact and retain original failed observation",
    id:"bool_not25_receipt","timeout-minutes":15,
    env:{...E,GH_TOKEN:"$"+"{{ secrets.GITHUB_TOKEN }}"},
    run:'set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "$BOOL3435_NOT25_ROOT/staged-repository/'+NS+'/receipt_materialize.py" --output "$BOOL3435_NOT25_ROOT/received-receipt"\n'});
  derive(13,{name:"Reuse the two exact original3435 images for all25 commands and new actual fixed Torch",
    id:"bool_not25_application",
    if:"always() && steps.bool_not25_source.outcome == 'success' && steps.bool_not25_reuse_source.outcome == 'success' && steps.bool_not25_receipt.outcome == 'success'",
    env:E,
    run:'set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "$BOOL3435_NOT25_ROOT/staged-repository/'+NS+'/run.py" --receipt-root "$BOOL3435_NOT25_ROOT/received-receipt/complete-members/actual" --source-file "$BOOL3435_NOT25_ROOT/reconstructed-source/aggregate.hepta" --private-root "$BOOL3435_NOT25_PRIVATE" --output "$BOOL3435_NOT25_ROOT/application"\n'});
  let archive=old[18].run.split(OLD).join(NS);
  archive=archive.replace('schema="heptatorch.bool3435-affinity.bool-not25.application-archive-context.v1"',
    'schema="heptatorch.bool3435-existing-images.bool-not25.application-archive-context.v1"');
  archive=archive.replace('application_report_exists=(root/"application/report.json").is_file())',
    'application_report_exists=(root/"application/report.json").is_file(),\n receipt_materialization_report_exists=(root/"received-receipt/materialization-report.json").is_file(),\n source_reconstruction_report_exists=(root/"reconstructed-source/source-admission.json").is_file(),\n compiler_or_linker_run_by_this_workflow=False,\n original_failed_application_qualification_transferred=False)');
  derive(18,{name:"Always archive full new application original receipt source custody and any failure",env:E,run:archive});
  const upload=clone(old[19]["with"]);
  upload.name="hia-bool3435-existing-images-not25-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}";
  upload.path=E.BOOL3435_NOT25_ARTIFACT+"/";
  derive(19,{name:"Always preserve complete existing-image Bool25 evidence","with":upload});
  derive(20,{name:"Record official complete new Bool25 application artifact identity",
    run:old[20].run.replace("BOOL3435_NOT25_APPLICATION_ARTIFACT_IDENTITY","BOOL3435_EXISTING_IMAGES_NOT25_APPLICATION_ARTIFACT_IDENTITY")});
  const workflow=clone(parent);
  workflow.name="Bool3435 received original images and exact public25 fixed Torch application";
  workflow.on={push:{branches:clone(parent.on.push.branches),paths:[NS+"/**",WF]},workflow_dispatch:{}};
  workflow.permissions={contents:"read",actions:"read"};
  workflow.concurrency={group:"hia-bool-not3435-existing-images-native25-$"+"{{ github.ref }}","cancel-in-progress":false};
  workflow.jobs.native={...clone(parent.jobs.native),steps};
  need(!Object.prototype.hasOwnProperty.call(workflow.jobs.native,"env"),"runner contexts stay in admitted step environments");
  need(steps.length===12&&same(steps[2],old[3]),"one original17 reference checkout and minimal12-step application");
  const runText=steps.filter(s=>typeof s.run==="string").map(s=>s.run).join("\n");
  need(!runText.includes('native_build.py"')&&!runText.includes('--phase cold')&&!runText.includes('.toolchain/hepta')&&!runText.includes('.toolchain/public32-fixed-base'),"no compiler linker toolchain or cold-build execution");
  need(!steps.some(s=>s["continue-on-error"]===true),"failed source/materialization/application exits remain job failures");
  need(steps.slice(-3).every(s=>s.if==="always()"),"whole original always archive upload and identity finalization");
  const workflowRaw=JSON.stringify(workflow,null,2)+"\n";
  files[WF]=workflowRaw;
  const restored=clone(workflow);
  restored.name=parent.name;restored.on=parent.on;restored.permissions=parent.permissions;
  restored.concurrency=parent.concurrency;restored.jobs=parent.jobs;
  need(same(restored,parent),"complete original workflow object reconstructed without changing the original file");
  for(const r of application.files)if(r.path!==NS+"/contract.json")
    need(files[r.path]===r.content,"all28 complete finalized application inputs unchanged "+r.path);
  need(contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null&&contract.qualification==="HOLD","all original actual execution fields remain unset");
  return {
    schema:"heptatorch.bool25.existing-images.workflow-source.v1",
    status:"SOURCE_READY_WITH_ACTUAL_ORIGINAL_RECEIPT_NEW_APPLICATION_PENDING",
    namespace:NS,workflow_path:WF,
    files:Object.entries(files).map(([path,content])=>({path,content,...id(content)})),
    original_preparation:fixed.prepared,original_builder:fixed.builder,
    complete_actual_receipt_admission:fixed.admission,complete_original_diagnostic:fixed.diagnostic,
    original_workflow:{identity:fixed.workflow,complete_source:input.workflow_raw},
    complete_derived_step_ledgers:derivations,
    original_reference_checkout_whole_unchanged:true,
    old_build_only_step_indices_omitted:[1,2,4,8,9,10,11,12,14,15,16,17],
    complete_new_fixed_source_checkout:fixedSourceCheckout,
    complete_new_source_reconstruction_step:steps[6],
    complete_new_receipt_materialization_step:steps[7],
    complete_contract_workflow_status_derivation:contractLedger,
    complete_source_only_assets:sourcePins,
    complete_runtime_preservation:{
      original25_fixture_and_source_events_unchanged:true,original_fourteen_fields_unchanged:true,
      original_two_native_processes_and_three_refusals_per_process_unchanged:true,
      original_reference_Source_and_complete_custody_unchanged:true,
      original_process_budgets_and_supervision_unchanged:true,original_whole_archive_algorithm_unchanged:true,
      whole_actual_receipt_materialized_before_images_execute:true,
      original_failed_report_and_two_original_images_are_distinct_from_new_application:true,
      new_compiler_or_linker_processes:0,qualification_transferred:false
    },
    whole_new_workflow:id(workflowRaw),
    Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
}
