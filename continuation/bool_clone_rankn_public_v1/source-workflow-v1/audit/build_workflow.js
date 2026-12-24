function buildPublicCloneSource(H, data) {
  const P="continuation/bool_clone_rankn_public_v1/source-workflow-v1/";
  const WF=".github/workflows/hia-bool-clone-public-source.yml";
  const plain=(path,raw)=>({path,...H.identity(raw)});
  const check=(yes,msg)=>{if(!yes)throw new Error(msg);};
  const ready=JSON.parse(data.source_ready_raw), I=JSON.parse(data.source_input_raw);
  const same=(a,b)=>a===b||(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k])));
  check(same(H.identity(data.source_ready_raw),{blob_sha:data.source_ready_pin.blob_sha,bytes:data.source_ready_pin.bytes,sha256:data.source_ready_pin.sha256}),"whole source READY");
  check(ready.publication.files.length===23&&ready.executable.input.blob_sha==="238ddd2e0457d8c270bdd85664ff458ccad58e24","fixed complete original SOURCE");
  check(H.identity(data.source_input_raw).sha256===ready.executable.input.sha256,"whole original source input");
  check(H.identity(data.emitter_parent_raw).blob_sha==="0147a8af8a855fdf0fafcc508c9eefa0479552da","whole original ARM emitter");
  check(H.identity(data.emitter_helper_raw).blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","whole original bounded helper");
  const edits=[
    {before:'PREFIX = "continuation/bool_clone_raw_preservation_v1/source-workflow-v1/"',after:'PREFIX = "'+P+'"',count:1},
    {before:'os.environ["GITHUB_JOB"] == "bool-clone-source"',after:'os.environ["GITHUB_JOB"] == "bool-clone-public-source"',count:1},
    {before:'"heptatorch.raw-bool-clone.source-workflow-input.v1"',after:'"heptatorch.bool-clone-public.source-workflow-input.v1"',count:1},
    {before:'len(roles) == 25',after:'len(roles) == 31',count:1}
  ];
  let emitter=data.emitter_parent_raw;
  for(const e of edits){check(emitter.split(e.before).length-1===e.count,"exact original emitter occurrence");emitter=emitter.replace(e.before,e.after);}
  let inverse=emitter;
  for(const e of edits.slice().reverse()){check(inverse.split(e.after).length-1===e.count,"exact inverse emitter occurrence");inverse=inverse.replace(e.after,e.before);}
  check(inverse===data.emitter_parent_raw,"complete original emitter inverse");
  const verifier=plain(P+"verify_source.py",data.verifier_raw), emit=plain(P+"emit_outputs.py",emitter);
  const helper=plain(P+"retained/emit_complete_or_index.py",data.emitter_helper_raw);
  const order=(a,b)=>a.path<b.path?-1:a.path>b.path?1:0;
  const files=[...ready.publication.files,data.source_ready_pin,verifier,emit,helper].sort(order);
  check(files.length===27&&new Set(files.map(p=>p.path)).size===27,"27 unique full source inputs");
  const runtime=[...Object.values(I.programs),...Object.values(I.original_client14),I.source_basis,I.delta,I.candidate,I.required_hia_function].sort(order);
  check(runtime.length===21&&new Set(runtime.map(p=>p.path)).size===21,"21 original runtime inputs");
  const byPath=Object.fromEntries(files.map(p=>[p.path,p]));
  for(const pin of runtime)check(same(pin,byPath[pin.path]),"original complete runtime pin");
  const roles=[
    ["public-clone-source-report","source/REPORT.json"],["public-clone-source-failure","source/FAILURE.json"],
    ["public-clone-source-stdout","source.stdout"],["public-clone-source-stderr","source.stderr"],["public-clone-source-exit","source.exit"],
    ["complete-input-preflight","preflight.json"],["complete-input-preflight-failure","preflight-failure.json"],
    ["preflight-stdout","preflight.stdout"],["preflight-stderr","preflight.stderr"],["preflight-exit","preflight.exit"],
    ["complete-stopped-source-readback","readback.json"],["complete-stopped-source-readback-failure","readback-failure.json"],
    ["readback-stdout","readback.stdout"],["readback-stderr","readback.stderr"],["readback-exit","readback.exit"],
    ["workflow-exit","workflow.exit"],["original-bounded-emitter-controls","emitter-source-controls/report.json"]
  ];
  for(const path of Object.keys(ready.production.full_after14).sort())roles.push(["complete-client-"+path,"source/client14/"+path]);
  check(roles.length===31,"all31 fixed roles");
  const checkout=[...files.map(p=>p.path),P+"workflow-input.json",WF].sort();
  let template=data.workflow_template_raw;
  const replacements={
    "@GH_REF@":"$"+"{{ github.ref }}","@GH_SHA@":"$"+"{{ github.sha }}",
    "@GH_RUN_ID@":"$"+"{{ github.run_id }}","@GH_ATTEMPT@":"$"+"{{ github.run_attempt }}",
    "@IF_EMIT@":"$"+"{{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}",
    "@IF_ARTIFACT@":"$"+"{{ always() && steps.scope.outcome == 'success' }}",
    "@ARTIFACT_PATH@":"$"+"{{ env.BOOL_PUBLIC_SOURCE_SCOPE }}",
    "@SPARSE@":checkout.map(path=>"            /"+path).join("\n"),"@P@":P,
    "@VERIFY_SHA256@":verifier.sha256,"@APPLY_PATH@":ready.executable.apply.path,
    "@SOURCE_INPUT_PATH@":ready.executable.input.path,"@SOURCE_INPUT_SHA256@":ready.executable.input.sha256
  };
  for(const [a,b]of Object.entries(replacements))template=template.split(a).join(b);
  check(template.split("@WORKFLOW_INPUT_SHA256@").length-1===4,"four complete workflow-input SHA sites");
  check(!/@[A-Z_]+@/.test(template.replaceAll("@WORKFLOW_INPUT_SHA256@","")),"all other template fields resolved");
  const W={
    schema:"heptatorch.bool-clone-public.source-workflow-input.v1",
    core_ready:data.source_ready_pin,core_payloads:ready.publication.files,
    source:{input:ready.executable.input,complete_runtime_inputs:runtime,
      before_observations:225,candidate_observations:277,whole_observations:502,unchanged_shared:215,mutations:7},
    programs:{apply:ready.executable.apply,verify:verifier,emit,original_emitter:helper},
    execution:{job:"bool-clone-public-source",runner:"ubuntu-24.04-arm",machine:"aarch64",
      repository:"TrillionniumFoundation/HeptaTorch",branch:"refs/heads/hia/continuation-20261215",
      job_minutes:20,original_source_seconds:600,original_source_kill_grace_seconds:30},
    source_execution_only:true,
    qualification:{actual_HIA:false,actual_Torch:false,actual_Owner_observed:false,
      native_numeric_qualification:false,public_clone_numeric_qualification:false,full_PyTorch_qualification:false},
    files,file_count:files.length,python_count:files.filter(p=>p.path.endsWith(".py")).length,
    full_file_bytes:files.reduce((n,p)=>n+p.bytes,0),
    console:{roles,one_shared_budget_bytes:2097152,original_controls:2,partial_payloads:false,
      all_complete_original_files_in_single_artifact:true},
    workflow:{path:WF,complete_template:template,exact_checkout_paths:checkout,exact_checkout_count:checkout.length}
  };
  const Wraw=JSON.stringify(W,null,2)+"\n",Wpin=plain(P+"workflow-input.json",Wraw);
  const workflow=template.split("@WORKFLOW_INPUT_SHA256@").join(Wpin.sha256);
  const output={
    [verifier.path]:data.verifier_raw,[emit.path]:emitter,[helper.path]:data.emitter_helper_raw,
    [Wpin.path]:Wraw,[WF]:workflow
  };
  return {files:output,pins:Object.entries(output).map(([path,raw])=>plain(path,raw)),input:W,
    emitter_derivation:{before:data.emitter_parent_pin,after:emit,literal_groups:edits,
      complete_forward_equal:true,complete_inverse_equal:true},
    exact_checkout_paths:checkout,all_original23_payloads_unchanged:true,
    all_original21_runtime_inputs_unchanged:true,original502_observations_and7mutations_unchanged:true,
    actual_CPython_executed:false,actual_HIA_executed:false,actual_Torch_executed:false};
}

