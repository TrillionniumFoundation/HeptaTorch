function reviewNative17Workflow(packet,identity){
 const need=(ok,msg)=>{if(!ok)throw new Error(msg);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const raw=packet.complete_workflow,oldRaw=packet.complete_original_native_gate_workflow;
 const w=JSON.parse(raw),old=JSON.parse(oldRaw),contract=JSON.parse(packet.complete_files.find(f=>f.path.endsWith("/contract.json")).content);
 const j=w.jobs.native,steps=j.steps,prior=old.jobs.native.steps;
 const NS="tests/rankn_double_matmul17_native3394_v1",WF=".github/workflows/hia-rankn-double-matmul17-native3394.yml";
 need(eq(w.permissions,old.permissions)&&w.permissions.contents==="read","original read-only permissions");
 need(eq(w.on.push.branches,old.on.push.branches)&&eq(w.on.push.paths,[NS+"/**",WF])&&eq(w.on.workflow_dispatch,{}),"exact isolated triggers");
 need(w.concurrency["cancel-in-progress"]===false&&w.concurrency.group==="hia-current3394-native17-$"+"{{ github.ref }}","no automatic cancellation");
 need(eq(Object.keys(w.jobs),["native"])&&j["runs-on"]===old.jobs.native["runs-on"]&&j["timeout-minutes"]===360&&eq(j.defaults,old.jobs.native.defaults),"same complete actual job and original budget");
 need(steps.length===21&&prior.length===13,"all original13 and new8 YAML steps");
 const mapping=[0,1,2,4,8,9,10,11,12,14,15,16,17],preserved=[];
 for(let i=1;i<13;i++){need(eq(steps[mapping[i]],prior[i]),"entire original stage preserved "+i);preserved.push({original:i,current:mapping[i],name:prior[i].name,identity:identity(JSON.stringify(prior[i]))});}
 const first=JSON.parse(JSON.stringify(steps[0]));first.name=prior[0].name;first.with["sparse-checkout"]=prior[0].with["sparse-checkout"];
 need(eq(first,prior[0]),"original checkout flags and action unchanged");
 const legacy="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
 const baseSparse=prior[0].with["sparse-checkout"].split("\n").filter(Boolean),sparse=steps[0].with["sparse-checkout"].split("\n").filter(Boolean);
 need(eq(sparse,[...baseSparse,NS,WF,legacy])&&new Set(sparse).size===sparse.length,"complete original sparse inputs plus only three exact additions");
 const ref=steps[3];need(ref.uses===prior[1].uses&&ref.with.ref===contract.baseline_commit&&ref.with.path===".toolchain/matmul17-reference-base"&&ref.with["persist-credentials"]===false&&ref.with["sparse-checkout-cone-mode"]===false&&ref.with["fetch-depth"]===1,"fixed separate original reference checkout");
 need(eq(ref.with["sparse-checkout"].trimEnd().split("\n").map(x=>x.slice(1)),Object.keys(contract.original_stage_inputs).sort()),"all17 complete fixed original reference paths");
 const localExpected=Object.fromEntries(packet.complete_files.map(f=>[f.path,{bytes:f.bytes,sha256:f.sha256}]));
 localExpected[legacy]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
 const found=steps[5].run.match(/expected = (\{[^\n]*\})\nfields = /);
 need(found,"complete application preflight map");const pins=JSON.parse(found[1]);
 need(eq(pins,localExpected),"all21 exact complete application files plus original common pin");
 const normalized=steps[5].run.replace(found[1],prior[3].run.match(/expected = (\{[^\n]*\})\nfields = /)[1]).replace("PASS_COMPLETE_ORIGINAL17_APPLICATION_RECEIVING_SOURCE_PINS","PASS_COMPLETE_CURRENT3394_NATIVE_RECEIVING_SOURCE_PINS");
 need(normalized===prior[3].run,"entire original physical read and Python compile gate preserved");
 const environment={
  F32DOUBLE17_ROOT:"$"+"{{ runner.temp }}/hia-current3394-native17",
  F32DOUBLE17_PRIVATE:"$"+"{{ runner.temp }}/hia-current3394-native17-private",
  F32DOUBLE17_ARTIFACT:"$"+"{{ runner.temp }}/hia-current3394-native17-artifact",
  F32FILL3394_ROOT:"$"+"{{ runner.temp }}/hia-current3394-native"};
 for(const i of [6,7,13,18])need(eq(steps[i].env,environment),"complete application environment "+i);
 for(const i of [3,5,6,7,13])need(steps[i].if===undefined&&steps[i]["continue-on-error"]===undefined,"no bypass of an application stage "+i);
 need(steps[6].run.includes(NS+'/stage.py --baseline "$GITHUB_WORKSPACE/.toolchain/matmul17-reference-base" --output "$F32DOUBLE17_ROOT/staged-repository"'),"exact separate original staging command");
 need(steps[7].run.includes('G.C.stage(supervisor, staged, root, "source-admission", argv, 900)')&&steps[7].run.includes('PASS_COMPLETE_ORIGINAL17_APPLICATION_SOURCE_ONLY'),"original900-second source admission before all compiler stages");
 need(steps[7].run.includes('original_gate_workflow_is_a_pinned_input_not_the_application_workflow=True')&&steps[7].run.includes('complete_workflow_source=workflow_raw.decode("ascii")'),"actual application workflow source and official context preserved distinctly");
 const argv='python3.12 -I -S -B "$F32DOUBLE17_ROOT/staged-repository/'+NS+'/run.py" --producer-root "$GITHUB_WORKSPACE" --native-baseline "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --source "$F32FILL3394_ROOT/admission" --cold "$F32FILL3394_ROOT/cold" --private-root "$F32DOUBLE17_PRIVATE" --output "$F32DOUBLE17_ROOT/application"\n';
 need(steps[13].run==="set -euo pipefail\nulimit -s 8192\n"+argv,"exact latest two-cold image and private-reference application invocation");
 need([14,15,16,17,18,19,20].every(i=>steps[i].if==="always()"),"all complete original and application failure custody/archive steps remain unconditional");
 const upload=steps[19];need(upload.uses===prior[11].uses&&upload.id==="application_evidence"&&upload.with["if-no-files-found"]==="error"&&upload.with["include-hidden-files"]===true&&upload.with["retention-days"]===30&&upload.with["compression-level"]===6,"original whole archive action and complete retention settings");
 need(upload.with.path===environment.F32DOUBLE17_ARTIFACT+"/","separate complete application artifact root");
 need(steps[20].run===prior[12].run.replace("CURRENT3394_NATIVE_ARTIFACT_IDENTITY","CURRENT3394_NATIVE17_APPLICATION_ARTIFACT_IDENTITY"),"whole original official artifact identity validation");
 const ledger=packet.complete_workflow_ledger;need(eq(identity(oldRaw),ledger.original)&&eq(identity(raw),ledger.current)&&ledger.edits.length===8,"whole eight-stage workflow source ledger");
 let forward=oldRaw;for(const [i,e] of ledger.edits.entries()){need(eq(identity(forward),e.original)&&forward.indexOf(e.before)===e.at&&forward.split(e.before).length===2,"whole workflow forward context "+i);forward=forward.replace(e.before,e.after);need(eq(identity(forward),e.current),"whole workflow intermediate "+i);}need(forward===raw,"whole workflow forward result");
 let global=raw,position=raw;for(const [i,e] of ledger.edits.slice().reverse().entries()){need(global.split(e.after).length===2&&position.slice(e.at,e.at+e.after.length)===e.after,"both whole workflow inverse contexts "+i);global=global.replace(e.after,e.before);position=position.slice(0,e.at)+e.before+position.slice(e.at+e.after.length);need(global===position&&eq(identity(global),e.original),"whole workflow inverse identity "+i);}need(global===oldRaw&&position===oldRaw,"full original workflow restored");
 return {schema:"heptatorch.current3394.original17-native-application.workflow-review.v1",
  status:"PASS_COMPLETE_HOSTED_WORKFLOW_SOURCE_REVIEW_ONLY",qualification:"HOLD",
  original:identity(oldRaw),current:identity(raw),original_stages:13,current_stages:21,
  complete_unchanged_original_steps:preserved,original_checkout_inputs:baseSparse.length,
  original_reference_inputs:17,complete_application_source_pins:22,
  complete_forward_and_both_inverses:true,whole_workflow_transactions:8,
  workflow_application_admission_precedes_compilation:true,original_job_timeout_minutes:360,
  original_native_gate_and_application_budgets_unchanged:true,all_actual_future_results_unset:true,
  exact_source:contract.source,native_gate_publication:contract.native_gate.publication_commit,
  original_case15_expected_status7_unchanged:true,known_source9_failure_not_relabelled:true,
  Python_executed:false,native_executed:false,Torch_executed:false,complete_workflow_not_yet_run:true};
}
