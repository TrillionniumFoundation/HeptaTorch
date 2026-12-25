return async function reviewLazyAdamStartupObserved(IO,H){
 const PACK={
  "capture": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1108/93df29251d9b73f8f7f43591db3a755884da1fcb/159978194339capture.json",
    "blob_sha": "e5ca9388f6d9178aef9b23e375d7a818e8dffaf0",
    "bytes": 13493,
    "sha256": "cddb353aa403d732535e590172fb0a473a957e79c1c9bd5fd261df7398469e83"
  },
  "decoder": {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  "strict_codec": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js",
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "workflow": {
    "blob_sha": "cbf9c17509715af95ecc650f371784f08a640662",
    "bytes": 214120,
    "path": ".github/workflows/hia-optimizer-lazy-adam-native-startup.yml",
    "sha256": "875bc2440314110775324db0d9229db9f354deb6a3b8b37962ede5225ff54ba2"
  },
  "driver": {
    "blob_sha": "ed1a1be3d987d8c01f4fefbe7af1cd78bf4dc4cd",
    "bytes": 87121,
    "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/run_optimizer_candidate.py",
    "sha256": "4a539e030344788043f95a22bfaa67dcf9201a752fb436d2f517bb484036e720"
  },
  "input": {
    "blob_sha": "cee02aaf48a6cb3bc6257586563699217c4b1bb2",
    "bytes": 68455,
    "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/complete-inputs.json",
    "sha256": "f0c41518a97fa1da41ca0cdea0f55d40f92d8388ee887f234fbb2f02005df2f4"
  },
  "output_prefix": "continuation/actual_collector_terminal_recovery_v1/actual-lazy-adam-startup-success-v1/"
};
 let checks=0;const checked=[],whole=[];
 function need(v,m){checks++;if(!v)throw Error("lazy-Adam-observed: "+m);checked.push(m);}
 const canon=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const equalID=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 async function read(pin){const raw=await IO.read(pin);need(equalID(H.identity(raw),pin),"whole UTF8 three identities "+pin.path);whole.push(pin);return raw;}
 const captureRaw=await read(PACK.capture),C=JSON.parse(captureRaw);
 need(C.run===51749285212&&C.job===159978194339&&C.head==="93df29251d9b73f8f7f43591db3a755884da1fcb","exact closed original startup run/job/head");
 need(C.log_GET_count===1&&C.maximum_log_GETs===1&&C.qualification_claimed===false,"single prior log capture without qualification");
 need(C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&C.observed_run_status==="completed","captured run/job success metadata");
 const manifestRaw=await read(C.terminal.manifest),M=JSON.parse(manifestRaw),intentRaw=await read(C.intent),intent=JSON.parse(intentRaw);
 need(same(M.parts,C.terminal.parts)&&equalID(M.whole_identity,C.terminal.identity),"whole terminal manifest and capture agree");
 need(M.whole_forward_join_verified===true&&M.partial_body_not_substituted===true,"complete terminal carrier scope");
 need(intent.run===C.run&&intent.job===C.job&&intent.head===C.head&&intent.repository==="TrillionniumFoundation/HeptaTorch","complete capture intent identities");
 need(intent.job_metadata.status==="completed"&&intent.job_metadata.conclusion==="success"&&intent.job_metadata.head_sha===C.head,"original complete job metadata");
 const step49=intent.job_metadata.steps.find(x=>x.number===49),step8=intent.job_metadata.steps.find(x=>x.number===8);
 need(step49&&step49.name==="Execute all original optimizer30 cases in two native processes and one fixed Torch process"&&step49.conclusion==="success","original optimizer30 step49 completed success");
 need(step8&&step8.conclusion==="success","original startup compile step8 completed success");
 const chunks=[];
 for(let start=0;start<M.parts.length;start+=4){
  const batch=M.parts.slice(start,start+4),results=await Promise.allSettled(batch.map(x=>IO.read(x.pin)));
  for(let i=0;i<results.length;i++){if(results[i].status!=="fulfilled")throw results[i].reason;const raw=results[i].value;need(equalID(H.identity(raw),batch[i].pin),"whole terminal part "+batch[i].ordinal);whole.push(batch[i].pin);chunks.push(raw);}
 }
 let offset=0;for(let i=0;i<M.parts.length;i++){const p=M.parts[i];need(p.ordinal===i&&p.byte_offset===offset,"contiguous original terminal part "+i);offset+=p.pin.bytes;}
 const terminal=chunks.join("");need(offset===C.terminal.identity.bytes&&equalID(H.identity(terminal),C.terminal.identity),"full twelve-part 4594853-byte terminal");
 const decoderRaw=await read(PACK.decoder),codecRaw=await read(PACK.strict_codec);
 const decoder=Function(decoderRaw+";return decoderFactory")()(H);
 const strict=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 const decoded=decoder.decode(terminal,"OPTIMIZER_LAZY_ADAM_NATIVE");
 need(decoded.rows.length===39&&decoded.binary.length===0&&decoded.indexes.length===13&&decoded.missing.length===1,"39 whole UTF8 13 index 1 missing and no binary");
 const frames=[],lines=terminal.split("\n");
 for(let i=0;i<lines.length;i++){
  const line=lines[i].replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
  const m=/^OPTIMIZER_LAZY_ADAM_NATIVE-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);if(!m)continue;
  const parsed=strict.parseBody(m[2]);frames.push({line:i+1,kind:m[1],value:parsed.value,unsafe_integer_lexemes:parsed.unsafe_integer_lexemes,raw:line});
 }
 const protocolRaw=frames.map(f=>f.raw+"\n").join(""),protocolBytes=H.identity(protocolRaw).bytes;
 need(protocolBytes===2061328&&protocolBytes<=2097152,"complete original shared 2MiB emission budget");
 const headers=frames.filter(f=>f.kind==="COMPLETE"),parts=frames.filter(f=>f.kind==="PART"),indexes=frames.filter(f=>f.kind==="INDEX_ONLY").map(f=>f.value),missing=frames.filter(f=>f.kind==="MISSING").map(f=>f.value);
 need(frames.length===146&&headers.length===39&&parts.length===93&&indexes.length===13&&missing.length===1,"complete original frame population");
 const allRoles=[...headers.map(f=>f.value.role),...indexes.map(x=>x.role),...missing.map(x=>x.role)];
 need(new Set(allRoles).size===53,"53 unique whole/index/missing roles");
 const rows=new Map(decoded.rows.map(r=>[r.role,r])),V={},unsafe={};
 for(const r of decoded.rows){
  if(r.raw.length===0)continue;
  if(r.role==="original-native-a-durable-phases"||r.role==="original-native-b-durable-phases"){
   need(r.raw.endsWith("\n"),"complete durable final newline "+r.role);
   const p=r.raw.slice(0,-1).split("\n").map(t=>strict.parseBody(t));V[r.role]=p.map(x=>x.value);unsafe[r.role]=p.flatMap((x,i)=>x.unsafe_integer_lexemes.map(y=>({event:i,...y})));continue;
  }
  if(["native-a-runner.stdout","native-b-runner.stdout","reference-runner.stdout"].includes(r.role))continue;
  const p=strict.parseBody(r.raw);V[r.role]=p.value;unsafe[r.role]=p.unsafe_integer_lexemes;
 }
 for(const row of indexes){need(row.complete_file_read===true&&row.complete_local_file_retained===true&&row.partial_payload_emitted===false&&row.console_bytes_limit===2097152,"original INDEX_ONLY semantics "+row.role);need(row.fact&&row.fact.identity&&Number.isSafeInteger(row.fact.identity.bytes),"exact original indexed identity "+row.role);}
 need(missing[0].role==="collector-outer-top-level-error.json"&&missing[0].complete_file_retained===false,"absent top-level-error report remains explicitly MISSING");
 const workflowRaw=await read(PACK.workflow),driverRaw=await read(PACK.driver),inputRaw=await read(PACK.input),I=strict.parseBody(inputRaw).value;
 need(I.population_count===30&&I.native_processes===2&&I.reference_processes===1&&I.supervisor_timeout_seconds===600,"original 30/two native/one reference/600 input");
 need(I.original_comparator_modified===false&&I.original_scenarios_modified===false&&I.original_names_guard_modified===false,"original numeric scenario and comparator guards");
 need(I.versioned_original30_comparisons_planned===90&&I.complete_original_raw_view_inverses_planned===12,"original planned 90 comparisons and 12 raw-view inverses");
 need(I.fixed_reference.wheel_source_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&I.fixed_reference.tag_source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","wheel and tag source remain distinct fixed origins");
 need(driverRaw.includes('jobs = [("reference", "a", interpreter), ("native", "a", native_python),')&&driverRaw.includes('("native", "b", native_python)]'),"complete original collector three worker route");
 need(driverRaw.includes('validate_child(context, row, value, process_dir, child_out, argv)')&&driverRaw.includes('validate_native_child(context, row, value, child_out)'),"original stopped worker readback calls retained");
 need(workflowRaw.includes("report['complete_versioned_original30_comparisons'] == 90")&&workflowRaw.includes("report['complete_original_raw_view_inverses'] == 12")&&workflowRaw.includes("len(strict['complete_original_return']) == 30"),"actual whole workflow post-validation preserves strict original 90/12/30");
 need(workflowRaw.includes('timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B -'),"actual separate post-validation 300-second command");
 const gate=V["current-complete-source-gate"],post=V["source-post-stdout"],compile=V["current-source-compile-receipt"];
 need(gate.status==="PASS_ACTUAL_LAZY_ADAM_BINDING_AND_ALL_ORIGINAL_SOURCE_GATES_ONLY"&&gate.actual_CPython===true&&gate.source_only===true&&gate.all_source_controls_reexecuted_in_this_job===true,"complete actual same-job SOURCE gate");
 for(const key of ["actual_HIA","actual_Runtime_constructed","actual_Tensor_operations","actual_Torch","actual_native","numerical_qualification_transferred","old_failure_reclassified","primary_present"])need(gate[key]===false,"SOURCE no native qualification "+key);
 const gateCounts={compiled_python:68,declared_input_files:117,original_core_functions:4005,original_native_definitions:4033,current_binding_SOURCE_controls:17,original_boundary_SOURCE_controls:32,original_lazy_state_SOURCE_controls:20,original_observation_admission_controls:17,original_phase_SOURCE_controls:18,original_phase_emitter_controls:2,original_phase_marker_failure_controls:2,original_recursive_SOURCE_controls:35,actual_supervised_smoke_processes:1};
 for(const [k,n]of Object.entries(gateCounts))need(gate[k]===n,"complete gate declared count "+k);
 need(same(gate.current_driver,PACK.driver)&&same(gate.current_numeric_input,PACK.input),"actual source admission exact execution driver and input");
 need(same(gate.original30_case_names,I.expected_case_names)&&I.expected_case_names.length===30,"complete fixed original case-name population");
 need(same(gate,post.whole_current_source_gate),"later pure SOURCE readback entire gate value identical");
 need(post.status==="PASS_LAZY_ADAM_ORIGINAL_SOURCE_AND_CURRENT_BINDING_ONLY"&&post.actual_native===false&&post.actual_Torch===false&&post.numerical_qualification_granted===false&&post.original90_comparisons_preserved===true,"independent source read retains limited scope");
 for(const [role,n]of [["current-binding17-source-controls",17],["unchanged-lazy20-source-controls",20],["actual-phase-source-controls",18]]){
  const v=V[role],checks=v.checks||v.tests;need(v.actual_CPython===true&&v.actual_native===false&&v.actual_Torch===false&&v.source_only===true&&v.primary_present===false&&same(v.complete_retention_errors,[]),"complete source control successful limited scope "+role);
  need(checks.length===n&&checks.every(x=>x.status==="PASS"),"all recorded existing source controls "+role);
 }
 need(equalID(rows.get("current-binding17-source-controls").identity,gate.complete_current_bindings.binding_report.identity)&&equalID(rows.get("unchanged-lazy20-source-controls").identity,gate.complete_current_bindings.lazy_state_report.identity),"whole SOURCE subreports match entire gate references");
 need(compile.status==="PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY"&&compile.actual_CPython===true&&compile.HIA_compiler_executed===false&&compile.native_executed===false&&compile.primary_present===false,"whole Python startup compile report only");
 need(same(compile.exact_current_workflow,PACK.workflow),"full compile receipt exact actual workflow identity");
 need(compile.complete_files.length===574&&compile.complete_python_compiles.length===616&&compile.complete_embedded_python_compiles.length===40&&compile.complete_inline_command_compiles.length===4&&compile.complete_shell_syntax_controls.length===0,"complete startup compile population");
 const checkouts={};for(const r of compile.complete_python_compiles){need(equalID(r.physical.identity,r.pin),"entire compiled Python physical file identity "+r.pin.path);checkouts[r.checkout]=(checkouts[r.checkout]||0)+1;}
 need(same(Object.values(checkouts).sort(),[308,308]),"308 Python files in each of two exact checkouts");
 for(const role of ["source-launch-status","source-post-status","current-source-compile-launch"]){need(V[role].exit_code===0,"recorded complete original launch exit0 "+role);}
 need(V["source-launch-status"].deadline_seconds===1500&&V["source-post-status"].deadline_seconds===90&&V["current-source-compile-launch"].deadline_seconds===600,"original SOURCE launch/read/compile limits");
 for(const role of ["source-stderr","source-post-stderr","current-source-activation-stderr","current-complete-source-gate-stderr","current-source-compile-stderr","current-source-compile-stdout","collector-collector.stderr","collector-post-validation.stderr"]){need(rows.get(role).raw==="","entire successful empty stream "+role);}
 const processRows=[],pids=[];
 for(const label of ["reference","native-a","native-b"]){
  const v=V[label+"-runner.json"],out=rows.get(label+"-runner.stdout"),err=rows.get(label+"-runner.stderr");
  need(v.started===true&&v.exit_code===0&&v.timeout_seconds===600&&v.elapsed_seconds>0&&v.elapsed_seconds<600,"original child normal exit within fixed600 "+label);
  need(v.forced_cleanup===false&&same(v.cleanup_errors,[])&&same(v.running_descendants_after_cleanup,[])&&same(v.terminated_process_groups,[]),"original stopped cleanup fields "+label);
  need(v.stdout_EOF===true&&v.stderr_EOF===true&&v.stdout_bytes===out.identity.bytes&&v.stdout_sha256===out.identity.sha256&&v.stderr_bytes===err.identity.bytes&&v.stderr_sha256===err.identity.sha256,"full actual child stdout stderr and EOF "+label);
  need(err.raw==="","complete child empty stderr "+label);
  const isNative=label!=="reference";
  need(same(v.argv.slice(1,isNative?4:3),isNative?["-I","-S","-B"]:["-I","-B"]),"real reference/native flag domain "+label);
  need(v.argv.includes(PACK.input.sha256)&&v.argv.some(x=>x.endsWith("/"+PACK.driver.path)),"whole actual child fixed driver and input "+label);
  need(out.raw===(isNative?"PASS_COMPLETE_UNIFIED_OPTIMIZER_NATIVE\n":"PASS_COMPLETE_UNIFIED_OPTIMIZER_FIXED_REFERENCE\n"),"original exact complete success line "+label);
  pids.push(v.pid);processRows.push({label,receipt:rows.get(label+"-runner.json").identity,argv:v.argv,pid:v.pid,elapsed_seconds:v.elapsed_seconds,timeout_seconds:v.timeout_seconds,exit_code:v.exit_code,stdout:out.identity,stderr:err.identity,stdout_EOF:true,stderr_EOF:true,running_descendants_after_cleanup:[],forced_cleanup:false});
 }
 need(new Set(pids).size===3,"three distinct original process identities");
 const phases=[];
 for(const side of ["a","b"]){
  const role="original-native-"+side+"-durable-phases",events=V[role],runner=V["native-"+side+"-runner.json"];
  need(events.length===126&&events[0].kind==="started"&&events.at(-1).kind==="terminal"&&events.at(-1).data.success===true,"whole 126-event terminal native sequence "+side);
  let last=-1;for(let i=0;i<events.length;i++){const e=events[i];need(e.sequence===i&&e.pid===runner.pid&&e.execution_kind==="ACTUAL_NATIVE_CHILD_PHASES"&&e.monotonic_ns>=last,"complete native event order and actual PID "+side+":"+i);last=e.monotonic_ns;}
  need(events[0].data.cases===30&&events[0].data.owners===4&&events[0].data.original_assertions_changed===false&&events[0].data.supervisor_timeout_seconds===600,"original complete native event declaration "+side);
  for(const kind of ["case-begin","case-saved","case-end"]){const selected=events.filter(e=>e.kind===kind);need(selected.length===30,"30 events "+side+":"+kind);for(let i=0;i<30;i++)need(selected[i].data.ordinal===i&&selected[i].data.name===I.expected_case_names[i],"original case-name and ordinal "+side+":"+kind+":"+i);}
  for(const kind of ["owner-begin","owner-end"]){const selected=events.filter(e=>e.kind===kind);need(selected.length===4&&same(selected.map(e=>e.data.ordinal),[0,1,2,3]),"original four Owner lifecycle events "+side+":"+kind);}
  const begins=events.filter(e=>e.kind==="phase-begin"),ends=events.filter(e=>e.kind==="phase-end");
  need(begins.length===13&&ends.length===13,"all13 original native lifecycle phases "+side);
  for(let i=0;i<13;i++)need(begins[i].data.ordinal===i&&ends[i].data.ordinal===i&&begins[i].data.phase===ends[i].data.phase&&ends[i].data.outcome==="returned"&&ends[i].data.exception===null,"whole phase completed "+side+":"+i);
  phases.push({side,identity:rows.get(role).identity,events:126,actual_pid:runner.pid,all30_case_names:I.expected_case_names,case_begin:30,case_saved:30,case_end:30,owner_begin:4,owner_end:4,phases:ends.map(x=>x.data),terminal_success:true,raw_case_values_for_all30_not_embedded_in_events:true});
 }
 const outer=V["collector-outer-receipt.json"],progress=V["collector-phase-progress.json"];
 need(same(outer,progress),"complete outer final progress and receipt values equal");
 need(outer.status==="PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"&&outer.exit_code===0&&outer.started===true&&outer.timed_out===false&&outer.forced_cleanup===false&&outer.stream_writer_tree_quiescent===true,"whole collector normal stopped execution");
 need(outer.capture==="direct-regular-files"&&outer.pipe_EOF_assertion_applicable===false,"original outer regular-file capture, no fabricated pipe EOF");
 need(same(outer.fixed_limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60})&&outer.elapsed_seconds<3690,"original outer limits and observed elapsed");
 need(same(outer.running_descendants_after_cleanup,[])&&same(outer.complete_cleanup_errors,[])&&same(outer.complete_original_cleanup_errors,[])&&outer.complete_primary===null,"whole original collector stopped/cleanup/primary fields");
 const seal=outer.complete_stream_sealing,sealV=seal.complete_manifest.value,sealP=seal.complete_process;
 need(seal.status==="COMPLETE_ORIGINAL_RAW_STREAMS"&&seal.complete_error===null&&sealV.raw_bytes_changed===false&&sealV.status==="COMPLETE_ORIGINAL_RAW_STREAMS","complete actual stopped stream sealing record");
 need(sealP.exit_code===0&&sealP.timed_out===false&&sealP.forced_cleanup===false&&same(sealP.running_descendants_after_cleanup,[])&&same(sealP.complete_cleanup_errors,[]),"original sealing subprocess stop evidence");
 const indexByRole=new Map(indexes.map(x=>[x.role,x]));
 need(equalID(sealV.complete_streams.stdout.identity,indexByRole.get("collector-collector.stdout").fact.identity)&&equalID(sealV.complete_streams.stderr.identity,rows.get("collector-collector.stderr").identity),"whole recorded stream identities agree with indexed stdout and complete stderr");
 const postStatus=V["collector-post-validation-status.json"],postValue=V["collector-post-validation.stdout"];
 need(postStatus.status==="POST_VALIDATION_RETURNED_SUCCESS"&&postStatus.exit_code===0&&postStatus.timeout_exit_124===false&&postStatus.deadline_seconds===300&&postStatus.kill_after_seconds===30,"complete independent original post-validation process returned");
 need(postStatus.original_validation_body_unchanged===false&&postStatus.explicit_versioned_observation_contract_bound===true&&postStatus.original_numeric_population_and_backend_guards_unchanged===true,"explicit original versioned observation validation identity boundary");
 need(postValue.status==="PASS_FINITE_VERSIONED_CANDIDATE_OPTIMIZER30_TWO_COLD_AND_FIXED_TORCH_ONLY"&&postValue.actual_versioned_original30_comparisons===90&&postValue.complete_original_raw_view_inverses===12&&postValue.actual_native_processes===2&&postValue.actual_fixed_Torch_processes===1&&postValue.actual_original_Tensor_Owners===8&&postValue.full_Optimizer_qualified===false&&postValue.historical_failure_reclassified===false,"whole recorded finite comparison outcome remains limited");
 const tensorKeys=["dtype","shape","strides","offset","numel","logical_hex","version","requires_grad","leaf"];
 function projectCaseFacts(x){if(!x||typeof x!=="object")return x;if(Array.isArray(x))return x.map(projectCaseFacts);if(typeof x.logical_hex==="string"&&typeof x.dtype==="string"){const out={};for(const k of tensorKeys){need(Object.prototype.hasOwnProperty.call(x,k),"captured tensor common field "+k);out[k]=x[k];}return out;}return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,projectCaseFacts(v)]));}
 const caseRows=[];
 for(const label of ["native-a","native-b","reference"]){
  const role=label+"-complete-original-case27",v=V[role];
  need(v.id===I.expected_case_names[27]&&v.id==="typed-mixed-ordered-failure"&&v.status==="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"&&v.full_Optimizer_qualified===false,"complete retained original case27 identity "+label);
  need(v.assertions.length===2&&v.assertions.every(x=>x.passed===true)&&v.errors.length===1&&v.errors[0].type==="KeyError"&&v.errors[0].text==="'lr'","complete retained original case27 assertions/error "+label);
  caseRows.push({label,identity:rows.get(role).identity,id:v.id,status:v.status,assertions:v.assertions,errors:v.errors,common_observed_facts:projectCaseFacts(v.facts)});
 }
 need(same(caseRows[0].common_observed_facts,caseRows[1].common_observed_facts)&&same(caseRows[0].common_observed_facts,caseRows[2].common_observed_facts),"all retained case27 tensor numerical/state/version common fields equal across three actual outputs");
 const wholeFilePins=decoded.rows.map(r=>({role:r.role,identity:r.identity,parts:r.part_count,retained_path:PACK.output_prefix+"decoded/"+r.role+(r.role.endsWith(".json")?"":r.role.includes("durable-phases")?".ndjson":r.role.includes("stdout")||r.role.includes("stderr")?".txt":".json")}));
 const unsafeCounts=Object.fromEntries(Object.entries(unsafe).filter(([,v])=>v.length).map(([k,v])=>[k,v.length]));
 return {
  schema:"heptatorch.actual-lazy-adam-startup-observed-review.v1",
  status:"COMPLETE_CAPTURE_REVIEW_WITH_EXPLICIT_PARTIAL_NUMERIC_COVERAGE",
  capture:PACK.capture,terminal:C.terminal.identity,terminal_manifest:C.terminal.manifest,original_job_metadata:intent.job_metadata,checked_original_sources:{workflow:PACK.workflow,driver:PACK.driver,input:PACK.input},
  checks,complete_checks:checked,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_inputs:whole,
  capture_coverage:{marker:"OPTIMIZER_LAZY_ADAM_NATIVE",frames:146,complete_UTF8:39,complete_binary:0,index_only:13,missing:1,complete_raw_bytes:decoded.rows.reduce((n,r)=>n+r.identity.bytes,0),emission_bytes:protocolBytes,original_limit:2097152,complete_files:wholeFilePins,indexes,missing_files:missing,unsafe_integer_lexeme_counts:unsafeCounts,all_index_integer_lexemes:frames.flatMap(f=>f.unsafe_integer_lexemes.map(x=>({line:f.line,kind:f.kind,role:f.value.role,...x}))),all_captured_complete_raw_bodies_retained:true},
  startup:{step8,receipt:rows.get("current-source-compile-receipt").identity,all574_declared_file_records_present:true,compiled_python:616,checkouts,embedded_Python:40,inline_Python:4,complete_python_startup_pass_recorded:true,HIA_compile_or_runtime_not_claimed_by_this_receipt:true},
  SOURCE:{complete_gate:rows.get("current-complete-source-gate").identity,complete_later_readback:rows.get("source-post-stdout").identity,whole_gate_values_identical:true,counts:gateCounts,binding17:rows.get("current-binding17-source-controls").identity,lazy20:rows.get("unchanged-lazy20-source-controls").identity,phase18:rows.get("actual-phase-source-controls").identity,original35_and_boundary32_bodies_are_INDEX_ONLY:true,complete_parent_SOURCE_report_is_INDEX_ONLY:true,qualification_transferred:false},
  native_processes_and_reference:processRows,native_durable_phases:phases,collector:{receipt:rows.get("collector-outer-receipt.json").identity,original_limits:outer.fixed_limits,elapsed_seconds:outer.elapsed_seconds,exit_code:0,stream_writer_tree_quiescent:true,full_original_stdout_is_INDEX_ONLY:true,stdout_declared_identity:indexByRole.get("collector-collector.stdout").fact.identity,stopped_stream_sealing:seal,post_validation_status:postStatus,post_validation_outcome:postValue},
  case27:{three_complete_outputs:caseRows,common_tensor_fields:tensorKeys,full_common_observed_facts_equal:true,original_versioned90_comparator_not_reexecuted:true,other29_case_bodies_not_captured_in_fixed_roles:true},
  reference_scope:{fixed_input_reference:I.fixed_reference,reference_interpreter_is_separate_site_enabled:true,actual_reference_package_readback_is_INDEX_ONLY:true,exact31a_SOURCE_built_oracle_qualification:false},
  boundaries:{only_previously_captured_Git_objects_read:true,new_Actions_log_or_artifact_requests:0,no_new_CPython_or_native_execution:true,no_new_test_population:true,no_current_SOURCE_aggregate_replay:true,no_ref_mutation:true,recorded_original90_success_is_distinct_from_independent_replay:true,independent_all90_numeric_replay_completed:false,full_native_Owner_journal_bodies_not_whole_captured:true,indexed_or_missing_files_not_reconstructed:true,full_Optimizer_qualified:false,qualification_transferred_to_main86_or_any_other_profile:false}
 };
}