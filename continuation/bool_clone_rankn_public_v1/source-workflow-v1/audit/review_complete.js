function reviewPublicCloneSource(H, F, inputPin, inputRaw) {
  let count=0;const facts=[];
  const need=(value,name)=>{if(!value)throw new Error(name);count++;facts.push(name);};
  const same=(a,b)=>a===b||(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k])));
  const identity=(pin,raw,label)=>need(typeof raw==="string"&&same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),label);
  identity(inputPin,inputRaw,"whole fixed review input");
  const I=JSON.parse(inputRaw);
  need(I.schema==="heptatorch.bool-clone-public.workflow-review-input.v1","review input schema");
  const raw=pin=>{const value=F[pin.blob_sha];identity(pin,value,"whole "+pin.path);return value;};
  const read={};for(const pin of I.whole_read_inputs){need(!read[pin.path],"unique whole path "+pin.path);read[pin.path]=raw(pin);}
  const Wraw=raw(I.workflow_input),W=JSON.parse(Wraw);
  const Rraw=raw(I.source_ready),R=JSON.parse(Rraw);
  const sourceInputRaw=read[R.executable.input.path],S=JSON.parse(sourceInputRaw);
  const builder=Function("return ("+raw(I.generator)+")")();
  const made=builder(H,{source_ready_pin:I.source_ready,source_ready_raw:Rraw,
    source_input_raw:sourceInputRaw,emitter_parent_pin:I.emitter_parent,
    emitter_parent_raw:raw(I.emitter_parent),emitter_helper_raw:read[W.programs.original_emitter.path],
    verifier_raw:read[W.programs.verify.path],workflow_template_raw:raw(I.workflow_template)});
  for(const pin of I.operational_outputs){need(made.files[pin.path]===raw(pin),"complete reproduced operational file "+pin.path);}
  need(same(made.input,W),"complete workflow JSON regenerated");
  need(W.file_count===27&&W.files.length===27&&W.python_count===21,"27 whole files21 Python");
  need(W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0),"whole declared byte sum");
  need(same(W.files.map(p=>p.path),W.files.map(p=>p.path).slice().sort()),"Python-lexical full source order");
  need(same(W.core_payloads,R.publication.files)&&W.core_payloads.length===23,"all original23 payloads");
  const pins=Object.fromEntries(W.files.map(p=>[p.path,p]));
  for(const pin of W.files){identity(pin,read[pin.path],"fixed runtime "+pin.path);need(Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256","plain four-field runtime pin "+pin.path);}
  const runtime=[...Object.values(S.programs),...Object.values(S.original_client14),S.source_basis,S.delta,S.candidate,S.required_hia_function].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(runtime.length===21&&new Set(runtime.map(p=>p.path)).size===21&&same(runtime,W.source.complete_runtime_inputs),"exact actual original21 runtime input list");
  for(const pin of runtime)need(same(pins[pin.path],pin),"original runtime identity "+pin.path);
  need(same(S.programs.apply,W.programs.apply)&&W.programs.apply.blob_sha==="4d27731682976fe472d8b5783d17c5dabfab3134","unchanged source algorithm entry");
  need(W.source.input.blob_sha==="238ddd2e0457d8c270bdd85664ff458ccad58e24","unchanged source algorithm input");
  need(read[S.programs.controls.path]===F[S.programs.controls.blob_sha]&&S.programs.controls.blob_sha==="22e830a422daf88e63099fd7f338cf498304e632","unchanged502/7 SOURCE program");
  const D=JSON.parse(read[S.delta.path]),before=read[S.original_client14["heptatorch/_tensor.py"].path],after=read[S.candidate.path];
  need(before.split(D.before_method).length===2&&after.split(D.after_method).length===2,"whole original and candidate clone methods");
  need(before.replace(D.before_method,D.after_method)===after&&after.replace(D.after_method,D.before_method)===before,"unchanged exact original public clone derivation");
  for(const [name,pin]of Object.entries(S.original_client14))need(same(H.identity(read[pin.path]),D.before[name])&&same(H.identity(name==="heptatorch/_tensor.py"?after:read[pin.path]),D.after[name]),"full before/after client "+name);
  need(same(W.console.roles.map(x=>x[0]),Array.from(new Set(W.console.roles.map(x=>x[0]))))&&W.console.roles.length===31,"31 unique console roles");
  need(new Set(W.console.roles.map(x=>x[1])).size===31&&W.console.one_shared_budget_bytes===2097152,"31 unique paths one2MiB pool");
  for(const name of Object.keys(D.after))need(W.console.roles.some(r=>r[1]==="source/client14/"+name),"whole emitted client role "+name);
  for(const name of ["source/REPORT.json","source/FAILURE.json","source.stdout","source.stderr","source.exit","preflight.json","preflight-failure.json","readback.json","readback-failure.json","workflow.exit","emitter-source-controls/report.json"])
    need(W.console.roles.some(r=>r[1]===name),"complete primary or failure role "+name);
  const workflow=raw(I.workflow),template=W.workflow.complete_template;
  need(template.split("@WORKFLOW_INPUT_SHA256@").length===5&&template.replaceAll("@WORKFLOW_INPUT_SHA256@",I.workflow_input.sha256)===workflow,"all four workflow SHA sites and whole template");
  const sparseBlock=workflow.match(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/); need(!!sparseBlock,"one exact sparse block"); const sparse=Array.from(sparseBlock[1].matchAll(/^            \/(.+)$/gm),m=>m[1]);
  need(same(sparse,W.workflow.exact_checkout_paths)&&sparse.length===29&&new Set(sparse).size===29,"exact29 sparse paths");
  need(same(sparse,[...W.files.map(p=>p.path),I.workflow_input.path,I.workflow.path].sort()),"source plus W and exact current workflow closure");
  need((workflow.match(/^      - name:/gm)||[]).length===5,"five complete workflow steps");
  for(const word of ["runs-on: ubuntu-24.04-arm","timeout-minutes: 20","timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -S -B","permissions:\n  contents: read","cancel-in-progress: false","include-hidden-files: true","retention-days: 30"])
    need(workflow.includes(word),"actual workflow contract "+word);
  need(!workflow.includes("schedule:")&&!workflow.includes("contents: write")&&!workflow.includes("actions: write"),"no scheduled task or write permission");
  need(workflow.includes("exit \"$workflow_code\"")&&workflow.includes("if test \"$source_code\" -eq 0; then")&&workflow.includes("always() && steps.scope.outcome == 'success'"),"original exit retained and always whole artifact");
  const verify=read[W.programs.verify.path],emit=read[W.programs.emit.path],helper=read[W.programs.original_emitter.path];
  for(const needle of ['context["GITHUB_JOB"] == "bool-clone-public-source"','context["GITHUB_WORKFLOW_SHA"] == context["GITHUB_SHA"]','whole(root / ".git/HEAD")','workflow_raw == expected','compile(raw, str(root / pin["path"]), "exec"','same(before["complete_source_files"], facts)','whole(scope / "source.stdout")','summary = json.loads(stdout)','inventory(source) == sorted(["REPORT.json"]','changed == expected_changed == C["changed_shared_observations"]','same(report["complete_input_files"]','row["actual_call_exercised"] is True'])
    need(verify.includes(needle),"complete actual verifier binding "+needle);
  need(H.identity(helper).blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","original bounded helper bytes unchanged");
  for(const needle of ["E.controls(scope)","len(roles) == 31","E.emit_complete_or_index(scope, tuple(roles), captured)",'E.save(scope / "complete-framed-console.txt", complete)','E.read_complete(scope / "complete-framed-console.txt")[0] == complete','sys.stdout.buffer.write(complete)'])
    need(emit.includes(needle),"original complete emitter behavior "+needle);
  need(made.emitter_derivation.literal_groups.length===4&&made.emitter_derivation.complete_inverse_equal,"four complete emitter literal edits");
  return {schema:"heptatorch.bool-clone-public.workflow-construction-review.v1",
    status:"PASS_COMPLETE_HOSTED_CONSTRUCTION_REPLAY_ONLY",checks:count,complete_check_labels:facts,
    complete_immutable_inputs:I.whole_read_inputs,whole_input_files:I.whole_read_inputs.length,
    whole_input_bytes:I.whole_read_inputs.reduce((n,p)=>n+p.bytes,0),
    all_five_operational_files_regenerated:true,emitter_complete_derivation:made.emitter_derivation,
    exact_checkout_paths:sparse,runtime_files:27,compiled_Python_expected:21,source_runtime_inputs:21,
    original_payloads:23,source_observations_expected:502,source_mutations_expected:7,console_roles:31,
    one_shared_console_bytes:2097152,original_timeout_seconds:600,kill_grace_seconds:30,job_minutes:20,
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
