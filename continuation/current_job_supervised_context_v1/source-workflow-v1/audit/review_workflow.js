async function verifyIndependentContextSourceWorkflow(H, IO, inputPin) {
  const predicates=[], bodies={}, readbacks=[];
  function check(ok,label){if(!ok)throw Error("independent context SOURCE wrapper: "+label);predicates.push({label,status:"PASS"});}
  function canonical(value){if(Array.isArray(value))return value.map(canonical);if(value&&typeof value==="object")return Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])]));return value;}
  function equal(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  async function read(role,pin){const raw=await IO.read(pin),actual=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])check(actual[k]===pin[k],"whole "+role+" "+k);bodies[role]=raw;readbacks.push({role,pin,actual});return raw;}
  function count(raw,needle){return raw.split(needle).length-1;}
  function has(raw,needle,label){check(raw.includes(needle),label);}
  function ordered(raw,needles,label){let at=-1;for(let n=0;n<needles.length;n++){const next=raw.indexOf(needles[n],at+1);check(next>at,label+" "+n);at=next;}}
  function regions(raw){const lines=raw.split("\n"),out={};for(let i=0;i<lines.length;i++){const m=lines[i].match(/^def (\w+)\(/);if(!m)continue;check(out[m[1]]===undefined,"one whole definition "+m[1]+" "+H.identity(raw).blob_sha);let j=i+1;while(j<lines.length&&(!lines[j].trim()||/^\s/.test(lines[j])))j++;out[m[1]]=lines.slice(i,j).join("\n")+"\n";}return out;}
  function literalRoute(before,after,groups,label){let f=before;for(const g of groups){check(count(f,g.before)===1,label+" unique before "+g.label);f=f.replace(g.before,g.after);}check(f===after,label+" complete forward");let r=after;for(const g of [...groups].reverse()){check(count(r,g.after)===1,label+" unique after "+g.label);r=r.replace(g.after,g.before);}check(r===before,label+" complete inverse");}
  const input=JSON.parse(await read("review_input",inputPin));
  check(input.schema==="heptatorch.context-source.wrapper-hosted-input.v1","fixed replay input schema");
  for(const [role,pin]of Object.entries(input.files))await read(role,pin);
  const W=JSON.parse(bodies.wrapper_input),C=JSON.parse(bodies.controls_input),
        SP=JSON.parse(bodies.supervisor_route),WP=JSON.parse(bodies.workflow_route),
        HP=JSON.parse(bodies.helper_route),CL=JSON.parse(bodies.closure);
  const roles=["controls","controls_input","bridge","supervisor","custody","parent_supervisor","reader","gate","emitter","original_emitter"];
  check(W.schema==="heptatorch.supervised-context.independent-source-wrapper.v1.input","actual wrapper input schema");
  check(W.status==="PENDING_ACTUAL_CONTEXT_SOURCE_ONLY"&&W.source_only===true&&W.actual_native===false&&W.actual_Torch===false&&W.actual_HIA_compiler===false,"no pending SOURCE promoted to native");
  check(equal(W.files,roles.map(r=>W.programs[r]))&&Object.keys(W.programs).length===10,"complete exact ten program roles");
  for(const role of roles)check(equal(W.programs[role],input.files[role]),"actual full program pin "+role);
  for(const role of ["controls","bridge","supervisor","custody"])check(equal(C.programs[role],W.programs[role]),"unchanged original SOURCE dependency "+role);
  check(W.context_fields.length===14&&new Set(W.context_fields).size===14&&equal(C.context_fields,W.context_fields),"all fourteen original public fields");
  check(equal(W.checkout.complete_paths,[...roles.map(r=>W.programs[r].path),input.files.wrapper_input.path,input.files.workflow.path]),"exact twelve checkout paths");
  check(W.checkout.total_files===12&&W.checkout.python_files===9&&W.checkout.path===".frontend"&&W.checkout.detached_ref==="$"+"{{ github.sha }}","current detached one-checkout declaration");
  check(equal(CL.checkout_files,[...roles.map(r=>W.programs[r]),input.files.wrapper_input,input.files.workflow])&&CL.existing.length===7&&CL.candidates.length===8,"all existing and new runtime closure rows");
  for(const row of CL.existing)check(row.entry.type==="blob"&&row.entry.sha===row.pin.blob_sha&&row.state==="EXACT_ALREADY_PUBLISHED","published unchanged source "+row.role);
  check(CL.base.commit==="f02e3589d8634817b71d407ff8d6df7838803284"&&CL.base.tree==="e9fb5afc908d8aa35513b9d20c8e473ce89e91aa","complete immutable publication base");
  for(const row of CL.candidates)check(row.before===null,"new candidate path "+row.pin.path);
  literalRoute(bodies.supervisor,bodies.parent_supervisor,SP.replacements,"original complete outer supervisor");
  check(equal(SP.before,input.files.supervisor)&&equal(SP.after,input.files.parent_supervisor)&&SP.replacements.length===3,"complete three-group outer supervisor endpoints");
  check(equal(H.identity(SP.complete_original_ProcessTree.source),SP.complete_original_ProcessTree.identity),"entire retained ProcessTree identity");
  for(const key of ["supervisor","parent_supervisor"])check(count(bodies[key],SP.complete_original_ProcessTree.source)===1,"complete original ProcessTree in "+key);
  literalRoute(W.complete_workflow_template,bodies.workflow,WP.replacements,"whole input/workflow binding");
  check(equal(WP.input,input.files.wrapper_input)&&equal(WP.after,input.files.workflow)&&WP.complete_before_template===W.complete_workflow_template&&equal(WP.before_template_identity,H.identity(W.complete_workflow_template)),"actual complete workflow template endpoint identities");
  check(count(W.complete_workflow_template,"__WRAPPER_INPUT_SHA256__")===3&&count(bodies.workflow,input.files.wrapper_input.sha256)===3,"all three and only three input SHA bindings");
  const G=regions(bodies.gate),E=regions(bodies.emitter),O=regions(bodies.controls),S=regions(bodies.supervisor),P=regions(bodies.parent_supervisor),R=regions(bodies.reader);
  for(const row of HP.functions){check(equal(H.identity(row.complete_source),row.identity),"original helper identity "+row.name);for(const [label,rs]of [["original",O],["gate",G],["emitter",E]])check(rs[row.name]===row.complete_source,"whole original helper preserved "+label+" "+row.name);}
  check(HP.functions.length===14&&HP.copies===28&&equal(HP.before,input.files.controls),"all twenty-eight original helper copies");
  check(P.execute===S.execute.replace("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})","env=source_parent_environment())"),"entire execute changes only the actual SOURCE parent environment argument");
  has(P.source_parent_environment,'return dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **selected)',"outer clean BASE3 plus public14 only");
  has(P.source_parent_environment,'for name in PUBLIC_CONTEXT_FIELDS:',"actual public-only selected inheritance");
  has(P.source_parent_environment,'name not in os.environ',"missing real context refused");
  check(!P.source_parent_environment.includes("os.environ.update")&&!P.source_parent_environment.includes("os.environ["+"name] ="),"outer environment never modified");
  for(const [text,label]of [
    ['root == workspace / ".frontend"',"actual frontend producer root"],
    ['Path.cwd() == root',"actual frontend cwd"],
    ['sys.version_info[:2] == (3, 12)',"actual CPython3.12"],
    ['flag_state() == flags_for(False)',"isolated actual native SOURCE flags"],
    ['root / INPUT_PATH',"fixed complete wrapper declaration"],
    ['whole(absolute["path"], absolute)',"every complete fixed source identity"],
    ['compile(complete, absolute["path"], "exec", dont_inherit=True, optimize=0)',"every whole current Python compiled"],
    ['template.replace(token, args.input_sha256).encode("utf-8")',"complete actual workflow binding"],
    ['context["GITHUB_JOB"] == "native"',"real expected job identity"],
    ['context["GITHUB_WORKFLOW"] == declaration["workflow_name"]',"real expected workflow identity"],
    ['context[name] == str(path) and canonical_directory(path) == path',"all four real SOURCE roots"],
    ['not source_output.exists()',"fresh original SOURCE tree"],
    ['bridge.selected_actual_environment(os.getpid()), context',"actual initial fourteen fields independently checked"]
  ])has(G.load_configuration,text,label);
  ordered(G.run,[
    "load_configuration(args)",
    'interpreter = Path(sys.executable).resolve(strict=True)',
    "whole(interpreter)",
    'command = [str(interpreter), "-I", "-S", "-B"',
    'str(root / program["path"])',
    '"parent", "--repository", str(root), "--input", str(root / original_input["path"])',
    '"--input-sha256", original_input["sha256"], "--output", str(source_output)',
    'supervisor.source_parent_environment()',
    "supervisor.execute(command, parent_directory, PARENT_TIMEOUT,",
    "stopped_outer_receipt(parent_directory, receipt, command)",
    "reader.read_stopped_source(root, source_output, current_context=context)",
    "bind_stopped_source(readback, outer, command, root, context, before, interpreter_fact)",
    'write_new(output / "complete-stopped-source.json", readback)',
    "recheck_configuration(",
    'write_new(output / "report.json", report)',
    'write_new(output / "gate-summary.json", summary)'
  ],"real producer stop then entire semantic reader then complete output");
  for(const [text,label]of [
    ['receipt["timeout_seconds"] == PARENT_TIMEOUT',"outer timeout"],
    ['receipt["exit_code"] == 0',"outer successful exit"],
    ['receipt["stdout_EOF"] is receipt["stderr_EOF"] is True',"both outer EOF"],
    ['receipt["forced_cleanup"] is False',"no false cleanup success"],
    ['receipt.get("timed_out", False) is False',"no outer timeout acceptance"],
    ['receipt["cleanup_errors"] == receipt["running_descendants_after_cleanup"]',"no surviving descendants or cleanup failure"],
    ['receipt["stderr_mirrored"] is False',"whole original stderr without separate console stream"],
    ['receipt[name + "_bytes"] == len(raw_stream)',"entire original stream bytes"],
    ['receipt[name + "_sha256"] == identity(raw_stream)["sha256"]',"entire original stream hashes"],
    ['roots[0]["ppid"] == os.getpid()',"actual outer-parent relationship"]
  ])has(G.stopped_outer_receipt,text,label);
  for(const [text,label]of [
    ['complete_files=369, complete_directories=124, controls=31',"original full output census"],
    ['positive_controls=3, rejection_controls=28',"every SOURCE outcome"],
    ['complete_original_supervisor_children=30',"all actual original-supervisor children"],
    ['complete_original_validator_children=30',"all actual final-validator children"],
    ['complete_original_typed_record_refusals=10',"all ten exact-type refusals"],
    ['pid=receipt["pid"], parent_pid=os.getpid()', "actual outer PID and parent PID"],
    ['start_ticks=tracked["start_ticks"], cwd=str(root), executable=command[0], argv=command',"complete real process incarnation argv cwd executable"],
    ['exact_value(process, expected_process)',"entire closed producer process equality"],
    ['exact_value(readback["producer_program"], facts["controls"])',"whole producer program identity and physical facts"],
    ['exact_value(readback["producer_interpreter"], interpreter_fact)',"whole actual interpreter identity and physical facts"],
    ['exact_value(readback["source_input"], FIXED_SOURCE_INPUT)',"original exact SOURCE input"],
    ['exact_value(readback["complete_source_inputs_after"], expected_sources)',"all five original inputs unchanged"],
    ['readback["original_parent_required_live"] is False',"stopped reader never substitutes current PID"],
    ['readback["new_reader_PID_substituted_for_original_parent"] is False',"historical original producer identity"]
  ])has(G.bind_stopped_source,text,label);
  for(const field of ["producer_process","producer_program","producer_interpreter","producer_detached_HEAD","original_main_report","original_gate_summary","complete_source_inputs","complete_source_inputs_after"]){
    has(R.read_stopped_source,field,"actual pure reader produces "+field);
    has(G.bind_stopped_source,field,"wrapper consumes pure reader field "+field);
  }
  has(R.read_stopped_source,'head_raw == (current_context["GITHUB_SHA"] + "\\n").encode("ascii")',"reader actual detached HEAD");
  has(R.read_stopped_source,'root == workspace / ".frontend"',"reader producer ROOT agrees");
  has(R.read_stopped_source,'output == Path(current_context["HIA_COMMON_SOURCE_DIR"]) / "supervised-context-source"',"reader original SOURCE output agrees");
  has(G.run,'complete_source_controls=31 if success else None',"failure cannot grant complete counts");
  has(G.run,'return 0 if success else 1',"actual failing SOURCE rejects workflow");
  has(G.run,'failure_diagnostics(source_output, primary)',"complete stopped failure diagnostic before final rejection");
  for(const stream of ["runner/runner.stdout","runner/runner.stderr","child/report.json","runner/runner.json"])has(G.failure_diagnostics,stream,"complete diagnostic preserves "+stream);
  const planMatch=bodies.controls.match(/^CONTROL_PLAN = (.+)$/m), plan=JSON.parse(planMatch[1]);
  check(plan.length===31&&plan.filter(r=>r.outcome==="ACCEPT").length===3&&plan.filter(r=>r.outcome==="REJECT").length===28&&plan.filter(r=>r.kind.startsWith("typed-")).length===10,"fixed original thirty-one actual controls");
  check(C.per_child_timeout_seconds===15&&W.parent_timeout_seconds===900&&W.original_child_timeout_seconds===15,"bounded original children and independent parent");
  has(O.parent,'supervisor.execute(argv, paths["runner"], CHILD_TIMEOUT,',"all thirty children still use original supervisor");
  has(O.load_inputs,'exact_value(programs["supervisor"], FIXED_SUPERVISOR)',"inner actual supervisor unchanged");
  has(O.create_case,'flags = ["-I", "-B"] if reference else ["-I", "-S", "-B"]',"both exact original native and reference SOURCE flags");
  ordered(E.emit,["source_module(root, ORIGINAL_EMITTER","original.controls(directory)","original.emit_complete_or_index(directory, roles, stream)","os.fsync(stream.fileno())","whole(framed_path, maximum=CONSOLE_LIMIT)",'write_new(directory / "emission-report.json", report)',"sys.stdout.buffer.write(framed)","sys.stdout.buffer.flush()"],"one original whole-frame output after full local retention");
  check(count(E.emit,"sys.stdout.buffer.write(")===1&&count(E.emit,"original.emit_complete_or_index(")===1,"one shared original frame pool and one whole output");
  has(E.emit,'original.LIMIT == CONSOLE_LIMIT',"unchanged original emitter global limit");
  has(E.emit,'receipt["actual_console_bytes"] == len(framed) <= CONSOLE_LIMIT',"entire frame preflight within one limit");
  has(E.emit,'receipt["partial_JSON_payload_emitted"] is False',"no partial console JSON");
  const emissionRoles=[...E.emit.matchAll(/^\s{8}\("([^"]+)", /gm)].map(m=>m[1]);
  check(emissionRoles.length===13&&new Set(emissionRoles).size===13,"thirteen complete or INDEX roles");
  for(const role of ["wrapper-gate","wrapper-report","complete-stopped-source","original-source-gate","original-source-report","failure-diagnostics","outer-supervisor","outer-stdout","outer-stderr","wrapper-stdout","wrapper-stderr","wrapper-exit","emitter-source-controls"])check(emissionRoles.includes(role),"retained emission role "+role);
  for(const key of ["gate","emitter"])check(!/^\s*(?:import torch|from torch)\b/m.test(bodies[key])&&!bodies[key].includes("os.environ.update("),"no Torch import or environment rewrite "+key);
  const wf=bodies.workflow;
  check(count(wf,"      - name:")===5,"all five actual workflow steps");
  for(const text of [
    "  native:\n","    runs-on: ubuntu-24.04","    timeout-minutes: 25",
    "  contents: read","  cancel-in-progress: false","          ref: $"+"{{ github.sha }}",
    "          path: .frontend","          persist-credentials: false","          sparse-checkout-cone-mode: false",
    "        timeout-minutes: 18","          set +e","          source_status=$?",
    'printf \'%s\\n\' "$source_status" >"$CONTEXT_SOURCE_WRAPPER_DIR/wrapper.exit"',
    'exit "$source_status"',"          include-hidden-files: true","          compression-level: 0"
  ])has(wf,text,"complete workflow directive "+text);
  check(count(wf,"        if: always()")===2,"emitter and full artifact always follow stopped source");
  for(const path of W.checkout.complete_paths)check(count(wf,"            "+path+"\n")===1,"complete exact sparse checkout "+path);
  for(const [name,stem]of Object.entries(W.scope_names))has(wf,"      "+name+": $"+"{{ runner.temp }}/"+stem+"-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}","actual SOURCE scope env "+name);
  ordered(wf,["Checkout exact complete SOURCE","Prepare isolated actual SOURCE scopes","Run 31 actual SOURCE controls","Emit complete retained SOURCE files","Retain every complete original SOURCE output"],"actual workflow execution order");
  has(wf,'>"$CONTEXT_SOURCE_WRAPPER_DIR/wrapper.stdout" 2>"$CONTEXT_SOURCE_WRAPPER_DIR/wrapper.stderr"',"complete parent-stream capture before single emission");
  has(wf,"            $"+"{{ env.HIA_COMMON_SOURCE_DIR }}\n            $"+"{{ env.CONTEXT_SOURCE_WRAPPER_DIR }}","entire two output roots in one complete artifact");
  check(!wf.includes("contents: write")&&!wf.includes("actions: write")&&!wf.includes("download-artifact")&&!wf.includes("git push"),"independent read-only SOURCE workflow without old archive access or ref mutation");
  const preserved=[];
  for(const [role,rs,names]of [["gate",G,["load_configuration","stopped_outer_receipt","bind_stopped_source","failure_diagnostics","run"]],
      ["outer_supervisor",P,["source_parent_environment","execute"]],["emitter",E,["emit"]]]){
    for(const name of names)preserved.push({role,name,identity:H.identity(rs[name]),complete_source:rs[name]});
  }
  return {schema:"heptatorch.context-source.wrapper-hosted-finding.v1",status:"PASS_COMPLETE_SOURCE_WRAPPER_CONSTRUCTION_ONLY",
    scope:"Actual hosted JavaScript full-byte review; CPython31 and30 real child processes remain pending CI.",
    passed_predicates:predicates.length,whole_files:readbacks.length,whole_bytes:readbacks.reduce((s,r)=>s+r.actual.bytes,0),
    complete_input_readbacks:readbacks,complete_predicates:predicates,complete_call_boundaries:preserved,
    literal_routes:2,literal_groups:6,preserved_helper_copies:28,checkout_files:12,python_programs:9,
    original_controls:31,original_supervisor_children:30,typed_refusals:10,original_output_files:369,original_output_directories:124,
    actual_CPython_executed:false,actual_Torch_executed:false,actual_HIA_compiler_executed:false,actual_native_executed:false,
    source_qualification_granted:false,native_qualification_granted:false,full_PyTorch_qualification:false};
}
