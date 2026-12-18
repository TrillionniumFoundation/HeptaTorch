function generateNative17Workflow(originalWorkflow, contractRaw, commonRaw, identity) {
 const need=(ok,message)=>{if(!ok)throw new Error(message);};
 const original=JSON.parse(originalWorkflow),workflow=JSON.parse(originalWorkflow),contract=JSON.parse(contractRaw);
 const NS="tests/rankn_double_matmul17_native3394_v1",WF=".github/workflows/hia-rankn-double-matmul17-native3394.yml";
 const GATE="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1";
 const job=workflow.jobs.native,old=original.jobs.native.steps;
 need(old.length===13&&job["timeout-minutes"]===360,"all13 original YAML stages and job budget");
 need(original.on.push.branches.length===1&&original.on.push.branches[0]==="hia/continuation-20261215","original continuation branch");
 const appEnv={
  F32DOUBLE17_ROOT:"$"+"{{ runner.temp }}/hia-current3394-native17",
  F32DOUBLE17_PRIVATE:"$"+"{{ runner.temp }}/hia-current3394-native17-private",
  F32DOUBLE17_ARTIFACT:"$"+"{{ runner.temp }}/hia-current3394-native17-artifact",
  F32FILL3394_ROOT:"$"+"{{ runner.temp }}/hia-current3394-native"
 };
 const shell=body=>"set -euo pipefail\nulimit -s 8192\n"+body;
 const pinMap=Object.fromEntries(Object.entries(contract.local_inputs).map(([name,pin])=>[NS+"/"+name,pin]));
 pinMap[NS+"/contract.json"]=identity(contractRaw);
 const legacy="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
 pinMap[legacy]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
 const preflight=old[3].run.replace(/expected = \{[^\n]*\}\nfields = /,
   "expected = "+JSON.stringify(pinMap)+"\nfields = ").replace("PASS_COMPLETE_CURRENT3394_NATIVE_RECEIVING_SOURCE_PINS","PASS_COMPLETE_ORIGINAL17_APPLICATION_RECEIVING_SOURCE_PINS");
 need(preflight!==old[3].run&&preflight.includes(identity(contractRaw).sha256),"all21 complete new source pins and original custody implementation");
 const checkout=JSON.parse(JSON.stringify(old[0]));
 const sparse=checkout.with["sparse-checkout"].split("\n").filter(Boolean);
 for(const path of [NS,WF,legacy]){need(!sparse.includes(path),"new exact checkout addition");sparse.push(path);}
 checkout.with["sparse-checkout"]=sparse.join("\n");
 checkout.name="Checkout exact current3394 native gate and complete original17 application sources";
 const referenceCheckout={
  name:"Checkout all17 original pinned reference and public Owner transport inputs",
  uses:old[1].uses,
  with:{"ref":contract.baseline_commit,"path":".toolchain/matmul17-reference-base","persist-credentials":false,
   "fetch-depth":1,"sparse-checkout-cone-mode":false,
   "sparse-checkout":Object.keys(contract.original_stage_inputs).sort().map(p=>"/"+p).join("\n")+"\n"}
 };
 const verify={name:"Verify complete21 application source files and unchanged original custody source",
  run:preflight};
 const stage={name:"Stage every original reference input and complete application source as independent ordinary files",
  env:appEnv,
  run:shell('python3.12 -I -S -B '+NS+'/stage.py --baseline "$GITHUB_WORKSPACE/.toolchain/matmul17-reference-base" --output "$F32DOUBLE17_ROOT/staged-repository"\n')};
 const commonPin=identity(commonRaw);
 const sourceScript=[
  "import hashlib, importlib.util, json, os, sys",
  "from pathlib import Path",
  'root = Path(os.environ["F32DOUBLE17_ROOT"]).resolve(strict=True)',
  'producer = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)',
  'staged = root / "staged-repository"',
  'here = staged / '+JSON.stringify(NS),
  'path = here / "common.py"',
  "raw = path.read_bytes()",
  "assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == "+JSON.stringify(commonPin),
  'spec = importlib.util.spec_from_file_location("native17_workflow_source_common", path)',
  "G = importlib.util.module_from_spec(spec)",
  "spec.loader.exec_module(G)",
  'assert path.read_bytes() == raw',
  "reads = G.Reads()",
  "value = G.source_inventory(reads)",
  'supervisor, proof = G.original(G.PROCESS, "native17_workflow_original_source_supervisor")',
  'baseline = producer / ".toolchain/matmul17-reference-base"',
  'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"), "--baseline", str(baseline),',
  '        "--producer-root", str(producer), "--output", str(root / "source-admission")]',
  'receipt = G.C.stage(supervisor, staged, root, "source-admission", argv, 900)',
  'report_raw = reads.bind(root / "source-admission/report.json")',
  'report = G.parse(report_raw)',
  'G.need(report["status"] == "PASS_COMPLETE_ORIGINAL17_APPLICATION_SOURCE_ONLY"',
  '       and report["source"] == value["source"] and report["qualification"] == "HOLD"',
  '       and all(report[key] is False for key in ("HIA_executed", "compiler_executed", "native_executed", "Torch_executed", "runtime_qualified")),',
  '       "complete original17 source admission before any native compiler or reference child")',
  'workflow_path = producer / value["application_workflow_path"]',
  'workflow_raw, workflow_physical = G.C.read(workflow_path)',
  'G.dump(root / "source-admission-context.json", dict(',
  '    schema="heptatorch.current3394.original17.application-workflow-source-context.v1",',
  '    status="PASS_COMPLETE_ORIGINAL17_APPLICATION_SOURCE_ONLY",',
  '    source=value["source"], source_report=G.identity(report_raw), complete_original_supervisor_code=proof,',
  '    complete_source_process_receipt=receipt, complete_workflow_source=workflow_raw.decode("ascii"),',
  '    complete_workflow_identity=G.identity(workflow_raw), complete_workflow_physical=workflow_physical,',
  '    official_context={key: os.environ[key] for key in ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF",',
  '        "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF") if key in os.environ},',
  '    original_gate_workflow_is_a_pinned_input_not_the_application_workflow=True,',
  '    captured_source_inputs=reads.unchanged(), native_executed=False, Torch_executed=False, qualification="HOLD"))',
  'print(json.dumps(dict(status=report["status"], source_report=G.identity(report_raw))), flush=True)'
 ].join("\n")+"\n";
 const sourceCheck={name:"Execute full original17 source inverse and API admission under original900-second supervision",
  env:appEnv,run:shell("python3.12 -I -S -B - <<'PY'\n"+sourceScript+"PY\n")};

 const application={
  name:"Run all original17 cases against both cold images and the exact pinned Torch reference",
  env:appEnv,
  run:shell('python3.12 -I -S -B "$F32DOUBLE17_ROOT/staged-repository/'+NS+'/run.py"'+
    ' --producer-root "$GITHUB_WORKSPACE"'+
    ' --native-baseline "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base"'+
    ' --upstream "$GITHUB_WORKSPACE/.toolchain/hepta"'+
    ' --source "$F32FILL3394_ROOT/admission" --cold "$F32FILL3394_ROOT/cold"'+
    ' --private-root "$F32DOUBLE17_PRIVATE" --output "$F32DOUBLE17_ROOT/application"\n')
 };
 const archiveContext=[
  "import json, os",
  "from pathlib import Path",
  'root=Path(os.environ["F32DOUBLE17_ROOT"]).absolute()',
  "root.mkdir(parents=True,exist_ok=True)",
  'context={key:os.environ[key] for key in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF",',
  ' "GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF") if key in os.environ}',
  'value=dict(schema="heptatorch.current3394.original17.application-archive-context.v1",',
  ' official_context=context,qualification="HOLD",success_inferred=False,',
  ' source_report_exists=(root/"source-admission/report.json").is_file(),',
  ' application_report_exists=(root/"application/report.json").is_file())',
  'with (root/"workflow-archive-context.json").open("x") as stream:',
  ' stream.write(json.dumps(value,indent=2,sort_keys=True)+"\\n")'
 ].join("\n")+"\n";
 const archive={
  name:"Archive all attempted application frames whole Owners private inputs and original failures",
  if:"always()",env:appEnv,
  run:shell("python3.12 -I -S -B - <<'PY'\n"+archiveContext+"PY\n"+
   'python3.12 -I -S -B '+NS+'/archive.py --root "$F32DOUBLE17_ROOT" --private-root "$F32DOUBLE17_PRIVATE" --output "$F32DOUBLE17_ARTIFACT"\n')
 };
 const upload={
  name:"Upload complete mode-preserving original17 native and reference application evidence",
  if:"always()",id:"application_evidence",uses:old[11].uses,
  with:{name:"hia-current3394-native17-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}",
   path:"$"+"{{ runner.temp }}/hia-current3394-native17-artifact/","if-no-files-found":"error",
   "include-hidden-files":true,"retention-days":30,"compression-level":6}
 };
 const artifact={
  name:"Record official original17 application archive artifact identity",
  if:"always()",
  env:{NATIVE_ARTIFACT_ID:"$"+"{{ steps.application_evidence.outputs.artifact-id }}",
       NATIVE_ARTIFACT_DIGEST:"$"+"{{ steps.application_evidence.outputs.artifact-digest }}",
       NATIVE_ARTIFACT_URL:"$"+"{{ steps.application_evidence.outputs.artifact-url }}"},
  run:old[12].run.replace("CURRENT3394_NATIVE_ARTIFACT_IDENTITY","CURRENT3394_NATIVE17_APPLICATION_ARTIFACT_IDENTITY")
 };
 workflow.name="Execute original17 current3394 native and pinned Torch trajectories after double cold build";
 workflow.on.push.paths=[NS+"/**",WF];
 workflow.concurrency.group="hia-current3394-native17-$"+"{{ github.ref }}";
 job.steps=[checkout,old[1],old[2],referenceCheckout,old[3],verify,stage,sourceCheck,
            old[4],old[5],old[6],old[7],old[8],application,old[9],old[10],old[11],old[12],
            archive,upload,artifact];
 need(job.steps.length===21,"13 original and8 application stages");
 const preserved=old.slice(1).map(s=>{
  const matches=job.steps.filter(t=>JSON.stringify(t)===JSON.stringify(s));
  need(matches.length===1,"each complete original native stage preserved once: "+s.name);
  return {name:s.name,complete_step:identity(JSON.stringify(s))};
 });
 need(job["timeout-minutes"]===360&&workflow.concurrency["cancel-in-progress"]===false,"original overall timeout and no automatic cancellation");
 const raw=JSON.stringify(workflow,null,2)+"\n";
 return {workflow:raw,whole_original_step_identities:preserved,original_checkout:old[0],
  current_checkout:checkout,reference_checkout:referenceCheckout,complete_application_pin_map:pinMap,
  original_workflow:identity(originalWorkflow),current_workflow:identity(raw),
  complete_app_source_supervisor_script:sourceScript,complete_archive_context_script:archiveContext,
  native_gate_contract:contract.native_gate.contract,
  qualification:"HOLD",actual_compiler_or_runtime_executed:false};
}
