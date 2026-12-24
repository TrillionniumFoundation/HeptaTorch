async function reviewSource13SignalJSON(input, read, identity) {
  const checks=[],files=[],cache=new Map();
  function check(ok,name){if(!ok)throw Error(name);checks.push({name,status:"PASS"});}
  function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));}return a===b;}
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function whole(p){const key=p.path+"|"+p.blob_sha;if(cache.has(key))return cache.get(key);check(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0,"closed complete pin "+p.path);const s=await read(p);check(typeof s==="string"&&same(identity(s),id(p)),"all bytes and identities "+p.path);cache.set(key,s);files.push(p);return s;}
  async function route(r,label){const before=await whole(r.before),after=await whole(r.after);let x=before;for(const [i,e]of r.literals.entries()){const at=e.offset_in_current_before_bytes;check(x.split(e.before).length===2&&Number.isSafeInteger(at)&&x.slice(at,at+e.before.length)===e.before,label+" forward unique "+i);x=x.slice(0,at)+e.after+x.slice(at+e.before.length);check(same(identity(x),e.after_identity),label+" full intermediate "+i);}check(x===after,label+" whole forward");for(const[i,e]of [...r.literals].reverse().entries()){const at=e.offset_in_current_after_bytes;check(x.split(e.after).length===2&&x.slice(at,at+e.after.length)===e.after,label+" inverse unique "+i);x=x.slice(0,at)+e.before+x.slice(at+e.after.length);}check(x===before,label+" whole inverse");return{before,after};}
  function defs(raw){const m=[...raw.matchAll(/^def (\w+)\(/gm)];return m.map((x,i)=>({name:x[1],offset:x.index,raw:raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)}));}
  check(input.schema==="heptatorch.outer13-signal-json.hosted-review-input.v1","fixed review schema");
  const D=JSON.parse(await whole(input.derivation)),C=JSON.parse(await whole(D.core_derivation)),W=JSON.parse(await whole(D.workflow_input));
  const source=await route(C.program,"SOURCE");
  check(C.program.literals.length===2&&C.input.operations.length===3,"two source literals and three input operations only");
  const a=defs(source.before),b=defs(source.after);
  const regions=a.map((x,i)=>({name:x.name,before:{offset:x.offset,...identity(x.raw)},after:{offset:b[i].offset,...identity(b[i].raw)},whole_equal:x.raw===b[i].raw}));
  check(a.length===36&&same(a.map(x=>x.name),b.map(x=>x.name)),"same thirty-six complete source functions");
  check(same(regions,C.program.complete_function_regions),"all full function region offsets and three identities");
  check(same(regions.filter(x=>!x.whole_equal).map(x=>x.name),["wrong_starttime_control"]),"thirty-five complete functions unchanged");
  const oldWrong=a.find(x=>x.name==="wrong_starttime_control").raw,newWrong=b.find(x=>x.name==="wrong_starttime_control").raw;
  check(oldWrong.replace("intentionally_wrong_incarnation=wrong,signal=signal.SIGSTOP,","intentionally_wrong_incarnation=wrong,signal=int(signal.SIGSTOP),")===newWrong,"one conversion only at the persisted field");
  check(newWrong.includes('returned=guard.signal_exact(parent["pid"],wrong,signal.SIGSTOP)')&&source.after.includes('and type(original["signal"]) is int and original["signal"]==signal.SIGSTOP'),"actual signal call and strict stopped-reader integer contract unchanged");
  for(const name of ["save","exact_value","grouped_result","exercise","stopped_rows","read_stopped_source","run","main","retained_parallel_and_wrong_start"])
    check(a.find(x=>x.name===name).raw===b.find(x=>x.name===name).raw,"whole original guard/control "+name);
  const ir=await whole(C.input.before),jr=await whole(C.input.after),I=JSON.parse(jr),oldI=JSON.parse(ir);let current=JSON.parse(ir);
  for(const[n,op]of C.input.operations.entries()){let p=current;for(const k of op.path.slice(0,-1))p=p[k];const k=op.path.at(-1);check(same(p[k],op.before),"input forward before "+n);p[k]=op.after;}
  check(JSON.stringify(current,null,2)+"\n"===jr,"complete input forward bytes");
  for(const[n,op]of [...C.input.operations].reverse().entries()){let p=current;for(const k of op.path.slice(0,-1))p=p[k];const k=op.path.at(-1);check(same(p[k],op.after),"input inverse after "+n);p[k]=op.before;}
  check(JSON.stringify(current,null,2)+"\n"===ir,"complete original input inverse bytes");
  check(same(C.input.operations.map(x=>x.path),[["prefix"],["programs","controls"],["runtime_output_contract","stopped_reader","module"]]),"closed exact input change set");
  check(same(I.programs.controls,C.program.after)&&I.prefix+"source_controls.py"===I.programs.controls.path&&I.runtime_output_contract.stopped_reader.module===I.programs.controls.path,"same current physical source and stopped reader");
  check(I.control_count===13&&same(I.control_names,oldI.control_names)&&same(I.control_names,C.control_names)&&same(I.production_deadlines_seconds,[600,2040])&&I.cleanup_bound_seconds===30&&I.source_timeout_seconds===5&&I.original_inner_deadline_seconds===600,"original thirteen controls and all process deadlines");
  for(const role of ["outer","fixture","inner","ancestor"]){check(same(I.programs[role],oldI.programs[role]),"unchanged whole role "+role);await whole(I.programs[role]);}
  check(same(I.complete_derivation,oldI.complete_derivation),"original outer derivation unchanged");await whole(I.complete_derivation);
  const boundary=await whole(D.boundary_program),F=JSON.parse(JSON.parse(boundary.match(/^FIXED = json\.loads\((.+)\)$/m)[1]));
  check(same(F,{before:C.program.before,after:C.program.after,input:C.input.after,derivation:D.core_derivation}),"complete actual source binding of boundary controls");
  const names=JSON.parse(boundary.match(/NAMES = (\[[\s\S]*?\n\])/)[1].replace(/,\s*\]/g,"]")),five=JSON.parse(boundary.match(/FILES = (\[[\s\S]*?\])/)[1].replace(/,\s*\]/g,"]"));
  check(names.length===6&&new Set(names).size===6&&five.length===5,"six boundary cases retain five whole files");
  for(const s of ['type(signal.SIGSTOP) is signal.Signals','type(signal.SIGSTOP) is not int','lambda: B.save(output/"enum-record.json", original)','complete_saved_record=A.save(output/"integer-record.json", current)','lambda: B.grouped_result(output/"enum-group", SYNTHETIC_NAME, original)','A.grouped_result(output/"integer-group", SYNTHETIC_NAME, current)','lambda: A.save(output/"tuple-record.json", {"payload": ()})','not A.exact_value(True, 1)','not A.exact_value(1.0, 1)','enum_raw == integer_raw','group_a == group_b','original_thirteen_process_controls_executed=False','processes_started=False','result = read_source_boundary(repository, output)','dict(os.environ) == environment'])
    check(boundary.includes(s),"actual executable persistence boundary "+s);
  check(!/\b(?:Popen|os\.kill|raise_signal|subprocess)\b/.test(boundary),"boundary program cannot start or signal a process");
  const R={};for(const r of D.routes)R[r.role]=await route(r,r.role);
  check(same(D.routes.map(x=>x.role),["InvokeAfter","EmitterAfter","WorkflowAfter"])&&same(D.routes.map(x=>x.literals.length),[4,3,11]),"closed focused caller derivation population");
  const invoke=R.InvokeAfter.after,emit=R.EmitterAfter.after,wf=R.WorkflowAfter.after;
  check(W.schema==="heptatorch.outer13-signal-json.workflow-input.v1"&&W.status==="PENDING_ACTUAL_THIRTEEN_PROCESS_SOURCE"&&W.job===I.job&&W.job==="native"&&W.repository===I.repository&&W.branch===I.branch,"exact original actual-job contract");
  check(same(W.source_input,C.input.after)&&same(W.programs.source,C.program.after)&&same(W.programs.boundary,D.boundary_program),"complete new source/input/boundary pins");
  for(const [role,label]of [["wrapper","InvokeAfter"],["emitter","EmitterAfter"]])check(same(W.programs[role],D.routes.find(x=>x.role===label).after),"complete current caller pin "+role);
  const sorted=[...W.files].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  check(same(sorted,W.files)&&new Set(W.files.map(x=>x.path)).size===13&&W.files.length===W.file_count&&W.file_count===13&&W.files.filter(x=>x.path.endsWith(".py")).length===10&&W.python_count===10&&W.files.reduce((a,x)=>a+x.bytes,0)===W.file_bytes,"complete thirteen-file ten-Python population");
  for(const p of W.files)await whole(p);
  for(const p of [...Object.values(I.programs),I.complete_derivation,D.core_derivation,D.boundary_program,C.program.before])check(W.files.some(x=>same(x,p)),"complete runtime includes "+p.path);
  check(invoke.includes('workflow_input_path='+JSON.stringify(D.workflow_input.path))&&invoke.includes('compile(body,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)')&&invoke.includes('A.whole(root/row["pin"]["path"],row["pin"])[1]==row["fact"]'),"all complete runtime reads, compile and stopped physical stability");
  check(invoke.indexOf("boundary_first=boundary.run_source_boundary")<invoke.indexOf("receipt=outer.supervise_parent")&&invoke.indexOf("proof=reader.read_stopped_source")>invoke.indexOf("receipt=outer.supervise_parent")&&(invoke.match(/boundary\.read_source_boundary\(/g)||[]).length===2,"six boundary controls before all real process controls, two complete stopped reads");
  for(const s of ['receipt=outer.supervise_parent(command,scope/"outer-supervision-parent",600,cwd=root)','receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True','receipt["forced_cleanup"] is False and not receipt.get("timed_out",False)','receipt.get("running_descendants_after_cleanup",[])==[] and receipt.get("cleanup_errors",[])==[]','complete_readback=identity(raw),native_qualification_granted=False)'])
    check(invoke.includes(s),"whole original successful supervisor predicate "+s);
  const pairs=s=>[...s.matchAll(/\("([^"\n]+)", "([^"\n]+)"\)/g)].map(x=>[x[1],x[2]]);
  const prior=pairs(R.EmitterAfter.before),now=pairs(emit);
  check(prior.length===13&&now.length===21&&same(now.slice(0,13),prior),"all original static roles retain order plus eight complete new outputs");
  check(emit.includes("emitter.controls(scope)")&&emit.includes("if len(roles) != 47 or len({name for name, _ in roles}) != 47:")&&W.console_roles===47&&W.console_bytes_limit===2097152&&W.original_emitter_controls===2,"unchanged bounded emitter API and exact forty-seven roles");
  await whole(W.original_emitter);
  const sparse=wf.split("          sparse-checkout: |\n")[1].split("      - name:")[0].trim().split("\n").map(s=>s.trim().replace(/^\//,""));
  check(same(sparse,[...W.files.map(x=>x.path),D.workflow_input.path,W.workflow_path].sort())&&same(sparse,D.checkout_paths)&&sparse.length===15,"all fifteen exact current-SHA checkout paths");
  const blocks=wf.split("          sha256sum --check <<'PINS'\n").slice(1).map(x=>x.split("          PINS\n")[0].trim().split("\n").map(l=>l.trim().split(/\s+/)));
  check(blocks.length===2&&same(blocks[0],[...W.files,D.workflow_input].map(p=>[p.sha256,p.path]))&&same(blocks[1],[W.programs.emitter,W.original_emitter,W.programs.source].map(p=>[p.sha256,p.path])),"all current whole-file shell pin checks");
  for(const s of ['ref: $'+'{{ github.sha }}',"persist-credentials: false","contents: read","runs-on: ubuntu-24.04","    timeout-minutes: 25","        timeout-minutes: 13","        timeout-minutes: 5",'mkdir -m 700 "$scope/union" "$scope/mse4005" "$scope/common-source"',"          include-hidden-files: true","          compression-level: 0","/usr/bin/python3.12 -I -S -B "+W.programs.wrapper.path,"/usr/bin/python3.12 -I -S -B "+W.programs.emitter.path,"source_status=$?",'exit "$source_status"'])
    check(wf.includes(s),"exact focused workflow contract "+s);
  check((wf.match(/^      - name:/gm)||[]).length===5&&(wf.match(/        if: always\(\)/g)||[]).length===2&&!/schedule:|cron:|workflow_run:/.test(wf),"five original steps, always emission/artifact, no new schedule");
  const actual=JSON.parse(await whole(D.original_report)),observed=actual.controls.map((x,ordinal)=>({ordinal,name:x.name,status:x.status}));
  check(actual.status==="FAIL_ACTUAL_OUTER_PROCESS_TREE_SOURCE"&&actual.control_count===13&&same(observed,D.actual_original_observation.control_results)&&same(observed.filter(x=>x.status!=="PASS").map(x=>x.ordinal),[7]),"original twelve PASS and ordinal-seven failure preserved");
  const trace=actual.controls[7].complete_primary.complete_traceback;
  check(trace.includes("grouped_result")&&trace.includes("save")&&trace.includes("strict whole JSON-native SOURCE report readback"),"complete actual failure matches the strict persistence boundary");
  const finding=await whole(D.original_root_finding);check(finding.includes(D.original_report.blob_sha),"root finding binds complete original report");
  check(D.construction_scope.actual_CPython_execution===false&&D.construction_scope.actual_signals_or_processes===false&&D.construction_scope.actual_HIA===false&&D.construction_scope.actual_Torch===false&&D.construction_scope.numerical_qualification===false,"construction does not claim actual runtime results");
  return {schema:"heptatorch.outer13-signal-json.hosted-complete-review.v1",status:"PASS_COMPLETE_SOURCE_CONSTRUCTION_ONLY",derivation:input.derivation,core_derivation:D.core_derivation,checks,check_count:checks.length,complete_inputs:files,complete_input_count:files.length,complete_input_bytes:files.reduce((a,x)=>a+x.bytes,0),core_literals:2,input_operations:3,caller_literals:18,whole_unchanged_source_functions:35,original_controls:13,boundary_controls:6,runtime_files:13,runtime_Python:10,checkout_paths:15,original_failure:{report:D.original_report,status:actual.status,controls:observed,complete_primary_trace_identity:identity(trace)},actual_CPython_executed:false,actual_processes_started:false,actual_HIA:false,actual_Torch:false,numerical_qualification:false,performance_qualification:false};
}
