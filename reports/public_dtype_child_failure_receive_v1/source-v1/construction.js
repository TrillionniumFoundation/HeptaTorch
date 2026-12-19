function constructDtypeChildFailureSources(input,U) {
  const NS="tools/public_dtype_child_failure_receive_v1/";
  const need=(ok,label)=>{if(!ok)throw Error(label);};
  const files={...input.complete_original_files};
  need(Object.keys(files).length===14,"all fourteen original inputs");
  const C=JSON.parse(JSON.stringify(input.complete_initial_contract));
  const frontend=JSON.parse(files[NS+"original-frontend-source-contract.json"]);
  for(const[name,pin]of Object.entries(frontend.original_files)){
    const path="workspace/"+name;
    need(!(path in C.source_pins)||JSON.stringify(C.source_pins[path])===JSON.stringify(pin),"original source pin agrees "+path);
    C.source_pins[path]=pin;
  }
  C.complete_original_workflow_source_SHA256_inputs=Object.fromEntries(
    Object.entries(frontend.original_workflow_complete_sha256_pins).map(([p,s])=>["workspace/"+p,s]));
  C.missing_original_process_outputs_are_preserved_as_absent=true;
  files[NS+"contract.json"]=JSON.stringify(C,null,2)+"\n";
  let driver=input.complete_driver_before_context;
  for(const edit of input.complete_driver_context_edits){
    need(driver.split(edit.before).length===2,"unique entire driver edit");
    driver=driver.replace(edit.before,edit.after);
  }
  need(driver.includes('CONTRACT_SHA256 = "'+U.identity(files[NS+"contract.json"]).sha256+'"'),"source-owned contract bound");
  let restored=driver;
  for(const edit of [...input.complete_driver_context_edits].reverse()){
    need(restored.split(edit.after).length===2,"unique entire inverse driver edit");
    restored=restored.replace(edit.after,edit.before);
  }
  need(restored===input.complete_driver_before_context,"whole inverse original WIP1 driver");
  files[NS+"receive.py"]=driver;
  files[NS+"README.md"]=input.complete_README;
  const lock={schema:"heptatorch.public.dtype-child-failure-source-lock.v1",
    files:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)])),archived_code_executed:false};
  const lockRaw=JSON.stringify(lock,null,2)+"\n";
  files[NS+"source-lock.json"]=lockRaw;
  let wf=input.complete_workflow_template;
  const replacements={SOURCE_LOCK_SHA256:U.identity(lockRaw).sha256,
    EXPR_REF:"github.ref",EXPR_SHA:"github.sha",EXPR_TOKEN:"github.token",
    EXPR_RUN:"github.run_id",EXPR_ATTEMPT:"github.run_attempt",EXPR_TEMP:"runner.temp",
    EXPR_OUTCOME:"steps.evidence.outcome",EXPR_ID:"steps.evidence.outputs.artifact-id",
    EXPR_DIGEST:"steps.evidence.outputs.artifact-digest"};
  const edits=[];
  for(const[key,value]of Object.entries(replacements)){
    const before="__"+key+"__",after=key==="SOURCE_LOCK_SHA256"?value:"$"+"{{ "+value+" }}";
    const count=wf.split(before).length-1;need(count>0,"full actual workflow template marker "+key);
    edits.push({before,after,count});
    wf=wf.split(before).join(after);
  }
  need(!/__\w+__/.test(wf),"no missing final workflow binding");
  let template=wf;
  for(const edit of [...edits].reverse()){
    need(template.split(edit.after).length-1===edit.count,"whole unique inverse workflow field");
    template=template.split(edit.after).join(edit.before);
  }
  need(template===input.complete_workflow_template,"full workflow inverse");
  files[".github/workflows/hia-public-dtype-child-failure-receive.yml"]=wf;
  return {schema:"heptatorch.public.dtype-child-failure-receive.complete-construction.v1",
    status:"SOURCE_ONLY_FIXED_FAILURE_RECEIVER_NOT_EXECUTED",complete_files:files,
    complete_file_identities:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)])),
    complete_workflow_template_edits:edits,entire_workflow_forward_and_inverse:true,
    entire_driver_context_forward_and_inverse:true,unchanged_original_input_files:14,
    current_original_dtype_and_Tensor_sources_modified:false,refs_modified:false,
    archived_code_executed:false,Python_executed:false,native_executed:false,
    original_failure_reclassified:false};
}

