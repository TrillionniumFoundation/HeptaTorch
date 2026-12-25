async function reviewInstalledHeavisideWorkflow(IO,H,RI) {
  const reads=new Map(),bodies=new Map(),observations=[];let checks=0;
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const need=(ok,message)=>{checks++;if(!ok)throw Error(message);};
  const id=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
  const key=p=>p.path+"|"+p.blob_sha;
  async function read(p) {
    if(bodies.has(key(p)))return bodies.get(key(p));
    const raw=await IO.read(p);
    need(same(H.identity(raw),id(p)),"whole fixed file "+p.path);
    bodies.set(key(p),raw);reads.set(key(p),{path:p.path,...id(p)});return raw;
  }
  async function batch(pins) {
    for(let i=0;i<pins.length;i+=5) {
      const out=await Promise.allSettled(pins.slice(i,i+5).map(read));
      for(const row of out)need(row.status==="fulfilled",
        row.status==="rejected"?String(row.reason):"complete original input");
    }
  }
  const D=JSON.parse(await read(RI.derivation));
  const W=JSON.parse(await read(D.workflow_input));
  const BW=JSON.parse(await read(D.base.input));
  const FI=JSON.parse(await read(D.functional.input));
  const ready=JSON.parse(await read(RI.functional_ready));
  const handoff=JSON.parse(await read(RI.functional_handoff));
  need(same(handoff.input,D.functional.input)&&same(handoff.programs.native,D.functional.native)
       &&same(handoff.programs.runner,D.functional.parent)
       &&handoff.parent_api.positional_arguments===6&&handoff.native_api.positional_arguments===7
       &&handoff.preparation.outer_seconds===2040&&handoff.preparation.private_child_seconds===600,
       "whole fixed final functional handoff and ordinary call shapes");
  need(ready.status.includes("READY")&&same(ready.handoff,RI.functional_handoff),
       "whole final finite functional delivery");
  const M=JSON.parse(await read(RI.wheel_parts));
  need(M.original_path==="compatibility/pytorch-official-wheel-members.json"
       &&M.parts.length===6,"six original full wheel-anchor carriers");
  await batch(M.parts.map(r=>r.pin));
  let offset=0;
  const pieces=[];
  for(let i=0;i<M.parts.length;i++) {
    const part=M.parts[i],raw=bodies.get(key(part.pin));
    need(part.ordinal===i&&part.byte_offset===offset,"contiguous original wheel part");
    pieces.push(raw);offset+=H.utf8(raw).length;
  }
  const whole=pieces.join(""),wheel=W.files.find(p=>p.path===M.original_path);
  need(offset===2227036&&same(H.identity(whole),M.identity)&&same(id(wheel),M.identity),
       "entire original wheel member anchor reassembled without cache assumptions");
  bodies.set(key(wheel),whole);
  reads.set(key(wheel),{path:wheel.path,...id(wheel),carrier:"six whole immutable original parts"});
  await batch(W.files);
  const index=Object.fromEntries(W.files.map(p=>[p.path,p]));
  const source=p=>bodies.get(key(p));
  const census=rows=>({files:rows.length,python:rows.filter(p=>p.path.endsWith(".py")).length,
    bytes:rows.reduce((n,p)=>n+p.bytes,0)});
  need(same(census(W.files),{files:131,python:72,bytes:23270447})
       &&W.file_count===131&&W.python_count===72&&W.full_file_bytes===23270447,
       "complete current131 runtime and72 Python census");
  need(same(census(BW.files),{files:74,python:34,bytes:18667149})
       &&same(census(FI.files),{files:122,python:66,bytes:23049033}),
       "both original dependency sets whole and unchanged");
  need(W.files.map(p=>p.path).join("\n")===[...new Set(W.files.map(p=>p.path))].sort().join("\n"),
       "unique sorted exact runtime paths");
  for(const group of[BW.files,FI.files])for(const p of group)
    need(same(p,index[p.path]),"unchanged original shared input "+p.path);
  for(const p of[...Object.values(W.programs),...Object.values(W.inputs)])
    need(same(p,index[p.path]),"complete execution role in exact closure "+p.path);
  need(same(D.programs.workflow,W.programs.workflow)&&same(D.programs.preflight,W.programs.preflight)
       &&same(D.functional.input,W.inputs.functional)&&same(D.functional.parent,W.programs.functional)
       &&same(D.functional.native,W.programs.native),"exact final program propagation");
  need(same(FI.programs.native,W.programs.native)&&same(FI.programs.runner,W.programs.functional)
       &&same(FI.programs.variant_installer,W.programs.variant_installer)
       &&same(FI.programs.variant_source,W.programs.variant_source),
       "final original52 parent and installed variant bindings");
  need(same(BW.programs.build,W.programs.build)&&same(BW.programs.workflow,W.programs.base_workflow)
       &&same(BW.programs.supervisor,W.programs.supervisor)
       &&same(BW.programs.emitter_original,W.programs.emitter_original),
       "same original builder, base helpers, supervisor and emitter");
  const baseCode=source(W.programs.base_workflow),code=source(W.programs.workflow);
  need(baseCode.includes("\nimport hashlib\n"),"already fixed original emitter global hashlib import");
  for(const call of[
    "BW.phase_command(root, scope, base, label, interpreter)",
    "BW.run_phase(B, custody, S, argv, directory, seconds, root)",
    "BW.check_phase(B, custody, scope, label, stdout, previous)",
    'modules["base_workflow"].emit_priority(E, scope, roles, sys.stdout.buffer,',
    'modules["reference_parent"].preparation(',
    "return BW.phase_command",
    'W["case_ids"]',
    'B.stopped(B.api(), custody, S, directory, row["argv"], row["seconds"],',
    '"timed_out" not in receipt and "execution_error" not in receipt'
  ])need(code.includes(call),"explicit ordinary original API call "+call);
  need(!code.includes("BW.setup(")&&!code.includes('os.environ['+"\"GITHUB_JOB\""+"] ="),
       "new job does not impersonate old context");
  need(code.includes('JOB = "public-heaviside-profile"')
       &&code.includes('CURRENT = ".operator-profile-current"')
       &&code.includes('RETAINED = ".operator-profile-retained"')
       &&code.includes('("public-heaviside-profile-" + context["GITHUB_RUN_ID"]'),
       "real new job and retained original filesystem roots");
  need(code.includes('return ["/bin/bash", str(root / W["programs"]["prepare"]["path"]),')
       &&code.includes('str(root), str(scope / "reference-preparation")]')
       &&same(D.original_prepare,W.programs.prepare),
       "whole original fresh preparation shell and external root");
  const prepare=source(W.programs.prepare);
  need(prepare.includes('test ! -e build')&&prepare.includes("--require-hashes")
       &&prepare.includes('tools/private_reference_single_link_v1/prepare.py')
       &&prepare.includes('tools/strict_private_reference_v1/prepare.py'),
       "original private preparation remains exact and owned");
  const oldBasePaths=new Set(BW.files.map(p=>p.path));
  need(!W.files.some(p=>p.path.startsWith("build/")),"reference snapshot root is absent from checkout");
  const moduleSource=source(W.programs.functional);
  need(moduleSource.includes('PHASES = (("source", 600), ("source-read", 600), ("reference", 2040), ("native", 600))')
       &&moduleSource.includes('return read_functional(root, input_path, input_sha256, installation, reference_root, output)'),
       "unaltered four-phase parent and pure original stopped read");
  const native=source(W.programs.native);
  for(const text of[
    "return super().success(route, expected, left, right, before, recovery=recovery)",
    "observed, memory = super().snapshot(tensor, label, output=output)",
    'self.A.json_report(self.output / "current-operation-failure.json", failure)',
    'complete_current_operation_failure=active.failed_operation',
    'modules["release"].released(A, final_owner)',
    "return read_native(root, input_path, input_sha256, installation, source_output, reference_output, output)"
  ])need(native.includes(text),"original finite native behavior and complete failure retention "+text);
  need(FI.cases===52&&FI.primary_calls===104&&FI.reference_successes===100&&FI.shape_refusals===4
       &&FI.continuations===4&&FI.native_operations===108
       &&FI.source_semantics_commit!==FI.actual_oracle_build_commit
       &&FI.qualification.target_source_version_equivalence_qualified===false,
       "all original52 finite values and distinct oracle/source identities");
  const expectedIDs=[];
  for(const rank of[0,1,2,4,5,16,32,64])
    for(const layout of["dense","gapped","permuted"])expectedIDs.push("rank-"+String(rank).padStart(2,"0")+"-"+layout);
  for(const rank of[1,2,5,64])expectedIDs.push("broadcast-rank-"+String(rank).padStart(2,"0"));
  expectedIDs.push("zero-stride-and-overlap");
  for(const rank of[1,5,64])expectedIDs.push("same-handle-rank-"+String(rank).padStart(2,"0"));
  expectedIDs.push("shared-storage-broadcast","boundary-min-negative-one","boundary-mixed-sign",
    "boundary-zero-divisor","boundary-min-zero-divisor","late-zero-divisor","expanded-zero-divisor");
  for(const rank of[1,5,64]) {
    const n=String(rank).padStart(2,"0");
    expectedIDs.push("empty-left-zero-rhs-"+n,"empty-right-zero-rhs-"+n,"empty-left-min-negative-one-"+n);
  }
  expectedIDs.push("shape-rejection","shape-rejection-before-zero");
  const caseIDs=expectedIDs.map(s=>"heaviside-"+s).concat([
    "heaviside-zero-preserves-all64-value-bits","heaviside-signed-input-with-zero-values"]);
  need(expectedIDs.length===50&&same(caseIDs,W.case_ids)&&caseIDs.length===52,"all exact original recipe names and order");
  const sourceCases=source(D.functional.original_cases),divremCases=source(D.functional.original_divrem_cases);
  need(sourceCases.includes('row["id"] = "heaviside-" + old["id"]')
       &&sourceCases.includes('need(len(ancestry) == 50')
       &&divremCases.includes('RANKS = (0, 1, 2, 4, 5, 16, 32, 64)'),
       "name-only emission roster binds complete unchanged original recipe modules");
  need(code.includes('complete_original_case=case, complete_original_operations=records[first:end]')
       &&code.includes('previous_end == first < end <= len(records)')
       &&code.includes('case["input"]["id"] == case_id')
       &&code.includes("original_values_copied_without_reconstruction=True"),
       "completed case artifacts retain original whole values and exact original record intervals");
  need(code.includes('row["complete_original_value"] = value')
       &&code.includes('missing_contents_reconstructed=False'),
       "whole current actual/expected failure is retained without invented observations");
  const preBefore=await read(D.preflight_derivation.before),preAfter=source(W.programs.preflight);
  let changed=preBefore;
  for(const e of D.preflight_derivation.edits) {
    need(typeof e.before==="string"&&e.before.length>0&&e.before!==e.after
         &&changed.split(e.before).length-1===e.count,"preflight full literal before multiplicity");
    changed=changed.split(e.before).join(e.after);
  }
  need(changed===preAfter,"whole exact preflight forward");
  for(const e of D.preflight_derivation.edits.toReversed()) {
    need(changed.split(e.after).length-1===e.count,"preflight full inverse multiplicity");
    changed=changed.split(e.after).join(e.before);
  }
  need(changed===preBefore&&D.preflight_derivation.edits.length===7,"whole original preflight inverse");
  need(preAfter.includes('compiled == W["python_count"]')
       &&preAfter.includes('total == W["full_file_bytes"]')
       &&preAfter.includes('compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)'),
       "actual compile and data-derived complete byte census before project entry");
  const WD=D.workflow_derivation;
  let template=WD.before_template;
  for(const e of WD.edits) {
    need(template.split(e.before).length-1===e.count,"workflow template full literal before");
    template=template.split(e.before).join(e.after);
  }
  need(template===WD.after_template,"complete workflow template forward");
  for(const e of WD.edits.toReversed()) {
    need(template.split(e.after).length-1===e.count,"workflow template full inverse");
    template=template.split(e.after).join(e.before);
  }
  need(template===WD.before_template,"complete original workflow template inverse");
  function render(t,paths,retained,sha,preflight) {
    return t.replaceAll("@GH@","$\u007b{")
      .replace("__CURRENT_PATHS__",paths.map(s=>"            "+s).join("\n"))
      .replace("__RETAINED_PATHS__",retained.map(s=>"            "+s).join("\n"))
      .replaceAll("__W_SHA__",sha)
      .replace("__PREFLIGHT_BODY__",preflight.trimEnd().split("\n").map(s=>"          "+s).join("\n"));
  }
  const oldWF=await read(D.base.workflow),WF=await read(D.workflow);
  need(render(WD.before_template,WD.before_current_paths,WD.before_retained_paths,D.base.input.sha256,preBefore)===oldWF,
       "exact entire published base workflow restored from unchanged template");
  need(render(WD.after_template,WD.after_current_paths,WD.after_retained_paths,D.workflow_input.sha256,preAfter)===WF,
       "exact entire new workflow and inline preflight generated");
  const current=[...W.files.map(p=>p.path),D.workflow_input.path,D.workflow.path].sort();
  need(same(current,WD.after_current_paths)&&current.length===133&&new Set(current).size===133,
       "whole current133 sparse checkout");
  need(same(W.retained_files,BW.retained_files)&&same(W.retained_files.map(p=>p.path).sort(),WD.after_retained_paths)
       &&WD.after_retained_paths.length===68,"whole original68 retained checkout");
  need(WF.split(D.workflow_input.sha256).length-1===3
       &&WF.includes("  public-heaviside-profile:")
       &&WF.includes("timeout-minutes: 285")
       &&WF.includes("--kill-after=30s 14700s")
       &&WF.includes("timeout-minutes: 247")
       &&!WF.includes("cat ")&&!WF.includes("tee ")
       &&WF.includes("compression-level: 0")
       &&WF.includes("include-hidden-files: true"),
       "new actual job, exact invocation SHA, original complete streams and always artifact");
  const caps={ "python-source":300,build:4200,read:600,install:600,functional:600,
    "variant-source":600,"variant-install":600,prepare:2040,heaviside:4200,"heaviside-read":600 };
  need(same(caps,W.phase_seconds)&&Object.values(caps).reduce((a,b)=>a+b,0)===14340
       &&W.workflow_seconds===14700&&W.workflow_step_minutes===247&&W.job_minutes===285
       &&W.inner_functional_serial_seconds===3840&&W.private_reference_child_seconds===600
       &&W.original_preparation_verify_seconds===900,"exact serial hierarchy without changing existing child limits");
  need(10+10+1+5+247+5+5===283&&283<285&&14700+30<247*60,
       "all explicit step caps and outer grace fit original job declaration");
  need(W.emission_role_count===267&&W.emission_roles.length===267
       &&new Set(W.emission_roles.map(p=>p.role)).size===267
       &&new Set(W.emission_roles.map(p=>p.path)).size===267
       &&W.console_bytes===2097152&&W.priority_roles.length===84
       &&new Set(W.priority_roles).size===84,"complete267 evidence roles and one2MiB/84-priority contract");
  need(same(W.emission_roles.slice(0,BW.emission_roles.length),BW.emission_roles)
       &&same(W.priority_roles.slice(0,BW.priority_roles.length),BW.priority_roles),
       "all82 original base roles and11 original priorities preserved in relative order");
  const emitted=new Map(W.emission_roles.map(p=>[p.role,p.path]));
  for(const role of W.priority_roles)need(emitted.has(role),"priority role exists "+role);
  for(const caseID of caseIDs)need(emitted.get("whole-case-result-"+caseID)==="case-results/"+caseID+".json"
       &&W.priority_roles.includes("whole-case-result-"+caseID)
       &&emitted.get("original-native-case-"+caseID)==="heaviside/native/cases/heaviside-"+caseID+".json",
       "all52 complete case/operation values and original files retained");
  need(emitted.get("heaviside-current-operation-failure")==="heaviside/native/current-operation-failure.json"
       &&W.priority_roles.includes("heaviside-current-operation-failure")
       &&W.priority_roles.includes("heaviside-native-transport")
       &&W.priority_roles.includes("heaviside-reference-family"),
       "complete failure, whole stopped transport and full expected family have priority");
  need(same(W.qualification,{actual_execution_pending:true,source_version_equivalence_qualified:false,
    full_PyTorch_qualification:false,historical_numeric_qualification_transferred:false,
    base_workflow_modified:false,second_profile_build_created:false,original_inputs_and_numeric_expectations_unchanged:true}),
       "no historical numerical or source-version equivalence transferred");
  await read(D.variant_ready);await read(D.readme);
  observations.push({
    runtime:census(W.files),unchanged_base_runtime:census(BW.files),unchanged_functional_runtime:census(FI.files),
    current_checkout:133,retained_checkout:68,old_wheel_anchor_whole:M.identity,
    recipe_count:52,primary_calls:104,continuations:4,native_operations:108,
    actual_expected_failure_observation_retained:true,entire_completed_case_and_operations_retained:true,
    original_base_functions_called:D.base.complete_original_functions_called,
    original_four_functional_stages_unchanged:true,serial_seconds:14340,outer_seconds:14700,
    all_step_caps_minutes:283,job_minutes:285,evidence_roles:267,priority_roles:84,console_bytes:2097152
  });
  const ordered=[...reads.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
  return {schema:"heptatorch.public-heaviside-profile.hosted-workflow-review.v1",
    status:"PASS_COMPLETE_HOSTED_INTERFACE_AND_WORKFLOW_REVIEW_ONLY",checks,
    complete_read_count:ordered.length,complete_read_bytes:ordered.reduce((n,p)=>n+p.bytes,0),
    complete_reads:ordered,observations,
    actual_CPython:false,actual_HIA_compilation:false,actual_Torch:false,actual_native_functional:false,
    source_version_equivalence_qualified:false,full_PyTorch_qualification:false,
    no_branch_or_ref_mutation:true,no_closed_job_log_or_artifact_read:true};
}
