function buildOriginal94SelectionDiagnostic(input,baselineRaw,U) {
  "use strict";
  const I=typeof U==="function"?U:U.identity,checks=[],NS="tools/original94_combined3439_report_receive_v1/";
  const canonical=x=>JSON.stringify(x,null,2)+"\n",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const need=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true});};
  need(eq(I(baselineRaw),{bytes:input.baseline_ready.bytes,sha256:input.baseline_ready.sha256}),"whole immutable baseline ready");
  const base=JSON.parse(baselineRaw),old=base.complete_files;
  need(typeof input.complete_diagnostic_function==="string","complete new diagnostic function");
  const edits=[],files={};
  const patch=(raw,before,after,label)=>{
    const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+before.length)<0,"unique complete edit "+label);
    const next=raw.slice(0,at)+after+raw.slice(at+before.length);
    need(next.slice(at,at+after.length)===after,"complete edit result "+label);
    need(next.slice(0,at)+before+next.slice(at+after.length)===raw,"positional inverse "+label);
    need(next.split(after).length===2&&next.replace(after,before)===raw,"global inverse "+label);
    edits.push({label,at,before,after,original:I(raw),current:I(next)});return next;
  };
  const original=old[NS+"receive.py"];let raw=original;
  raw=patch(raw,"def select(contract, rows):\n",input.complete_diagnostic_function+"def select(contract, rows, D, output):\n","append complete diagnostic helper and extend internal select interface");
  const before='    limits=contract["limits"]\n    need(len(selected)<=limits["maximum_selected_file_count"]\n';
  const after='    limits=contract["limits"]\n'+
    '    bounds=dict(selected_file_count=len(selected)<=limits["maximum_selected_file_count"],\n'+
    '        original_member_bytes=all(table[name]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for name in selected),\n'+
    '        selected_original_bytes=sum(table[name]["identity"]["bytes"] for name in selected)<=limits["maximum_selected_original_bytes"])\n'+
    '    if not all(bounds.values()):\n'+
    '        selection_diagnostic(D,contract,table,selected,historical,output,bounds)\n'+
    '    need(len(selected)<=limits["maximum_selected_file_count"]\n';
  raw=patch(raw,before,after,"diagnose each actual bound before unchanged original combined refusal");
  raw=patch(raw,"def archive(Z,A,contract,zip_path,cache,output):\n","def archive(Z,A,D,contract,zip_path,cache,output):\n","pass unchanged original binary codec to archive");
  raw=patch(raw,"    selected,historical=select(contract,rows)\n",'    write(output/"complete-original-archive.json",manifest_raw)\n    selected,historical=select(contract,rows,D,output)\n',"persist full authenticated manifest before original selected bound");
  raw=patch(raw,'    write(output/"complete-original-archive.json",manifest_raw)\n    dump(output/"complete-TAR-readback.json",tar)\n','    dump(output/"complete-TAR-readback.json",tar)\n',"remove later duplicate fresh manifest write");
  raw=patch(raw,"        selected,zipped,tar=archive(Z,A,contract,zip_path,cache,output)\n","        selected,zipped,tar=archive(Z,A,D,contract,zip_path,cache,output)\n","thread admitted complete original codec through main internal call");
  let inverse=raw;
  for(const row of [...edits].reverse()){
    need(eq(I(inverse),row.current),"inverse whole identity "+row.label);
    need(inverse.slice(row.at,row.at+row.after.length)===row.after,"inverse coordinate "+row.label);
    inverse=inverse.slice(0,row.at)+row.before+inverse.slice(row.at+row.after.length);
    need(eq(I(inverse),row.original),"inverse original identity "+row.label);
  }
  need(inverse===original,"entire original driver restored");
  files[NS+"receive.py"]=raw;
  const construction=JSON.parse(old[NS+"source-construction.json"]);
  const prefix=construction.complete_header+construction.complete_copied_functions.join("");
  need(original.startsWith(prefix)&&raw.startsWith(prefix),"all original bootstrap helpers and full header unchanged");
  need(prefix+construction.complete_new_literal===original,"complete original construction matches baseline driver");
  construction.complete_new_literal=raw.slice(prefix.length);
  construction.complete_selection_diagnostic_derivation={
    schema:"heptatorch.original94.selection-diagnostic-driver-derivation.v1",
    complete_original:original,complete_current:raw,edits,original:I(original),current:I(raw),
    actual_failure:input.actual_failure_packet,original_limits_changed:false,original_selection_changed:false,
    original_successful_execution_repeated:false,Python_executed:false,
    native_executed:false,Torch_executed:false,qualification:"HOLD"};
  construction.authoring_events.push({
    kind:"Actual receiving selection-bound failure; complete manifest was not persisted before refusal",
    receiving_run:50455017356,receiving_job:155681521522,
    failure:input.actual_failure_packet,
    correction:"Preserve complete authenticated manifest, complete actual selection and bounds before the unchanged original refusal; all original limits and report selection remain unchanged.",
    candidate_executed:false});
  files[NS+"source-construction.json"]=canonical(construction);
  files[NS+"README.md"]=old[NS+"README.md"]+input.complete_readme_suffix;
  const lock=JSON.parse(old[NS+"source-lock.json"]),lockChanges=[];
  for(const name of ["receive.py","source-construction.json","README.md"]){
    const path=NS+name;need(eq(lock.files[path],I(old[path])),"original whole lock pin "+name);
    lockChanges.push({path,before:lock.files[path],after:I(files[path])});lock.files[path]=I(files[path]);
  }
  files[NS+"source-lock.json"]=canonical(lock);
  const oldWorkflow=old[".github/workflows/hia-original94-combined3439-report-receive.yml"];
  const workflow=JSON.parse(oldWorkflow),beforeSteps=JSON.parse(oldWorkflow).jobs.receive.steps;
  const previousPin=I(original),nextPin=I(raw),previousLock=I(old[NS+"source-lock.json"]),nextLock=I(files[NS+"source-lock.json"]);
  function one(text,a,b,name){
    need(text.split(a).length===2,"one exact workflow pin "+name);return text.replace(a,b);
  }
  workflow.jobs.receive.steps[1].run=one(workflow.jobs.receive.steps[1].run,JSON.stringify(previousPin),JSON.stringify(nextPin),"entry");
  workflow.jobs.receive.steps[1].run=one(workflow.jobs.receive.steps[1].run,JSON.stringify(previousLock),JSON.stringify(nextLock),"source lock");
  workflow.jobs.receive.steps[2].run=one(workflow.jobs.receive.steps[2].run,previousLock.sha256,nextLock.sha256,"source admission CLI lock");
  const workflowEdits=[];let wfRaw=oldWorkflow;
  for(const ordinal of [1,2]){
    const a=JSON.stringify(beforeSteps[ordinal].run),b=JSON.stringify(workflow.jobs.receive.steps[ordinal].run),at=wfRaw.indexOf(a);
    need(at>=0&&wfRaw.indexOf(a,at+a.length)<0,"one full workflow step string "+ordinal);
    const next=wfRaw.slice(0,at)+b+wfRaw.slice(at+a.length);
    need(next.replace(b,a)===wfRaw,"workflow whole inverse "+ordinal);
    workflowEdits.push({ordinal,at,before:a,after:b,original:I(wfRaw),current:I(next)});wfRaw=next;
  }
  need(eq(JSON.parse(wfRaw),workflow),"all workflow AST fields exactly preserved except three pins");
  files[".github/workflows/hia-original94-combined3439-report-receive.yml"]=wfRaw;
  let wfInverse=wfRaw;for(const row of [...workflowEdits].reverse()){
    need(wfInverse.slice(row.at,row.at+row.after.length)===row.after,"workflow positional inverse "+row.ordinal);
    wfInverse=wfInverse.slice(0,row.at)+row.before+wfInverse.slice(row.at+row.after.length);
  }
  need(wfInverse===oldWorkflow,"whole original workflow restored");
  const changed=Object.keys(files),unchanged=[];
  for(const [path,text]of Object.entries(old)){
    if(!changed.includes(path))unchanged.push({path,...I(text)});
  }
  need(changed.length===5,"only five production files changed");
  const finalFiles={...old,...files};
  for(const [path,pin]of Object.entries(lock.files)){
    const text=finalFiles[path];
    if(text!==undefined)need(eq(I(text),pin),"complete final locked local source "+path);
    else need(base.external_files.some(row=>(row.path===path||row.repository_path===path)&&row.bytes===pin.bytes&&row.sha256===pin.sha256),"original external whole log input preserved "+path);
  }
  need(finalFiles[NS+"source-contract.json"]===old[NS+"source-contract.json"],"entire contract and all limits unchanged");
  const transactionFiles=changed.map(path=>({path,complete_original:old[path],complete_current:files[path],original:I(old[path]),current:I(files[path])}));
  const report={schema:"heptatorch.original94.selection-diagnostic-source-build.v1",status:"PASS_SOURCE_ONLY",
    check_count:checks.length,checks,baseline_ready:input.baseline_ready,actual_failure_packet:input.actual_failure_packet,
    exact_driver_edits:edits.length,exact_workflow_step_edits:workflowEdits.length,
    complete_changed_file_pins:changed.map(path=>({path,...I(files[path])})),complete_unchanged_file_pins:unchanged,
    complete_external_original_log_parts:base.external_files,
    limits_changed:false,selection_changed:false,original_failure_reclassified:false,
    original_application_repeated:false,original_native_repeated:false,Python_executed:false,
    candidate_receiver_executed:false,qualification:"HOLD"};
  return {complete_files:files,complete_driver_edits:edits,complete_workflow_edits:workflowEdits,
    complete_lock_edits:lockChanges,complete_file_transactions:transactionFiles,complete_report:report};
}
