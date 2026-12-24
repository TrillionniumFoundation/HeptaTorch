async function verifyWorkflowContextRepair(H, IO, inputPin) {
  const checks=[],readbacks=[],F={};
  function ok(value,label){if(!value)throw Error("context workflow repair: "+label);checks.push({label,status:"PASS"});}
  function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]));return v;}
  function eq(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
  function count(s,t){return s.split(t).length-1;}
  async function read(role,pin){const raw=await IO.read(pin),actual=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])ok(actual[k]===pin[k],"complete "+role+" "+k);F[role]=raw;readbacks.push({role,pin,actual});return raw;}
  function route(before,after,edits,label){let f=before;for(const e of edits){ok(count(f,e.before)===1,label+" unique forward "+e.label);f=f.replace(e.before,e.after);}ok(f===after,label+" whole forward equality");let r=after;for(const e of [...edits].reverse()){ok(count(r,e.after)===1,label+" unique inverse "+e.label);r=r.replace(e.after,e.before);}ok(r===before,label+" whole inverse equality");}
  const I=JSON.parse(await read("input",inputPin));
  ok(I.schema==="heptatorch.context-source.workflow-context-repair-hosted-input.v1","exact repair input schema");
  for(const [role,pin]of Object.entries(I.files))await read(role,pin);
  const before=JSON.parse(F.before_input),after=JSON.parse(F.after_input),proof=JSON.parse(F.literal_routes),rule=JSON.parse(F.official_rule),prior=JSON.parse(F.prior_READY),priorFinding=JSON.parse(F.prior_finding);
  route(F.before_input,F.after_input,proof.input_route.replacements,"one complete input JSON field");
  route(F.before_workflow,F.after_workflow,proof.workflow_route.replacements,"complete workflow");
  route(proof.template_route.complete_before,proof.template_route.complete_after,proof.template_route.replacements,"complete workflow template");
  ok(eq(proof.input_route.before,I.files.before_input)&&eq(proof.input_route.after,I.files.after_input),"exact input route endpoints");
  ok(eq(proof.workflow_route.before,I.files.before_workflow)&&eq(proof.workflow_route.after,I.files.after_workflow),"exact workflow route endpoints");
  ok(eq(H.identity(proof.template_route.complete_before),proof.template_route.before_identity)&&eq(H.identity(proof.template_route.complete_after),proof.template_route.after_identity),"complete template endpoints");
  ok(proof.template_route.complete_before===before.complete_workflow_template&&proof.template_route.complete_after===after.complete_workflow_template,"both complete templates are their actual complete input fields");
  ok(proof.input_route.replacements.length===1&&proof.workflow_route.replacements.length===6&&proof.template_route.replacements.length===3&&proof.total_routes===3&&proof.total_literal_groups===10,"three complete routes and ten literal groups");
  ok(eq(Object.keys(before).sort(),Object.keys(after).sort()),"no new runtime declaration fields");
  for(const key of Object.keys(before))if(key!=="complete_workflow_template")ok(eq(before[key],after[key]),"complete runtime declaration unchanged "+key);
  const roles=["controls","controls_input","bridge","supervisor","custody","parent_supervisor","reader","gate","emitter","original_emitter"];
  ok(eq(after.files,roles.map(k=>after.programs[k]))&&after.files.length===10,"all original ten complete runtime inputs");
  for(const role of roles){ok(eq(before.programs[role],after.programs[role])&&eq(after.programs[role],I.files[role]),"whole original runtime pin unchanged "+role);}
  ok(roles.filter(k=>after.programs[k].path.endsWith(".py")).length===9,"all nine Python programs unchanged");
  ok(after.checkout.complete_paths.length===12&&after.checkout.python_files===9,"same twelve checkout paths and nine Python sources");
  ok(eq(prior.entrypoint.input,I.files.before_input)&&eq(prior.entrypoint.workflow,I.files.before_workflow),"original published READY preserved");
  ok(priorFinding.passed_predicates===414&&priorFinding.whole_files===17&&priorFinding.whole_bytes===342777&&priorFinding.actual_CPython_executed===false&&priorFinding.source_qualification_granted===false,"old414 remains only static construction evidence");
  ok(rule.job_environment_runner_allowed===false&&rule.step_environment_runner_allowed===true,"official context placement distinction");
  ok(!rule.job_environment_available_contexts.includes("runner")&&rule.step_environment_available_contexts.includes("runner"),"official runner context availability");
  ok(rule.previous_run_root_observation.actual_annotation_obtained===false&&rule.do_not_infer_an_annotation===true,"unavailable annotation not invented");
  ok(rule.environment_file_behavior.applies_to_subsequent_steps===true&&rule.environment_file_behavior.current_setup_step_receives_same_values_through_its_own_step_env===true,"official environment-file handoff scope");
  const wf=F.after_workflow,old=F.before_workflow,token="__WRAPPER_INPUT_SHA256__";
  ok(/^    env:\n/m.test(old)&&!/^    env:\n/m.test(wf),"runner-dependent job environment removed");
  const setupHeader="      - name: Prepare isolated actual SOURCE scopes and check complete wrapper inputs\n";
  const begin=wf.indexOf(setupHeader),end=wf.indexOf("\n      - name:",begin+setupHeader.length);
  ok(begin>=0&&end>begin,"complete actual setup step boundary");
  const setup=wf.slice(begin,end),match=setup.match(/^        env:\n((?:          [^\n]+\n)+)/m);
  ok(match!==null,"same scope values declared only in actual setup step env");
  const names=[...Object.keys(after.scope_names),"CONTEXT_SOURCE_WRAPPER_DIR"];
  const rows=match[1].trimEnd().split("\n");
  ok(rows.length===5&&count(wf,"        env:\n")===1,"one five-value setup environment");
  for(const name of names){
    const stem=name==="CONTEXT_SOURCE_WRAPPER_DIR"?after.wrapper_scope_stem:after.scope_names[name];
    const expression="$"+"{{ runner.temp }}/"+stem+"-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}";
    ok(rows.includes("          "+name+": "+expression),"same real complete setup scope "+name);
    ok(setup.includes('            '+name+' "$'+name+'"'),"exact public environment handoff "+name);
  }
  ok(count(wf,"runner.temp")===5&&count(wf,'>>"$GITHUB_ENV"')===1,"only five legal runner references and one handoff file write");
  ok(setup.indexOf("printf '%s=%s\\n'")<setup.indexOf('>>"$GITHUB_ENV"')&&setup.indexOf('>>"$GITHUB_ENV"')<setup.indexOf("mkdir --")&&setup.indexOf("mkdir --")<setup.indexOf("sha256sum -c"),"step env available immediately and handed to later steps before any later failure");
  ok(!/\b(?:GITHUB_[A-Z_]+|RUNNER_[A-Z_]+)\s+"\$/.test(setup),"no reserved default environment value overwritten");
  ok(count(wf,"      - name:")===5&&count(old,"      - name:")===5&&count(wf,"        if: always()")===2,"same five workflow steps and two always steps");
  for(const [marker,label]of [
    ["ref: $"+"{{ github.sha }}","current detached checkout"],["path: .frontend","original producer checkout"],
    ["contents: read","original read-only permissions"],["cancel-in-progress: false","original ongoing work preserved"],
    ["timeout-minutes: 18","original SOURCE step limit"],["timeout-minutes: 25","original job limit"],
    ['>"$CONTEXT_SOURCE_WRAPPER_DIR/wrapper.stdout" 2>"$CONTEXT_SOURCE_WRAPPER_DIR/wrapper.stderr"',"complete original wrapper stream capture"],
    ["            $"+"{{ env.HIA_COMMON_SOURCE_DIR }}\n            $"+"{{ env.CONTEXT_SOURCE_WRAPPER_DIR }}","both original complete output roots"],
    ["include-hidden-files: true","all hidden original outputs"],["compression-level: 0","unchanged whole artifact configuration"]
  ])ok(wf.includes(marker),label);
  ok(count(after.complete_workflow_template,token)===3&&after.complete_workflow_template.split(token).join(I.files.after_input.sha256)===wf,"whole actual repaired workflow matches its input template");
  ok(count(wf,I.files.after_input.sha256)===3&&!wf.includes(I.files.before_input.sha256),"all three exact new input bindings and no old input digest");
  ok(after.parent_timeout_seconds===900&&after.original_child_timeout_seconds===15&&after.actual_run_contract.controls===31&&after.actual_run_contract.real_original_supervisor_children===30&&after.actual_run_contract.typed_JSON_roundtrip_mutants===10,"all original actual control populations and budgets");
  ok(after.budgets.console_total_bytes===2097152&&after.budgets.source_frame_roles===13,"unchanged one original 2MiB pool and thirteen roles");
  ok(F.gate.includes('bridge.selected_actual_environment(os.getpid()), context')&&F.gate.includes("source_parent_environment(), expected_environment"),"actual initial public context and exact BASE3 plus fourteen still required");
  ok(F.gate.includes('template.count(token) == 3')&&F.emitter.includes('template.count("__WRAPPER_INPUT_SHA256__") == 3'),"both original readers still verify the complete workflow/input binding");
  ok(F.parent_supervisor.includes('return dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **selected)')&&F.supervisor.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})"),"outer real selected context and original inner BASE3 remain unchanged");
  return {schema:"heptatorch.context-source.workflow-context-repair-hosted-finding.v1",status:"PASS_OFFICIAL_CONTEXT_RULE_SOURCE_REPAIR_ONLY",
    scope:"Whole immutable source and workflow construction only. No actual CPython execution or annotation access is claimed.",
    passed_predicates:checks.length,whole_files:readbacks.length,whole_bytes:readbacks.reduce((s,r)=>s+r.actual.bytes,0),
    complete_inputs:readbacks,complete_predicates:checks,complete_before_workflow:old,complete_after_workflow:wf,
    literal_routes:3,literal_groups:10,python_programs_changed:0,controls:31,real_supervisor_children_pending:30,
    source_parent_timeout_seconds:900,original_child_timeout_seconds:15,console_total_bytes:2097152,
    actual_check_annotation_obtained:false,actual_CPython_executed:false,actual_SOURCE_qualification:false,
    actual_native:false,actual_Torch:false,full_PyTorch_qualification:false};
}
