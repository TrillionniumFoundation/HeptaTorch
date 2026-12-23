function deriveCollectorOuterEvidence(I,B,H){
"use strict";
const checks=[];
function need(ok,name){checks.push({name,passed:!!ok});if(!ok)throw new Error(name);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function pinIdentity(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p){const s=B[p.blob_sha];need(typeof s==="string","complete source available "+p.path);need(eq(H.identity(s),pinIdentity(p)),"whole three identities "+p.path);return s;}
function body(raw,name){
 const marks=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[\s(:]/gm)];
 const matches=marks.filter(x=>x[1]===name);need(matches.length===1,"one original complete definition "+name);
 const m=matches[0],index=marks.indexOf(m),end=index+1<marks.length?marks[index+1].index:raw.length;
 return {offset:H.utf8(raw.slice(0,m.index)).length,text:raw.slice(m.index,end)};
}
need(I.schema==="heptatorch.collector.outer-supervision.evidence-input.v1","fixed evidence schema");
const raw={};for(const [key,p]of Object.entries(I.sources))raw[key]=read(p);
const wrapper=read(I.wrapper),controls=read(I.controls),runtimeRaw=read(I.runtime_input);
const runtime=JSON.parse(runtimeRaw),source=JSON.parse(read(I.source_input)),workflow=read(I.workflow);
need(runtime.schema==="heptatorch.collector.outer-supervision.fixed-input.v1","runtime schema");
need(eq(runtime.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),"fixed 3600/30/60 budgets");
need(eq(runtime.wrapper,I.wrapper),"runtime own complete source binding");
need(eq(runtime.original_process,I.sources.supervisor),"runtime exact original donor binding");
need(runtime.collectors.length===4,"four unchanged initial production collectors");
const audit=JSON.parse(read(I.collector_audit));
for(const row of runtime.collectors){
 const original=audit.entries.find(x=>x.key===row.key);
 need(!!original&&eq(original.driver,row.driver)&&eq(original.fixture,row.fixture),"original collector and fixture untouched "+row.key);
 read(row.driver);read(row.fixture);
 need(row.fixture_argument===(row.key==="optimizer629f"?"--input-sha256":"--fixture-sha256"),"actual fixture hash CLI "+row.key);
 need(row.fixture_path_argument===(row.key==="optimizer629f"?"--input":null),"actual fixture path CLI "+row.key);
}
need(source.files.length===12&&new Set(source.files.map(x=>x.path)).size===12,"twelve unique SOURCE runtime inputs");
for(const p of source.files)read(p);
need(eq(source.runtime_input,I.runtime_input)&&eq(source.program,I.controls),"SOURCE caller binds final runtime and controls");
need(source.controlled_process_cases===12,"twelve actual controls declared");
need((controls.match(/^\s+check\("/gm)||[]).length===12,"twelve distinct implemented control invocations");
const requiredNames=["actual-binary-streams-environment-and-no-console","actual-nonzero-with-original-progress",
 "actual-deadline-preserves-progress","actual-fast-parent-and-nested-session-orphan",
 "actual-separate-quiet-stream-seal","actual-two-megabyte-stream-and-empty-stderr",
 "fresh-output-refusal-is-nondestructive","actual-production-cli-rejects-wrong-fixed-input"];
for(const name of requiredNames)need(controls.includes('check("'+name+'"'),"implemented SOURCE control "+name);
need(!/\bprint\s*\(/.test(wrapper),"no outer live print");
need(!wrapper.includes("stdout=subprocess.PIPE")&&!wrapper.includes("stderr=subprocess.PIPE"),"no outer console stream pipes");
need(wrapper.includes("stdout=stdout, stderr=stderr, start_new_session=True"),"actual direct files and new session");
need(wrapper.includes('exec(compile(raw, str(path), "exec"), module.__dict__)'),"complete original module execution");
need(!/^class ProcessTree\b/m.test(wrapper),"no replacement original ProcessTree class");
need(wrapper.includes("tree = process.ProcessTree(child.pid)")&&wrapper.includes("tree.stop()"),"original ProcessTree class and stop are actual calls");
need(wrapper.includes("library.prctl(36, 1, 0, 0, 0)")&&wrapper.includes("library.prctl(37, ctypes.byref(actual), 0, 0, 0)"),"set and verify Linux subreaper");
need(wrapper.includes('if row["ppid"] == os.getpid()')&&wrapper.includes('row["session"] != os.getsid(0)'),"kernel-parent and own-session adoption boundary");
need(wrapper.includes('old["start_ticks"] == row["start_ticks"]'),"adopted PID reuse refused");
need(wrapper.includes("signal.setitimer(signal.ITIMER_REAL, seconds)"),"phase wall-clock alarm");
need(wrapper.includes("complete_original_cleanup_errors=tree.cleanup_errors"),"original cleanup error facts retained");
need(wrapper.includes('receipt["running_descendants_after_cleanup"] == []'),"no remaining descendants success condition");
need(wrapper.includes('and receipt["complete_primary"] is None and not receipt["forced_cleanup"]'),"no forced cleanup or primary error counted successful");
need(wrapper.includes('with deadline(LIMITS["execution_seconds"], "outer-input-preflight")'),"preflight within execution budget");
need(wrapper.includes('CREATED_OUTPUT = out')&&wrapper.includes('phase="fixed-input-preflight", status="ENTERED"'),"durable entered state before fixed-input load");
need(wrapper.includes('precreated=True')&&wrapper.includes('CREATED_OUTPUT == output'),"only this invocation can continue its fresh output");
need(wrapper.includes('copy_sources(output, sources)')&&wrapper.includes('"original-current-runtime-process.py", donor_raw, donor_fact'),"three full execution sources retained inside original scope");
need(wrapper.includes('remaining - 11, 9, phase="complete-stream-seal"'),"quiet sealer execution and cleanup share fixed seal budget");
need(wrapper.includes('LIMITS["seal_seconds"] - 2')&&wrapper.includes('with deadline(remaining, "outer-final-small-receipt")'),"final receipt inside fixed seal budget");
need(wrapper.includes('raw = stream.read(1048576)')&&wrapper.includes('total == before["st_size"]'),"complete bounded-memory stream EOF hashing");
need(wrapper.includes("os.fsync(stream.fileno())"),"actual file durability checks remain");
need(wrapper.includes('and seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS"'),"no success without complete raw stream seal");
need(wrapper.includes('ERROR_FILE_NAME = "seal-worker-error.json"')&&wrapper.includes('result["complete_worker_error"]'),"sealer original exception preserved");
need(wrapper.includes("os._exit(exit_code)")&&!wrapper.includes("sys.stdout.write"),"no final Python console flush");
need(workflow.includes(I.runtime_input.sha256)&&workflow.includes(JSON.stringify(I.source_input)),"SOURCE workflow exact fixed bindings");
need((workflow.match(/^      - name:/gm)||[]).length===6,"six SOURCE workflow steps");
need(workflow.includes("timeout --signal=TERM --kill-after=10s 180s"),"actual controlled-process test finite outer bound");
need(workflow.includes("actual_native\"] is False")&&workflow.includes("actual_Torch\"] is False"),"SOURCE report qualification boundary");
const selected={supervisor:["process_row","process_table","ProcessTree","execute"],
 common:["whole","write_bytes","Inputs"],process_common:["check_process"],
 private_boundary:["read"],custody:["wheel_anchor","immutable_members","read_wheel_entities"],
 "driver:arg50f":["collect"],"driver:mean100_50f":["collect"],
 "driver:mean151":["collect"],"driver:optimizer629f":["execute_process","collect"]};
const basis=[];
for(const [key,names]of Object.entries(selected))for(const name of names){
 const f=body(raw[key],name);
 basis.push({source:I.sources[key],name,offset:f.offset,identity:H.identity(f.text),complete_original_body:f.text});
}
const supervisor=raw.supervisor;
need(supervisor.includes("console.buffer.write(raw); console.buffer.flush()"),"original synchronous console I/O is real");
need(supervisor.includes("deadline = started + timeout_seconds"),"original child timeout is local to execute");
need(supervisor.includes("signal.pidfd_send_signal(descriptor, wanted)"),"original signal uses pidfd");
need(supervisor.includes("now['start_ticks'] != row['start_ticks']"),"original starttime authority retained");
need(raw.process_common.includes('if channel=="stderr":need(data==b"","complete strict empty stderr")'),"original stderr-empty predicate remains");
for(const key of ["driver:arg50f","driver:mean100_50f","driver:mean151"]){
 need(raw[key].includes("supervisor.execute(argv,directory,600,cwd=root)"),"original child600 remains "+key);
 need(raw[key].includes('env["inputs"].finish()')&&raw[key].includes("emit_complete_json("),"actual final parent readback/emission "+key);
}
need(raw["driver:optimizer629f"].includes('supervisor.execute(argv, directory, 600, cwd=context["root"])'),"original optimizer child600 remains");
need(raw["driver:optimizer629f"].includes('for path in sorted(out.rglob("*"))'),"actual optimizer final complete scope readback");
need(raw.private_boundary.includes("custody.read_wheel_entities"),"actual parent private wheel reader call");
let after=wrapper;const edits=I.preflight_edits;
need(edits.length===4,"four exact unpublished diagnostic refinements");
for(let n=edits.length-1;n>=0;n--){const e=edits[n];need(after.slice(e.offset,e.offset+e.after.length)===e.after,"preflight inverse exact "+n);after=after.slice(0,e.offset)+e.before+after.slice(e.offset+e.after.length);}
need(eq(H.identity(after),pinIdentity(I.unpublished_before_wrapper)),"whole inverse to unpublished prior wrapper");
let forward=after;
for(const [n,e]of edits.entries()){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"preflight forward exact "+n);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
need(forward===wrapper,"whole preflight forward restores final source");
return {schema:"heptatorch.collector.outer-supervision.complete-source-evidence.v1",
 status:"PASS_FINITE_SOURCE_BINDINGS_ONLY_PENDING_ACTUAL_CPYTHON_CONTROLS",
 checks,checks_passed:checks.length,complete_runtime_input:runtime,
 final_outputs:{wrapper:I.wrapper,runtime_input:I.runtime_input,controls:I.controls,source_input:I.source_input,workflow:I.workflow},
 complete_original_basis_functions:basis,
 complete_preflight_refinement:{before_pin:I.unpublished_before_wrapper,before_body:after,after_pin:I.wrapper,after_body:wrapper,edits,inverse_equals_complete_before:true},
 complete_controls_source:controls,
 finding:"Original parent readback, custody scans, report serialization and console forwarding are outside the three original child timers. No historical cancellation cause is inferred.",
 fixed_budget_rationale:"3600 seconds for the unchanged original collector, including preflight: three original 600-second children plus 1800 seconds for original parent work. Independent cleanup30 and full raw-stream sealing60.",
 stream_claim:"Complete raw files are retained. Full stream identities and success require actual stable EOF/readback within the seal budget. No raw data is synthesized, truncated, normalized, or used to bypass original gates.",
 lifecycle_claim:"Original ProcessTree methods are loaded from the whole fixed donor. The only additional discovery authority is a kernel-reparented child of the fresh wrapper, bound to its exact start_ticks and outside the wrapper session.",
 validation:{hosted_JS_finite_checks:true,CPython_executed:false,controlled_child_processes_executed:false,native_executed:false,Torch_executed:false,full_PyTorch_qualification:false},
 deployment_boundary:"SOURCE12 must execute before any actual process-cleanup success is claimed. Original four collector scripts, fixtures, case populations, child600 limits, private11 custody and numeric predicates are unchanged."};
}
