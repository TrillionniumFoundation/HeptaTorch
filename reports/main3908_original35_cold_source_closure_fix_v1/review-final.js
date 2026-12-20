async function reviewOriginal35ColdSourceClosure(input, readRaw, U, UTF8, Git, parseLossless) {
  const checks = [], reads = [];
  function need(ok, label) { if (!ok) throw Error("cold source closure: " + label); }
  function check(ok, label) { need(ok,label); checks.push({label,passed:true}); }
  function stable(value) {
    if (Array.isArray(value)) return "[" + value.map(stable).join(",") + "]";
    if (value && typeof value === "object") return "{" + Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+stable(value[k])).join(",") + "}";
    return JSON.stringify(value);
  }
  const equal = (a,b) => stable(a) === stable(b);
  const identity = raw => ({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
  const just = row => ({bytes:row.bytes,sha256:row.sha256});
  function parse(raw) { const parsed=parseLossless(raw); need(parsed && parsed.value, "complete duplicate-free JSON"); return parsed.value; }
  need(input.schema==="heptatorch.original35.cold-source-closure.fixed-input.v1","fixed input schema");
  need(input.fixed_failure_head==="b3dbba44f8cca20a1596b575043ac4f8ec9823b2","exact failed source head");
  const raw={};
  for(const [role,pin] of Object.entries(input.sources)){
    need(/^[a-z_]+$/.test(role)&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"source role and whole Git pin");
    const text=await readRaw(pin.blob_sha);
    need(typeof text==="string","entire SOURCE or already saved diagnostic text");
    check(equal(identity(text),{blob_sha:pin.blob_sha,...just(pin)}),"whole input "+role);
    raw[role]=text; reads.push({role,...pin});
  }
  const before=raw.workflow, after=raw.after_workflow, ledger=parse(raw.derivation);
  check(ledger.complete_before_source===before&&ledger.complete_after_source===after,"full workflow before/after retained");
  check(equal(ledger.complete_before,identity(before))&&equal(ledger.complete_after,identity(after)),"whole before/after identities");
  check(ledger.edits.length===2,"two exact workflow edits only");
  let current=before;
  for(const [i,row]of ledger.edits.entries()){
    check(equal(identity(current),row.complete_before),"edit "+i+" entire before identity");
    check(current.indexOf(row.before)===row.at&&current.lastIndexOf(row.before)===row.at,"edit "+i+" unique original span");
    current=current.slice(0,row.at)+row.after+current.slice(row.at+row.before.length);
    check(equal(identity(current),row.complete_after),"edit "+i+" entire after identity");
  }
  check(current===after,"complete forward reconstruction");
  let inverse=after,globalInverse=after;
  for(const [i,row]of [...ledger.edits].reverse().entries()){
    check(inverse.slice(row.at,row.at+row.after.length)===row.after,"inverse "+i+" complete exact span");
    inverse=inverse.slice(0,row.at)+row.before+inverse.slice(row.at+row.after.length);
    check(globalInverse.indexOf(row.after)>=0&&globalInverse.indexOf(row.after)===globalInverse.lastIndexOf(row.after),"inverse "+i+" globally unique span");
    globalInverse=globalInverse.replace(row.after,row.before);
  }
  check(inverse===before&&globalInverse===before,"both full inverses exactly original");
  const suffix=ledger.edits[1].before,insert=ledger.edits[1].after;
  const python=raw.closure;
  check(insert===suffix.slice(0,-"          PY\n".length)+python.split("\n").slice(0,-1).map(x=>"          "+x+"\n").join("")+"          PY\n","entire added Python body exact");
  check(python.endsWith("\n"),"complete added Python EOF");
  const sparse=(wf)=>{
    const blocks=[...wf.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)];
    need(blocks.length===4,"four original checkout input sets");
    return blocks.map(m=>m[1].trim().split("\n").map(x=>{
      const row=x.trim();need(/^\/[A-Za-z0-9_.\/-]+$/.test(row)&&!row.includes("..")&&!row.includes("//"),"only original anchored literal/directory sparse rules");
      return row.slice(1);
    }));
  };
  const oldSparse=sparse(before),newSparse=sparse(after);
  const missingName=".github/workflows/hia-linker-image16-object-stream-native.yml";
  check(equal(newSparse[0],[missingName,...oldSparse[0]]),"current sparse adds exactly original missing workflow");
  for(let i=1;i<4;i++)check(equal(oldSparse[i],newSparse[i]),"original checkout "+i+" full sparse text unchanged");
  function pinObject(wf){
    const start=wf.indexOf("          pins = ");
    need(start>=0&&wf.indexOf("          pins = ",start+1)<0,"one original510 pinned map");
    const end=wf.indexOf("\n          for name,pin in pins.items():",start);
    need(end>start,"complete510 map end");
    return wf.slice(start+"          pins = ".length,end);
  }
  check(pinObject(before)===pinObject(after),"original510 whole map bytes unchanged");
  const oldPins=parse(pinObject(before));
  const native=parse(raw.native_contract),catalog=parse(raw.public_catalog),stream=parse(raw.stream_contract);
  const manifest=parse(raw.source_manifest),parent=parse(raw.source_parent_inputs),execution=parse(raw.execution_contract);
  const profile=catalog.profiles.main3908;
  function countBytes(rows){return Object.values(rows).reduce((a,p)=>a+p.bytes,0);}
  const model={native,profile,stream,manifest,parent};
  function build(model,oldPins,patterns){
    const {native:n,profile:p,stream:s,manifest:m,parent:q}=model;
    need(n.schema==="heptatorch.main3884.call-forwarders.complete-native-build-contract.v1","native contract schema");
    need(Object.keys(oldPins).length===510&&countBytes(oldPins)===85787987,"unchanged510 exact count and bytes");
    need(n.functions===p.functions&&p.functions===3908&&n.units===p.units&&p.units===64&&n.cold_builds===2,"exact3908/64/two original builds");
    need(equal(n.candidate,p.source)&&equal(n.limits,p.limits),"complete same source and unchanged native limits");
    need(n.baseline_commit===p.baseline_commit&&n.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda","exact baseline reference");
    need(n.upstream_commit===p.upstream_commit&&n.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548","exact upstream reference");
    need(Object.keys(n.base_inputs).length===215&&Object.keys(n.local_inputs).length===18&&Object.keys(n.repository_inputs).length===284,"all three original input scopes");
    function add(out,rows){for(const [name,pin]of Object.entries(rows)){
      need(/^[A-Za-z0-9_.\/-]+$/.test(name)&&!name.startsWith("/")&&!name.includes("//")&&!name.split("/").some(x=>x==="."||x===".."),"canonical input name");
      need(equal(Object.keys(pin).sort(),["bytes","sha256"])&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete byte/SHA pin");
      if(Object.hasOwn(out,name))need(equal(out[name],pin),"duplicate source role exact identity");
      out[name]=pin;
    }}
    const current={};
    add(current,p.fixed_controller_inputs); add(current,n.repository_inputs);
    add(current,Object.fromEntries(Object.entries(n.local_inputs).map(([name,pin])=>[p.producer_namespace+"/"+name,pin])));
    add(current,{[p.contract]:oldPins[p.contract],[n.workflow_path]:oldPins[n.workflow_path]});
    need(Object.keys(current).length===304&&countBytes(current)===116786640,"all304 current cold sources");
    const extra={},combined={...oldPins};
    for(const [name,pin]of Object.entries(current)){
      if(Object.hasOwn(oldPins,name))need(equal(oldPins[name],pin),"old510/cold shared pin equality");
      else extra[name]=pin;
      combined[name]=pin;
    }
    need(Object.keys(extra).length===212&&countBytes(extra)===87359896,"all212 additional current cold inputs");
    need(Object.keys(combined).length===722&&countBytes(combined)===173147883,"all722 distinct current sources");
    need(countBytes(n.base_inputs)===77789692,"all215 baseline exact bytes");
    need(equal(s.baseline_inputs,n.base_inputs)&&Object.keys(s.current_inputs).length===12,"streamed215 same baseline and12 current");
    for(const [name,pin]of Object.entries(s.current_inputs))need(equal(current[name],pin),"streamed current subset");
    need(Object.hasOwn(current,s.workflow_path),"entire original streamed workflow included");
    need(m.complete_inputs===207&&Object.keys(m.inputs).length===207,"all207 source inputs");
    need(equal(m.source,n.candidate)&&m.source_units===64,"same full source/current64 units");
    for(const [name,pin]of Object.entries(m.inputs))need(equal(current[name],pin),"207 source identity subset");
    need(Object.keys(q.files).length===118,"all118 parent inputs");
    for(const [name,pin]of Object.entries(q.files))need(equal(current[name],pin)&&equal(m.inputs[name],pin),"118 parent identity subset");
    function covered(name,rows){return rows.some(x=>name===x||(x.endsWith("/")&&name.startsWith(x)));}
    const missingCurrent=Object.keys(combined).filter(x=>!covered(x,patterns[0]));
    const missingBaseline=Object.keys(n.base_inputs).filter(x=>!covered(x,patterns[1]));
    need(missingCurrent.length===0,"complete current sparse closure: "+missingCurrent.join(","));
    need(missingBaseline.length===0,"complete baseline sparse closure: "+missingBaseline.join(","));
    need(covered("docs/HIA_SELFHOST_CORE_SUPPORT.json",patterns[2]),"original upstream contract sparse closure");
    return {current,extra,combined,baseline:n.base_inputs,upstream:{"docs/HIA_SELFHOST_CORE_SUPPORT.json":s.upstream_contract}};
  }
  const built=build(model,oldPins,newSparse);
  for(const [name,pin]of Object.entries(built.current))check(equal(pin,oldPins[name]||built.extra[name]),"current cold input "+name);
  for(const [name,pin]of Object.entries(built.baseline))check(equal(pin,stream.baseline_inputs[name]),"baseline cold input "+name);
  for(const [name,pin]of Object.entries(manifest.inputs))check(equal(pin,built.current[name]),"original207 current pin "+name);
  for(const [name,pin]of Object.entries(parent.files))check(equal(pin,manifest.inputs[name]),"original118 parent pin "+name);
  const oldMissing=Object.keys(built.combined).filter(name=>!oldSparse[0].some(x=>name===x||(x.endsWith("/")&&name.startsWith(x))));
  check(equal(oldMissing,[missingName]),"only actual missing current sparse path independently reproduced");
  check(equal(just(identity(raw.missing_workflow)),native.repository_inputs[missingName]),"missing whole source already fixed in original native contract");
  check(equal(just(identity(raw.native_contract)),oldPins[profile.contract]),"native manifest already one of unchanged510");
  check(equal(just(identity(raw.public_catalog)),oldPins["tools/runtime_cli/current-profiles.json"]),"original profile catalog already one of unchanged510");
  const steps=wf=>[...wf.matchAll(/^      - name: ([^\n]+)$/gm)].map(m=>m[1]);
  check(steps(before).length===18&&equal(steps(before),steps(after)),"all18 original step names and order");
  function blocks(wf){return wf.split(/(?=^      - name: )/m);}
  const beforeBlocks=blocks(before),afterBlocks=blocks(after);
  check(beforeBlocks.length===afterBlocks.length,"same whole workflow step topology");
  for(let i=0;i<beforeBlocks.length;i++)if(i!==1&&i!==5)check(beforeBlocks[i]===afterBlocks[i],"entire unchanged workflow block "+i);
  const phaseOrder=["receipts","active-source","reference","cold","inputs","generator-source","generator-prepare","f64","original35","finalize"];
  const actualPhases=[...after.matchAll(/run\.py" --phase ([a-z0-9-]+) /g)].map(m=>m[1]);
  check(equal(actualPhases,phaseOrder),"receipts/fresh active402/actual native and numeric order unchanged");
  check(after.includes("    timeout-minutes: 360\n")&&after.includes('    runs-on: "ubuntu-24.04"\n'),"original workflow runner/time limit");
  check((before.match(/if: always\(\)/g)||[]).length===3&&(after.match(/if: always\(\)/g)||[]).length===3,"all three original always failure/custody/archive gates");
  check(equal(execution.original_groups,35)&&execution.original_comparisons===16365&&execution.separate_F64_view_comparisons===1124&&execution.separate_F64_view_sessions===1175,"same35/16365 and F64 1124/1175 obligations");
  check(execution.Generator_preparation_process_obligations===9&&execution.Generator_original_compile_obligations===11&&execution.Generator_original_process_obligations===71&&execution.Generator_original_comparison_obligations===131,"same Generator9/11/71/131");
  const nativeCommonClause='for root, name in ((base, "base_inputs"), (HERE, "local_inputs"), (ROOT, "repository_inputs")):';
  check(raw.native_common.includes(nativeCommonClause)&&raw.native_common.includes('inputs.read(HERE / "contract.json")'),"actual native binder three rooted full source maps");
  check(raw.stream_common.includes('("current", ROOT, cfg["current_inputs"])')&&raw.stream_common.includes('fixed(up_contract, cfg["upstream_contract"])'),"actual streamed nested source interfaces");
  check(raw.execution_run.includes('public = args.repository / "tools/runtime_cli/current.py"')&&raw.execution_run.includes('"--profile", "main3908"'),"actual cold uses original public3908 launcher");
  check(raw.public_cli.includes('for name, expected in plan.profile["fixed_controller_inputs"].items():')&&raw.public_cli.includes('contract["limits"] == plan.profile["limits"]'),"original public profile full input and limits admission remains");
  const inherited=[
    'assert len(pins) == 510 and sum(row["bytes"] for row in pins.values()) == 85787987',
    'if name in pins:\n        assert pins[name] == pin',
    'cold_read(baseline, name, pin)',
    'with path.open("rb") as handle:',
    'physical(os.fstat(handle.fileno())) == physical(before)',
    'physical(path.lstat()) == physical(before) and len(raw) == before.st_size',
    'set(pin) == {"bytes", "sha256"}',
    'assert current_cold.get(name) == pin',
    'assert source_inputs["inputs"].get(name) == current_cold.get(name) == pin',
    'cold_read(root.parent / "hepta", "docs/HIA_SELFHOST_CORE_SUPPORT.json", stream["upstream_contract"])'
  ];
  for(const line of inherited)check(python.includes(line),"future CPython added exact predicate "+line.split("\n")[0]);
  check(!/(?:^|\n)(?:import subprocess|from subprocess|import torch|exec\(|eval\(|.*subprocess\.)/.test(python),"added source checker contains no process/native/archive evaluation");
  const stderr=raw.stderr,intent=parse(raw.intent),run=parse(raw.native_run),receipt=parse(raw.cold_receipt);
  check((stderr.match(/Traceback \(most recent call last\):/g)||[]).length===2,"both original complete tracebacks preserved");
  check((stderr.match(/FileNotFoundError: \[Errno 2\]/g)||[]).length===2&&stderr.includes("/current35/"+missingName),"actual earliest missing whole source path");
  check(stderr.includes('common.py", line 136, in bind_inputs')&&stderr.includes('common.py", line 50, in read'),"exact actual original lstat and bind source coordinates");
  check(equal(run.failed_phases,["source","custody"])&&run.phases.length===2&&run.phases.every(x=>x.status==="FAIL"&&x.process_receipt===null),"actual source and custody failed before inner process receipt");
  check(run.runtime_qualified===false&&run.Torch_executed===false&&run.application_executed===false,"original actual no native/numerical qualification remains");
  check(intent.workflow_context.GITHUB_SHA===input.fixed_failure_head&&intent.workflow_context.GITHUB_RUN_ID==="50626739859","original failed head/run identity retained");
  check(receipt.status==="PASS_COMPLETE28_ORIGINAL_DIAGNOSTIC_BYTES_ONLY"&&receipt.files.length===28&&Array.isArray(receipt.checks)&&receipt.checks.length===528&&receipt.original_failure==="failure","saved original28 byte reception is not a native PASS");
  const controls=[];
  function refusal(name,change){
    const next={model:JSON.parse(JSON.stringify(model)),pins:JSON.parse(JSON.stringify(oldPins)),patterns:JSON.parse(JSON.stringify(newSparse))};
    let outcome=null;try{change(next);build(next.model,next.pins,next.patterns);}catch(error){outcome={name:error.name,message:error.message};}
    check(outcome!==null,"NON_NATIVE refusal "+name);controls.push({scope:"NON_NATIVE metadata-only closure model",name,rejected:true,complete_error:outcome});
  }
  refusal("original missing sparse path",v=>{v.patterns[0]=oldSparse[0];});
  refusal("conflicting duplicate full source identity",v=>{const k=Object.keys(v.model.profile.fixed_controller_inputs)[0];v.model.profile.fixed_controller_inputs[k].bytes++;});
  refusal("missing baseline input",v=>{delete v.model.native.base_inputs[Object.keys(v.model.native.base_inputs)[0]];});
  refusal("missing local source input",v=>{delete v.model.native.local_inputs[Object.keys(v.model.native.local_inputs)[0]];});
  refusal("missing repository source input",v=>{delete v.model.native.repository_inputs[missingName];});
  refusal("changed original510 source identity",v=>{v.pins[profile.contract].sha256="0".repeat(64);});
  refusal("mismatched207 dependency",v=>{const k=Object.keys(v.model.manifest.inputs)[0];v.model.manifest.inputs[k].sha256="1".repeat(64);});
  refusal("mismatched118 parent dependency",v=>{const k=Object.keys(v.model.parent.files)[0];v.model.parent.files[k].sha256="2".repeat(64);});
  refusal("mismatched streamed baseline",v=>{const k=Object.keys(v.model.stream.baseline_inputs)[0];v.model.stream.baseline_inputs[k].bytes++;});
  refusal("baseline workflow checkout omitted",v=>{v.patterns[1]=v.patterns[1].filter(x=>x!==".github/workflows/");});
  refusal("upstream documentation checkout omitted",v=>{v.patterns[2]=v.patterns[2].filter(x=>x!=="docs/");});
  const summary={
    original_execution_inputs:510,original_execution_input_bytes:85787987,
    complete_native_current:304,complete_native_current_bytes:116786640,
    additional_current_sources:212,additional_current_source_bytes:87359896,
    current_union:722,current_union_bytes:173147883,
    complete_baseline:215,complete_baseline_bytes:77789692,complete_upstream_contract:1,
    original207_source_subset:207,original118_parent_subset:118,streamed_current_subset:12,
    production_paths_changed:1,whole_workflow_edits:2,steps:18,
    actual_old_run_status:"INCOMPLETE_OR_FAILED",new_actual_status:null
  };
  return {schema:"heptatorch.original35.cold-source-closure.source-review.v1",
    status:"PASS_COMPLETE_SPARSE_AND_DECLARED_SOURCE_CLOSURE_ONLY",
    summary,complete_inputs:reads,complete_checks:checks,checks:checks.length,
    complete_declared_current_native_inputs:built.current,
    complete_additional_current_inputs:built.extra,complete_declared_baseline_inputs:built.baseline,
    complete_upstream_contract_inputs:built.upstream,complete_non_native_controls:controls,
    complete_original_missing_sparse_paths:oldMissing,
    original_failure: {stderr:input.sources.stderr,intent:input.sources.intent,native_run:input.sources.native_run,complete_saved_receipt:input.sources.cold_receipt},
    boundaries:{CPython_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,
      old_job_log_API_called:false,new_actual_source_or_native_run_started:false,refs_written:false,
      additional212_payloads_read_by_this_source_review:false,original510_or402_gate_weakened:false,
      old_failure_reclassified:false,new_numeric_or_ELF_or_stack_qualification:false}};
}
