return function verifyReferenceOnly(input) {
  const need=(value,message)=>{if(!value)throw new Error(message);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const u=new Function(input.hash_utility)();
  const pin=(value)=>u.pin(value);
  function check(row,name) {
    const actual=pin(row.text);
    for(const key of ["bytes","sha256","git_blob_sha1"]) need(actual[key]===row[key],"whole pin "+name+" "+key);
    return actual;
  }
  function transforms(before,after,edits,label) {
    let value=before;
    for(const edit of edits) {
      need(edit.count===1&&value.split(edit.before).length===2,label+" unique forward");
      value=value.replace(edit.before,edit.after);
    }
    need(value===after,label+" whole forward");
    for(const edit of [...edits].reverse()) {
      need(value.split(edit.after).length===2,label+" unique inverse");
      value=value.replace(edit.after,edit.before);
    }
    need(value===before,label+" whole inverse");
  }
  function stages(text) {
    return text.split(/(?=^      - name: )/m).slice(1).map(body=>({
      name:body.match(/^      - name: ([^\n]+)/)[1],body
    }));
  }
  function pick(rows,name) {
    const selected=rows.filter(row=>row.name===name);
    need(selected.length===1,"unique stage "+name);
    return selected[0].body;
  }
  function run(body) {
    const marker="        run: |\n",at=body.indexOf(marker);
    need(at>=0,"actual captured run block");
    return body.slice(at+marker.length);
  }
  function paths(text) {
    const start=text.indexOf("    paths:\n"),end=text.indexOf("  workflow_dispatch:",start);
    need(start>=0&&end>start,"exact push path section");
    return text.slice(start,end).split("\n").filter(line=>line.startsWith("      - ")).map(line=>{
      let value=line.slice(8);
      if(value.startsWith("'")&&value.endsWith("'"))value=value.slice(1,-1);
      return value;
    });
  }
  function glob(pattern,value) {
    let source="^";
    for(let i=0;i<pattern.length;i++) {
      const c=pattern[i];
      if(c==="*"&&pattern[i+1]==="*"){source+=".*";i++;}
      else if(c==="*")source+="[^/]*";
      else if(c==="?")source+="[^/]";
      else source+=([".","+","^","$","(",")","[","]","{","}","|","\\"].includes(c)?"\\":"")+c;
    }
    return new RegExp(source+"$").test(value);
  }
  function triggered(patterns,path) {
    let matches=false;
    for(const pattern of patterns) {
      const negative=pattern.startsWith("!");
      if(glob(negative?pattern.slice(1):pattern,path))matches=!negative;
    }
    return matches;
  }
  need(input.publication_parent==="a1ba853b25dfb236e0d66d42390a4126b749d476","actual complete publication179 parent");
  need(input.actual_branch==="codex/hia-native-20261210-closure","actual publish route");
  need(Object.keys(input.files).length===6,"six new files only");
  const currentPins={};
  for(const [name,row]of Object.entries(input.files)) {
    need(row.mode==="100644","ordinary published source mode");
    currentPins[name]=check(row,name);
  }
  need(Object.keys(input.original_nine).length===9,"all original nine bodies");
  const oldPins={};
  for(const [name,row]of Object.entries(input.original_nine))oldPins[name]=check(row,name);
  for(const [name,row]of Object.entries(input.original_dependencies))check(row,name);
  check(input.parent_workflow,"published2044 workflow");
  check(input.parent2026_workflow,"published2026 workflow");
  check(input.initial_workflow,"preserved initial original4 workflow");
  const workflow=input.files[".github/workflows/typed-autograd217-reference.yml"].text;
  transforms(input.parent_workflow.text,input.initial_workflow.text,input.parent_to_initial,"2044 to reference4");
  transforms(input.initial_workflow.text,workflow,input.initial_to_final,"add independent12");
  const collector=input.files["tools/ci/typed_autograd217_reference_v1/collect.py"].text;
  transforms(input.original_nine["collect.py"].text,collector,input.collector_edits,"separate collector");
  const runStart=(text)=>text.indexOf("    def run(label, arguments):");
  const verifyStart=(text)=>text.indexOf("    def verify(label):");
  const tryStart=(text)=>text.indexOf("    try:\n");
  const oldCollector=input.original_nine["collect.py"].text;
  const originalRun=oldCollector.slice(runStart(oldCollector),verifyStart(oldCollector));
  const originalVerify=oldCollector.slice(verifyStart(oldCollector),tryStart(oldCollector));
  need(collector.slice(runStart(collector),verifyStart(collector))===originalRun,"whole original900s process helper");
  need(collector.slice(verifyStart(collector),tryStart(collector))===originalVerify,"whole original12567 verifier helper");
  need(originalRun.includes("process.execute(command, destination, 900, cwd=repository)"),"unchanged child budget");
  need(collector.includes('with (prefix / "strict-oracle.lock").open("r+b") as lock:')
       &&collector.includes("fcntl.flock(lock, fcntl.LOCK_EX)"),"same existing private lock");
  need(collector.includes('before = verify("installation-before")')&&collector.includes('after = verify("installation-after")')
       &&collector.includes('support.need(before == after, "complete private installation unchanged")'),"complete before/after custody");
  const workerPins=JSON.parse(collector.slice(collector.indexOf("WORKER_PINS = ")+14,collector.indexOf("\nFIELDS =")));
  need(Object.keys(workerPins).length===3,"three worker inputs");
  for(const[name,wanted]of Object.entries(workerPins)){
    const row=input.files["tools/ci/typed_autograd217_reference_v1/"+name];
    need(row&&same(wanted,[row.bytes,row.sha256]),"collector exact worker pin "+name);
  }
  const newStages=stages(workflow),parentStages=stages(input.parent_workflow.text);
  need(newStages.length===11,"eleven reference-only steps");
  const namespace=(text)=>text.replaceAll("combined2044-ci","typed-autograd217-reference-ci");
  need(pick(newStages,"Check out the exact candidate")===pick(parentStages,"Check out the exact candidate"),"fixed checkout unchanged");
  for(const name of ["Check captured runtime discovery and process isolation","Install fixed official Torch and copy a complete independent interpreter","Collect the original four typed AD cases under independent private custody"])
    need(run(pick(newStages,name))===namespace(run(pick(parentStages,name))),"whole original run body "+name);
  need(workflow.includes("shell: python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}")
       &&workflow.includes("    timeout-minutes: 180\n")
       &&workflow.includes("    branches: ["+input.actual_branch+"]\n"),"capture, wall ceiling and actual branch preserved");
  const uses=[...workflow.matchAll(/^        uses: (.+)$/gm)].map(row=>row[1]);
  need(same(uses,["actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
    "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
    "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"]),"all fixed actions");
  const astRun=run(pick(newStages,"Parse and pin all reference sources without imports"));
  const astExpected=JSON.parse(astRun.match(/^          expected = (.+)$/m)[1]);
  const required={};
  for(const[name,row]of Object.entries(input.original_nine))required["tools/current_runtime/typed_autograd217_v1/reference217-v1/"+name]=[row.bytes,row.sha256];
  for(const[name,row]of Object.entries(input.files))if(!name.endsWith(".yml"))required[name]=[row.bytes,row.sha256];
  need(same(Object.keys(astExpected).sort(),Object.keys(required).sort())&&Object.keys(required).length===14,"all14 preexecution source inputs");
  for(const[name,wanted]of Object.entries(required))need(same(astExpected[name],wanted),"full14 input pin "+name);
  need(astRun.includes("ast.parse(raw, filename=name)")&&astRun.includes("len(seen) == 14 and python_count == 12"),"actual CI AST required, not claimed here");
  const stepNames=newStages.map(row=>row.name);
  need(stepNames.indexOf("Capture the separate12 layout boundary observations under the same private custody")
       <stepNames.indexOf("Report every original case and its exact observed Versions"),"probe retained even when original four capture contains errors");
  need(pick(newStages,"Report every original case and its exact observed Versions")
       .includes("if: "+ "$"+"{{ !cancelled() && steps.original_reference.outcome == 'success' }}"),"fourcase summary still runs after probe failure");
  const executedCommands=workflow.split("\n").map(line=>line.trim()).filter(line=>/^(python3\.12|"\$oracle_python") /.test(line));
  need(executedCommands.every(line=>!/(qualify\.py|compare-reference\.py|build\.py|generate217\.py|compose2044\.py|heptatorch --|stack-module-compiler|generator-session-linker)/.test(line)),"no candidate build/native/comparison entry");
  const archive=pick(newStages,"Preserve all original reference and failure records");
  const archiveIncludes=[...archive.matchAll(/--include ([^ \n\\]+)/g)].map(row=>row[1]);
  for(const path of [
    "runner-temp/typed-autograd217-reference-ci","runner-temp/combined-ci/stage-processes",
    "workspace/tools/ci/typed_autograd217_reference_summary.py",
    "workspace/tools/ci/typed_autograd217_reference_v1",
    "workspace/tools/current_runtime/typed_autograd217_v1/reference217-v1",
    "workspace/tools/strict_private_reference_v1",
    "workspace/tests/current_runtime_process.py","workspace/tests/pinned_reference_custody.py",
    "workspace/tests/rankn_float_copysign_v1/reference_environment.py","workspace/compatibility"])
    need(archiveIncludes.includes(path),"complete archive subtree "+path);
  need(archive.includes("if: always()")&&archive.includes("shell: bash"),"archive every record without capturing an active archive into itself");
  const finalStage=pick(newStages,"Require a finalized artifact ID and digest");
  for(const required of ['if: always()','"$PRIMARY_ARTIFACT_ID" =~ ^[1-9][0-9]*$','"$PRIMARY_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$',
     '"$RETRY_ARTIFACT_ID" =~ ^[1-9][0-9]*$','"$RETRY_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$',"exit 1"])
    need(finalStage.includes(required),"finalized artifact identity predicate "+required);
  need(workflow.split("continue-on-error: true").length===3,"only two artifact uploads may continue on error");
  const route=paths(workflow),old2044=paths(input.parent_workflow.text),old2026=paths(input.parent2026_workflow.text);
  need(route.includes("tools/strict_private_reference_v1/private-site-packages.pth"),"prepare data dependency route");
  const routes={};
  for(const path of Object.keys(input.files)){
    routes[path]={new_reference:triggered(route,path),old2044:triggered(old2044,path),old2026:triggered(old2026,path)};
    need(routes[path].new_reference&&!routes[path].old2044&&!routes[path].old2026,"new-only publication route "+path);
  }
  const summary=input.files["tools/ci/typed_autograd217_reference_summary.py"].text;
  for(const text of ['actual, proof = reader.read_all(reference, repository, inputs)',
    'need(len(actual) == 4 and proof["counts"]["cases"] == 4',
    'versions={role: snapshot["version"]','original_exception=row.get("error")',
    'error_snapshots=row.get("error_snapshots")','return 0 if errors == 0 else 1',
    'ledger = inputs.recheck()'])
    need(summary.includes(text),"direct original4 data path "+text);
  need(!summary.includes("subprocess")&&!summary.includes("import torch")&&!/(import\s+native_records|module\([^\n]*native_records)/.test(summary),
       "summary executes no candidate or Torch");
  const boundary=input.files["tools/ci/typed_autograd217_reference_v1/boundary-observer.py"].text;
  const worker=input.files["tools/ci/typed_autograd217_reference_v1/layout-boundary-probe.py"].text;
  const plan=JSON.parse(input.files["tools/ci/typed_autograd217_reference_v1/fixed-layout-boundary-plan.json"].text);
  const originalPlan=JSON.parse(input.original_nine["fixed-four-plan.json"].text);
  need(plan.declared_cases===12&&plan.cases.length===12&&originalPlan.declared_cases===4,"separate12 and original4 denominators");
  need(plan.expected_versions===null&&plan.expected_detach_or_clone_branches===null
       &&plan.expected_numeric_or_layout_results===null,"no manufactured result or internal branch");
  const wanted=[];for(const dtype of [5,6])for(const layout of ["canonical","zero-singleton","positive-singleton"])for(const view_kind of ["nonempty","empty"])wanted.push({dtype,layout,view_kind});
  need(plan.cases.every((row,index)=>row.case_id===index&&row.dtype===wanted[index].dtype&&row.layout===wanted[index].layout&&row.view_kind===wanted[index].view_kind),"complete frozen12 crossproduct");
  need(same(plan.original_four_plan,pin(input.original_nine["fixed-four-plan.json"].text)),"whole original4 recipe bound unchanged");
  const fields=["shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"];
  need(same(plan.snapshot_fields,fields),"same complete17 snapshot fields");
  for(const text of ["original.images(live)","original.relations(live)","original.make_tensor(torch",
    "values['view'].backward(values['seed'])","values['base'].grad = None",
    "result.update(status='error', error=exception_record(error))","'after-error'",
    "final_weak_liveness"])
    need(boundary.includes(text),"real unchanged observation path "+text);
  need(worker.includes("CAPTURE_COMPLETE_LAYOUT_BOUNDARY12")
       &&worker.includes("source_inventory=before, reused_source_inventory=reused_before")
       &&worker.includes("all_original_exceptions_preserved=True"),"worker actual report interface");
  for(const text of ['reference["source_inventory"] == {name: staged[name] for name in WORKER_PINS}',
    'reference["reused_source_inventory"]','len(lines) == len(observer["rows"]) == len(specs) == 12',
    'row["status"] in ("captured", "error")','set(snap) == set(FIELDS) and len(snap) == 17',
    'counts == reference["counts"]','print(line.decode("utf-8"), end="", flush=True)'])
    need(collector.includes(text),"complete12 raw record admission "+text);
  const checkpoints=originalPlan.cases.reduce((sum,row)=>sum+row.common_checkpoints.length,0);
  const snapshots=originalPlan.cases.reduce((sum,row)=>sum+row.common_checkpoints.reduce((sub,label)=>sub+Object.keys(row.expected_snapshot_roles[label]).length,0),0);
  need(checkpoints===98&&snapshots===466,"original planned4 comparison scope unchanged");
  return {schema:"heptatorch.typed-autograd217.reference-only-static-result.v1",
    status:"PASS_COMPLETE_SOURCE_AND_INVERSE_STATIC_ONLY",publication_parent:input.publication_parent,
    actual_branch:input.actual_branch,files:currentPins,source_count:6,
    source_bytes:Object.values(currentPins).reduce((sum,row)=>sum+row.bytes,0),
    original_nine:oldPins,original_dependency_count:Object.keys(input.original_dependencies).length,
    workflow_steps:11,workflow_whole_edits:input.parent_to_initial.length+input.initial_to_final.length,
    collector_whole_edits:input.collector_edits.length,
    original_helpers:{run:pin(originalRun),verify:pin(originalVerify)},
    per_child_timeout_seconds:900,each_collector_child_count:4,
    original_four_planned:{cases:4,checkpoints,snapshots,fields:17*snapshots},
    separate_probe_cases:12,probe_actual_values:null,reference_AST_required_before_execution:{files:14,Python:12,JSON:2},
    routes,archiveIncludes,fixed_actions:uses,executed_step_commands:executedCommands,
    same_private_prefix_and_lock:true,complete12567_before_after_per_collector:true,
    actual_Version_or_geometry_normalized:false,all_case_errors_retained:true,
    new_python_AST_executed:false,new_Torch_executed:false,new_native_executed:false,
    CI_executed:false,ref_written:false};
};