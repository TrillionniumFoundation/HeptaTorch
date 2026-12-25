function deriveSharedUAWorkflow(original, oldOuter, oldPreflight, successor, successorPreflight, H) {
  const WF_PATH=".github/workflows/hia-main4396-observing-source-two-cold.yml";
  const NS="continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/";
  const need=(ok,msg)=>{if(!ok)throw Error(msg);};
  const fields=["blob_sha","bytes","sha256"];
  const id=(x)=>Object.fromEntries(fields.map(k=>[k,x[k]]));
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const verify=(record)=>{need(record&&typeof record.raw==="string"&&record.pin,"complete body record required");need(equal(H.identity(record.raw),id(record.pin)),"whole body 3ID "+record.pin.path);return record.raw;};
  const validPin=p=>need(p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(c=>c&&c!=="."&&c!=="..")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&(p.bytes>0||equal(id(p),H.identity(""))),"complete relative immutable pin");
  for(const r of [original,oldOuter,oldPreflight,successor,successorPreflight]){validPin(r.pin);verify(r);}
  need(original.pin.path===WF_PATH&&original.pin.blob_sha==="1553c6b48098277c0f3ae25afb999b0fdb5902f6"&&original.pin.bytes===214124&&original.pin.sha256==="2a01b1ce4e866361a7ea29f6a8832d71a3521991647192af512862282d2dfda8","fixed original workflow");
  need(oldOuter.pin.blob_sha==="ce40f9e37944883156245feaf2baf07e26260354"&&oldPreflight.pin.blob_sha==="3fc5fde97f54e6109542377ab410fba294888d43","fixed original W and preflight");
  const donor=JSON.parse(oldOuter.raw), W=JSON.parse(successor.raw);
  need(successor.pin.path===NS+"workflow-input.json"&&successorPreflight.pin.path===NS+"preflight.py","actual shared successor namespace");
  need(W.programs.workflow.path===NS+"workflow.py"&&equal(W.programs.preflight,successorPreflight.pin),"actual bound outer/preflight roles");
  need(W.profile!==donor.profile&&W.source_provider.path.startsWith("continuation/main64_shared_ua_entry_source_v1/"),"explicit new shared SOURCE authority");
  need(donor.build_scope.functions===4396&&W.build_scope.functions===4397&&W.build_scope.units===64&&W.build_scope.source82===82&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65,"full actual 4397/64/82/68/65 SOURCE scope");
  need(equal(W.build_scope.source_chain_order,[...donor.build_scope.source_chain_order,"shared-ua-entry"]),"append final shared SOURCE stage");
  for(const k of ["actual_context","budget","build_driver_variant","console_bytes","controller_seconds","execution_step_minutes","job","job_minutes","phase_seconds","post_capture","qualification","retained_commit","retained_files","retained_tree","required_success_whole_roles"])need(equal(W[k],donor[k]),"preserved outer field "+k);
  need(W.job==="main4396-source-cold"&&W.job_minutes===249&&W.execution_step_minutes===211&&W.console_bytes===(2<<20),"fixed historical job, fixed limits");
  need(equal(W.budget.step_minutes,[10,10,1,5,211,5,5])&&W.budget.phase_count===16&&W.budget.run_phase_cap_sum_seconds===10500&&W.budget.new_run_process_envelope_seconds===11524&&W.budget.independent_complete_reader_seconds===600&&W.budget.new_combined_parent_envelope_seconds===12424&&W.budget.outer_shell_timeout_seconds===12514&&W.budget.outer_shell_kill_after_seconds===30,"all actual process budgets unchanged");
  need(W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&equal(W.emission_roles.slice(0,534),donor.emission_roles)&&equal(W.priority_roles.slice(0,207),donor.priority_roles),"preserved ordered534/207/25 plus two shared evidence roles");
  need(new Set(W.emission_roles.map(x=>x.role)).size===536&&new Set(W.priority_roles).size===209,"unique exact role names");
  need(W.retained_files.length===68,"whole retained carrier");
  for(const p of W.files)validPin(p);
  const paths=W.files.map(p=>p.path);
  need(equal(paths,[...new Set(paths)].sort()),"whole unique sorted new runtime union");
  need(W.file_count===W.files.length&&W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0)&&W.python_count===W.files.filter(p=>p.path.endsWith(".py")).length,"complete union counts");
  const byPath=new Map(W.files.map(p=>[p.path,p]));
  for(const p of Object.values(W.programs))need(equal(byPath.get(p.path),p),"complete program authority "+p.path);
  const oldPaths=[...new Set([WF_PATH,oldOuter.pin.path,...donor.files.map(p=>p.path)])].sort();
  const newPaths=[...new Set([WF_PATH,successor.pin.path,...paths])].sort();
  need(oldPaths.length===874&&newPaths.length===W.files.length+2,"actual complete workflow and input checkout union");
  for(const p of newPaths)need(/^[A-Za-z0-9_.\/-]+$/.test(p),"safe literal checkout path");
  let out=original.raw;
  const edits=[];
  function replaceExact(label,before,after,count=1){
    need(before!==after&&before.length>0,"nonempty exact change "+label);
    const occurrences=out.split(before).length-1;
    need(occurrences===count,"exact preimage occurrence count "+label+": "+occurrences);
    const beforePin=H.identity(before),afterPin=H.identity(after);
    out=out.split(before).join(after);
    edits.push({label,before,after,occurrences:count,before_identity:beforePin,after_identity:afterPin});
  }
  const pushOld=oldPaths.map(p=>"      - '"+p+"'\n").join("");
  const pushNew=newPaths.map(p=>"      - '"+p+"'\n").join("");
  replaceExact("complete push path list","    paths:\n"+pushOld+"  workflow_dispatch: {}\n","    paths:\n"+pushNew+"  workflow_dispatch: {}\n");
  const checkoutOld=oldPaths.map(p=>"            "+p+"\n").join("");
  const checkoutNew=newPaths.map(p=>"            "+p+"\n").join("");
  replaceExact("complete current sparse checkout","          sparse-checkout: |\n"+checkoutOld+"      - name: Checkout original detached retained source carrier\n","          sparse-checkout: |\n"+checkoutNew+"      - name: Checkout original detached retained source carrier\n");
  const indent=raw=>{need(raw.endsWith("\n")&&!raw.includes("\r"),"complete LF Python source");return raw.slice(0,-1).split("\n").map(s=>"          "+s).join("\n")+"\n";};
  const begin="<<'MAIN4396_PREFLIGHT'\n",end="          MAIN4396_PREFLIGHT\n";
  replaceExact("complete embedded preflight",begin+indent(oldPreflight.raw)+end,begin+indent(successorPreflight.raw)+end);
  replaceExact("supervise and emit program path",donor.programs.workflow.path+" --mode ",W.programs.workflow.path+" --mode ",2);
  replaceExact("three actual input path arguments",'"$PWD/'+oldOuter.pin.path+'"','"$PWD/'+successor.pin.path+'"',3);
  replaceExact("preflight actual whole input SHA256 argument",'"'+oldOuter.pin.sha256+'" "$MAIN4396_COLD_SCOPE" ','"'+successor.pin.sha256+'" "$MAIN4396_COLD_SCOPE" ');
  replaceExact("supervise and emit actual whole input SHA256 arguments",'--input-sha256 "'+oldOuter.pin.sha256+'" --scope ','--input-sha256 "'+successor.pin.sha256+'" --scope ',2);
  replaceExact("display name","name: Exact main4396 observing SOURCE and two64-object cold builds\n","name: Exact shared-entry main4397 SOURCE and two64-object cold builds\n");
  replaceExact("current checkout step label","      - name: Checkout every fixed main4396 SOURCE and cold input\n","      - name: Checkout every fixed shared-entry main4397 SOURCE and cold input\n");
  const inverse=edits.slice().reverse().reduce((raw,e)=>{
    need(raw.split(e.after).length-1===e.occurrences,"inverse exact occurrence count "+e.label);
    return raw.split(e.after).join(e.before);
  },out);
  need(inverse===original.raw&&equal(H.identity(inverse),id(original.pin)),"complete ordered whole workflow inverse");
  const kept=[
    "concurrency:\n  group: hia-main64-final-source-two-cold-${{ github.ref }}-${{ github.sha }}\n  cancel-in-progress: false\n",
    "  main4396-source-cold:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 249\n",
    "          ref: fbacd3681ba12533e41ee1aba2cfc664490a526b\n",
    "          timeout --signal=TERM --kill-after=30s 12514s /usr/bin/python3.12 -I -S -B \\\n",
    "          retention-days: 30\n"
  ];
  for(const x of kept)need(out.split(x).length-1===original.raw.split(x).length-1,"unchanged protected workflow fragment");
  const oldSet=new Set(oldPaths),newSet=new Set(newPaths);
  return {workflow_raw:out,derivation:{
    schema:"heptatorch.shared-ua-actual-workflow.whole-derivation.v1",
    status:"COMPLETE_WORKFLOW_SOURCE_DERIVATION_PENDING_ACTUAL_EXECUTION",
    original_workflow:original.pin,original_input:oldOuter.pin,original_preflight:oldPreflight.pin,
    successor_input:successor.pin,successor_preflight:successorPreflight.pin,
    after_workflow:{path:WF_PATH,...H.identity(out)},edits,whole_inverse: H.identity(inverse),
    source_scope:W.build_scope,source_profile:W.profile,
    runtime_files:W.file_count,python_files:W.python_count,runtime_bytes:W.full_file_bytes,current_paths:newPaths.length,
    added_checkout_paths:newPaths.filter(p=>!oldSet.has(p)),removed_checkout_paths:oldPaths.filter(p=>!newSet.has(p)),
    complete_checkout_paths:newPaths,retained_files:68,retained_commit:W.retained_commit,retained_tree:W.retained_tree,
    emission_roles:536,priority_roles:209,required_success_roles:25,console_bytes:2<<20,
    budget:W.budget,job:W.job,
    preserved:["Original workflow job and run-attempt output names","Ref-and-SHA concurrency with no cancellation","All68 retained original files","Original16 process phases and time budgets","Ordered original534 evidence roles and207 priorities","All25 required success roles","Complete current whole input preflight before any project entry"],
    qualification:{actual_CPython:false,actual_HIA:false,actual_cold_build:false,numerical:false,default_profile_promoted:false}
  }};
}
