function buildAutograd506607DiagnosticReceiver(input, raws, U, G) {
  "use strict";
  const checks=[], edits=[], enc=x=>JSON.stringify(x,null,2)+"\n";
  const need=(v,label)=>{if(!v)throw Error("Autograd506607 diagnostic SOURCE: "+label);checks.push({label,pass:true});};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const id=raw=>U.identity(raw), pin=raw=>({blob_sha:G(raw,U),...id(raw)});
  for(const row of input.sources){
    need(typeof raws[row.role]==="string","whole input text "+row.role);
    need(same(pin(raws[row.role]),row.identity),"whole input identity "+row.role);
  }
  const c=JSON.parse(raws.config), parent=JSON.parse(raws.parent_contract);
  need(c.schema==="heptatorch.public.autograd3908-failure506607-receiver-source-config.v1","one fixed receiver configuration");
  need(c.directory==="tools/public_tensor_autograd3908_failure506607_receive_v1"
    &&c.workflow_path===".github/workflows/hia-public-autograd3908-failure506607-receive.yml","isolated new namespace");
  const runEnvelope=JSON.parse(raws.actual_run_response),jobsEnvelope=JSON.parse(raws.actual_jobs_response),artifactsEnvelope=JSON.parse(raws.actual_artifacts_response);
  const runRaw=runEnvelope.structuredContent.content, run=JSON.parse(runRaw);
  const jobs=jobsEnvelope.structuredContent.jobs, artifacts=artifactsEnvelope.structuredContent.artifacts;
  need(jobs.length===1&&artifacts.length===2,"complete frozen SDK job/artifact array populations");
  const job=jobs[0];
  const original={run_id:run.id,job_id:job.id,head:run.head_sha,attempt:run.run_attempt,
    workflow_id:run.workflow_id,path:run.path,event:run.event,run_status:run.status,run_conclusion:run.conclusion,
    failure_steps:job.steps.filter(x=>x.conclusion==="failure").map(x=>x.number),
    complete_steps:job.steps.map(x=>Object.fromEntries(["number","name","status","conclusion"].map(y=>[y,x[y]]))),
    complete_original_artifact_ids:artifacts.map(x=>x.id)};
  need(same(original,c.original),"all frozen original attempt and step fields");
  need(original.run_id===50660731861&&original.job_id===156322681865&&original.attempt===1
    &&original.head==="1202144d735dd3f2cabfb1aea8bd8403ce3352ae"
    &&original.run_status==="completed"&&original.run_conclusion==="failure"
    &&same(original.failure_steps,[40]),"original failure remains exact");
  const artifact=artifacts.find(x=>x.id===c.artifact_id);
  need(artifact.id===17385616961&&artifact.name===c.artifact_name&&artifact.size_in_bytes===c.zip.bytes
    &&artifact.digest==="sha256:"+c.zip.sha256&&!artifact.expired
    &&artifact.workflow_run.id===original.run_id&&artifact.workflow_run.head_sha===original.head,
    "the original dtype ZIP carries the failed Autograd bytes");
  need(c.zip.bytes===1638502720&&c.zip.sha256==="225c53ac81a68f2614ec6af329e61541342c5a71575f7ab6d0c23f95aefa8012"
    &&c.excluded_build_only_artifact.id===17386161072,"fixed target and excluded native-only artifact");
  need(c.members===45064&&c.original_regular_payload_bytes===4203815778
    &&c.tar_sha256==="6d1e9d08aa29b8e51c51d82306789636ad232a0346f64bb52883f5aa7d10576b"
    &&same(JSON.parse(c.archive_summary_raw),c.archive_summary),"whole original archive stdout fact");
  for(const [name,role]of [["run","actual_run_response"],["jobs","actual_jobs_response"],["artifacts","actual_artifacts_response"]])
    need(same(pin(raws[role]),c.official_provenance[name]),"original complete official response provenance "+name);
  const actualContract=JSON.parse(raws.actual_contract);
  const P="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",
        R="tests/public_tensor_autograd_main3908_reference_v1/";
  const actualWorkflowPath=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
  const sourcePins={};
  for(const [path,p]of Object.entries(actualContract.production_files)){
    need([P,T,R].some(prefix=>path.startsWith(prefix)),"every original production path is inside original archive includes "+path);
    need(Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[a-f0-9]{64}$/.test(p.sha256),"complete source pin "+path);
    sourcePins["workspace/.tensor-source/"+path]={bytes:p.bytes,sha256:p.sha256};
  }
  sourcePins["workspace/.tensor-source/"+P+"contract.json"]=id(raws.actual_contract);
  sourcePins["workspace/.tensor-source/"+actualWorkflowPath]=id(raws.actual_workflow);
  sourcePins[c.original_archive_helper.path]={bytes:c.original_archive_helper.bytes,sha256:c.original_archive_helper.sha256};
  need(Object.keys(sourcePins).length===58,"all55 original production sources plus contract workflow and archive helper");
  for(const [role,path]of [["actual_api",P+"package/heptatorch/tensors.py"],["actual_observe",T+"observe.py"],
                         ["actual_run",T+"run.py"],["actual_readback",T+"readback.py"]])
    need(same(id(raws[role]),actualContract.production_files[path]),"complete actual selector producer source "+role);
  for(const text of ['tempfile.mkdtemp(prefix="heptatorch-tensor-")','self._journal / "request-events.jsonl"',
    'self._journal / "admission.json"','self._journal / "runtime-state.json"','self._journal / "request-events-readback.json"'])
    need(raws.actual_api.includes(text),"original Runtime journal producer "+text);
  for(const text of ['journals = output / "journals"','tempfile.tempdir = str(journals)','primary = session(runtime, "primary")',
    'secondary = session(other, "secondary")','item = session(current, "returned")'])
    need(raws.actual_observe.includes(text),"original three-session observer "+text);
  need(raws.actual_run.indexOf("pure.process_receipt(record, c, contract)")<raws.actual_run.indexOf("pure.review_observation(contract, installed, selected, side)")
    &&raws.actual_run.includes('for side in ("a", "b"):')
    &&raws.actual_run.includes('output / "report.json"'),"process receipt precedes failed pure reader and side b");
  for(const name of ["runtime.json","request-events.jsonl","request-events-readback.json","runtime-state.json","admission.json",
    "session/requests.frames.bin","session/responses.frames.bin","session/transport.json"])
    need(raws.actual_readback.includes('"'+name+'"'),"every required original journal body consumed by actual reader "+name);
  for(const path of [P.slice(0,-1),T.slice(0,-1),R.slice(0,-1),actualWorkflowPath])
    need(raws.actual_workflow.includes('".tensor-source/'+path+'"'),"original workflow archive include "+path);
  for(const name of ["getw-source-controls.json","reference-warning-source-controls.json","source.json","archive-source-custody.json"])
    need(raws.actual_workflow.includes(name),"original workflow diagnostic producer "+name);
  const contract=JSON.parse(raws.parent_contract);
  Object.assign(contract,{schema:c.receiver_schema,original:c.original,artifact_id:c.artifact_id,
    artifact_name:c.artifact_name,zip:c.zip,tar_sha256:c.tar_sha256,members:c.members,
    original_regular_payload_bytes:c.original_regular_payload_bytes,source_pins:sourcePins,
    selected_prefixes:c.selected_prefixes,selected_exact_paths:c.selected_exact_paths,
    required_members:c.selected_exact_paths,journal_selection:c.journal_selection,
    diagnostic_scope:"All original reports and Owner process bytes required for the first failed side; complete three-session wire and request journals. Entire original ZIP/TAR/manifest validation. No archived code execution.",
    actual_archive_stdout:c.archive_summary,complete_archive_stdout_identity:id(c.archive_summary_raw),
    original_terminal_job_log_identity:{bytes:c.full_original_job_log.bytes,sha256:c.full_original_job_log.sha256},
    original_source:actualContract.source,original_native:actualContract.native,original_Owner:actualContract.Owner,
    expected_application_scope:{original_fixture_cases_per_side:80,original_fixture_actions_per_side:1036,
      original_fixture_capture_count:558,selected_first_side:"a",original_target_sides:["a","b"],
      native_sessions_on_observed_first_side:3,complete_original_receipt_expected:false,
      actual_first_rejected_wire_frame:null,actual_first_rejected_active_handle_state:null},
    official_frozen_metadata_provenance:{complete_SDK_envelope_pins:c.official_provenance,
      original_run_inner_content_preserved:true,job_and_artifact_objects_preserved:true,
      jobs_and_artifacts_count_envelopes_reconstructed_from_complete_arrays:true,
      reconstructed_envelopes_are_original_HTTP_bytes:false},
    excluded_build_only_artifact:c.excluded_build_only_artifact,
    original_source_publication:c.source_parent_commit,
    original_failure_reclassified:false,actual_selected_population:null,actual_selected_bytes:null,
    actual_encoded_bytes:null,actual_original_archive_bytes_received_here:false,actual_Python_executed_here:false,
    public_tensor_qualified:false,canonical_default_changed:false,global_coverage_counts_changed:false});
  contract.limits.whole_ZIP_bytes=c.zip.bytes;
  const oldLimits={...parent.limits},newLimits={...contract.limits};
  delete oldLimits.whole_ZIP_bytes;delete newLimits.whole_ZIP_bytes;
  need(same(oldLimits,newLimits)&&same(contract.memory_limits,parent.memory_limits),"every original generic byte and memory cap unchanged");
  need(contract.limits.maximum_selected_member_bytes===16777216
    &&contract.limits.maximum_selected_total_bytes===67108864
    &&contract.limits.maximum_encoded_characters===4194304
    &&contract.limits.raw_part_bytes===675000&&contract.limits.maximum_stream_bytes===1048576
    &&contract.memory_limits.original_ZIP_memory_mapped===false,"fixed selection and transport bounds");
  const files={};
  const editAt=(role,before,after,label,at)=>{
    need(at>=0&&files[role].slice(at,at+before.length)===before,"exact source edit "+role+" "+label);
    const old=files[role];files[role]=old.slice(0,at)+after+old.slice(at+before.length);
    edits.push({role,label,offset:at,before,after});
  };
  const patch=(role,before,after,label)=>{
    need(files[role].split(before).length-1===1,"unique source edit "+role+" "+label);
    editAt(role,before,after,label,files[role].indexOf(before));
  };
  const replaceAll=(role,before,after,label)=>{
    const count=files[role].split(before).length-1;
    need(count>0,"present namespace edit "+role+" "+label);
    let cursor=0;
    for(let i=0;i<count;i++){
      const at=files[role].indexOf(before,cursor);editAt(role,before,after,label+" "+i,at);cursor=at+after.length;
    }
  };
  files["receive.py"]=raws.parent_receive;
  const start=files["receive.py"].indexOf("def select_original_members(");
  const end=files["receive.py"].indexOf("\ndef receive(",start);
  need(start>0&&end>start,"complete original selector function boundary");
  patch("receive.py",files["receive.py"].slice(start,end),raws.selector.trimEnd()+"\n","complete fixed first-failure selector");
  const rReplacements=[
    ['Receive the fixed ordinary Tensor3908 reports and complete journals without execution.','Receive fixed Autograd506607 failure reports and complete journals without execution.'],
    ['Tensor3908 original receiver: ','Autograd506607 diagnostic receiver: '],
    ['tensor3908_receipt_','autograd506607_receipt_'],
    ['heptatorch.public.tensor3908.receiver-source-lock.v1',c.lock_schema],
    ['heptatorch.public.tensor3908-original-receive.v1',c.receiver_schema],
    ['heptatorch.public.tensor3908.complete-subtree-selection.v1','heptatorch.public.autograd506607.complete-diagnostic-selection.v1'],
    ['heptatorch.public.tensor3908.complete-original-subtree-receipt.v1','heptatorch.public.autograd506607.complete-original-diagnostic-receipt.v1'],
    ['PASS_COMPLETE_ORIGINAL_TENSOR3908_REPORT_BYTES_ONLY','PASS_COMPLETE_ORIGINAL_AUTOGRAD506607_DIAGNOSTIC_BYTES_ONLY'],
    ['FAIL_ORIGINAL_TENSOR3908_RECEIPT','FAIL_ORIGINAL_AUTOGRAD506607_DIAGNOSTIC_RECEIPT'],
    ['hia-public-tensor3908-original-receipt',c.output_name],
    ['hia-public-tensor3908-original-cache',c.cache_name],
  ];
  for(const [a,b]of rReplacements)replaceAll("receive.py",a,b,"receiver namespace "+a);
  patch("receive.py",'original_failure_reclassified=False)\n    R.save(output / "selection.json", selection)',
    'original_failure_reclassified=False, journal_selection=contract["journal_selection"])\n    R.save(output / "selection.json", selection)',"complete selector provenance");
  patch("receive.py",'complete_selected_files=received,\n        complete_selected_file_count',
    'complete_selected_files=received, journal_selection=contract["journal_selection"],\n        complete_selected_file_count',"complete journal selection in byte-only result");
  files["check.py"]=raws.parent_check;
  patch("check.py","def main():\n",raws.selector_controls+"\ndef main():\n","explicit metadata-only selector controls");
  for(const [a,b]of [
    ['Tensor3908 disk ZIP control: ','Autograd506607 disk ZIP control: '],
    ['tensor3908_zip_controls_','autograd506607_zip_controls_'],
    ['heptatorch.public.tensor3908.receiver-source-lock.v1',c.lock_schema],
    ['heptatorch.public.tensor3908.disk-ZIP-controls.v1','heptatorch.public.autograd506607.disk-ZIP-controls.v1'],
    ['hia-public-tensor3908-zip-controls',c.controls_name]
  ])replaceAll("check.py",a,b,"control namespace "+a);
  patch("check.py",'        for name, before in sources.items():\n',
    '        receiver_raw = R.stable(HERE / "receive.py", lock["files"]["receive.py"])[0]\n'
    +'        receiver = load("receive.py", receiver_raw)\n'
    +'        contract_raw = R.stable(HERE / "contract.json", lock["files"]["contract.json"])[0]\n'
    +'        report["diagnostic_selector_controls"] = selector_controls(receiver, json.loads(contract_raw))\n'
    +'        for name, before in sources.items():\n',"execute new selector controls before complete source recheck");
  files["disk_zip.py"]=raws.parent_disk_zip;
  files["original_controller.py"]=raws.parent_controller;
  files["original_download.py"]=raws.parent_download;
  files["original_zip.py"]=raws.parent_zip;
  files["original-run.json"]=runRaw;
  files["original-jobs.json"]=enc({total_count:jobs.length,jobs});
  files["original-artifacts.json"]=enc({total_count:artifacts.length,artifacts});
  files["original-archive-summary.json"]=c.archive_summary_raw;
  files["original-frontend-contract.json"]=raws.actual_contract;
  files["original-current-workflow.yml"]=raws.actual_workflow;
  files["contract.json"]=enc(contract);
  files["README.md"]="# Fixed Autograd506607 failed-attempt diagnostic receipt\n\n"
    +"This source reads only original dtype artifact 17385616961 from failed run 50660731861, job 156322681865, attempt 1. "
    +"The separate native build artifact does not contain the required Autograd wire. The complete 1,638,502,720-byte ZIP and every original TAR member, mode, payload hash, padding and EOF are checked. "
    +"No archived program is executed and no native, Torch, original workflow or job-log API is rerun.\n\n"
    +"The receiver selects the complete first-side observer/report/process bytes, source control reports and three whole session wire/request journals. "
    +"The original observer creates the three journals directly below its output/journals directory; the first failed pure read follows successful process receipt validation. "
    +"The selected population, sizes, encoded budget and earliest rejected wire frame remain unknown until the original artifact is received. "
    +"All 55 frozen original production source identities, the complete original contract/workflow and archive helper are bound to the original manifest.\n\n"
    +"The original disk ZIP reader and three download/ZIP/export helpers are unchanged. The ZIP is downloaded to disk once and read through bounded seek/read operations, never one giant mapping or buffer. "
    +"The 512 MiB process address limit, 1 MiB stream blocks, 16 MiB selected-file cap, 64 MiB selection cap, 675000-byte raw transport parts and 4 MiB total encoded export cap remain in force. "
    +"The original exporter includes the complete original manifest and metadata in its unchanged total budget. An exceeded budget fails explicitly after retaining the original output; no truncation or raised cap is allowed.\n\n"
    +"The new five-step workflow binds all sources, runs the inherited five/seven synthetic ZIP controls plus two/six explicit selector controls, receives this fixed original artifact, always exports complete bytes/failures, and always uploads all retained outputs. "
    +"These checks do not change the original failure or confer native/numerical qualification. The GitHub token has only contents/read and actions/read.\n\n"
    +"Frozen run JSON preserves the original SDK inner content bytes. Complete jobs/artifact objects are preserved in explicit count envelopes constructed from their full original SDK arrays; those envelope bytes are not claimed to be original HTTP bytes. "
    +"The contract records the complete original response pins and original failed attempt tuple.\n";
  const lock={schema:c.lock_schema,files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,id(raw)]))};
  files["source-lock.json"]=enc(lock);
  const lockSha=id(files["source-lock.json"]).sha256;
  files["@workflow"]=raws.parent_workflow;
  for(const [a,b]of [
    ["HIA original Tensor3908 complete report receipt","HIA failed Autograd506607 complete diagnostic receipt"],
    ["tools/public_tensor3908_original_report_receive_v1",c.directory],
    [".github/workflows/hia-public-tensor3908-original-report-receive.yml",c.workflow_path],
    ["hia-public-tensor3908-original-receipt",c.output_name],
    ["hia-public-tensor3908-original-cache",c.cache_name],
    ["hia-public-tensor3908-zip-controls",c.controls_name],
    ["Receive whole original Tensor3908 reports and journals","Receive original failed Autograd reports and complete three-session wire"],
    [id(raws.parent_lock).sha256,lockSha],
  ])replaceAll("@workflow",a,b,"workflow fixed namespace or lock "+a);
  const wf=JSON.parse(files["@workflow"]),oldWf=JSON.parse(raws.parent_workflow);
  need(wf.jobs.receive.steps.length===5&&wf.jobs.receive["timeout-minutes"]===30
    &&same(wf.permissions,oldWf.permissions)&&same(wf.on.push.branches,oldWf.on.push.branches),
    "original five-step timeout and read-only branch permissions unchanged");
  need(wf.jobs.receive.steps[3].if==="${{ always() }}"&&wf.jobs.receive.steps[4].if==="${{ always() }}",
    "complete failure export and retained artifact always paths");
  need(wf.jobs.receive.steps.every(x=>!x.run||!x.run.includes("workflow_dispatch")),
    "receiver workflow does not trigger another workflow");
  for(const [name,role]of [["disk_zip.py","parent_disk_zip"],["original_controller.py","parent_controller"],
    ["original_download.py","parent_download"],["original_zip.py","parent_zip"]])
    need(files[name]===raws[role],"unchanged complete bounded transport helper "+name);
  for(const term of ["raw_part_bytes","maximum_stream_bytes","maximum_encoded_characters",
    'R.export_complete(D, contract, output)','D.parse_tar(archive, manifest, members, visitor)',
    'before == after','native_reexecuted=False','Torch_reexecuted=False',
    'whole receiver source and physical custody unchanged'])
    need((files["receive.py"]+files["contract.json"]).includes(term),"retained original receipt boundary "+term);
  let reverse={...files};
  for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(reverse[e.role].slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+i);
    reverse[e.role]=reverse[e.role].slice(0,e.offset)+e.before+reverse[e.role].slice(e.offset+e.after.length);}
  need(reverse["receive.py"]===raws.parent_receive&&reverse["check.py"]===raws.parent_check
    &&reverse["@workflow"]===raws.parent_workflow,"whole three derived executable sources restore exact original bytes");
  const out={};for(const [name,raw]of Object.entries(files))out[name==="@workflow"?c.workflow_path:c.directory+"/"+name]=raw;
  const fileRows=Object.entries(out).map(([path,raw])=>({path,...pin(raw)}));
  const receipt={schema:"heptatorch.public.autograd506607.diagnostic-source-generation.v1",
    status:"PASS_BOUNDED_SOURCE_ONLY",complete_input_rows:input.sources,complete_checks:checks,
    complete_source_edits:edits,complete_executable_before_after:[
      {role:"receive.py",before:raws.parent_receive,after:files["receive.py"]},
      {role:"check.py",before:raws.parent_check,after:files["check.py"]},
      {role:"workflow",before:raws.parent_workflow,after:files["@workflow"]}],
    complete_output_rows:fileRows,source_check_count:checks.length,
    original_failed_attempt:original,original_source_manifest_bindings:sourcePins,
    complete_original_helper_identities:Object.fromEntries(["disk_zip.py","original_controller.py","original_download.py","original_zip.py"].map(n=>[n,pin(files[n])])),
    all_original_generic_limits_unchanged:true,original_failure_preserved:true,
    current_diagnostic_population:null,current_diagnostic_bytes:null,current_encoded_bytes:null,
    actual_first_rejected_wire_frame:null,actual_Python_control_execution:false,
    actual_archive_received:false,actual_native_executed:false,actual_Torch_executed:false,
    original_job_log_API_called:false,refs_changed:false};
  return {files:out,result:receipt};
}