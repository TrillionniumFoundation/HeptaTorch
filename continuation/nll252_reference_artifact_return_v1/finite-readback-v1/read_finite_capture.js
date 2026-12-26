function createNLLReferenceArtifactFiniteReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("nll-reference-artifact-finite-readback: "+m);}
function object(x){return !!x&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(Object.is(a,b))return true;
 if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(v,k){return object(v)&&same(Object.keys(v).sort(),k.slice().sort());}
function id(v){need(object(v)&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"whole three identity");return Object.fromEntries(IDS.map(k=>[k,v[k]]));}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function rawBody(raw,kind,source,extra={}){need(typeof raw==="string","whole UTF8 raw");return {kind,availability:"COMPLETE_VERIFIED_UTF8",identity:H.identity(raw),raw,source,original_body_reencoded:false,...extra};}
async function whole(IO,p,reads,limit=JSON_LIMIT){
 id(p);need(typeof p.path==="string"&&p.bytes<=limit,"physical path and complete read bound; no clipping");
 const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),p),"physical whole UTF8 three identities");
 reads.push({path:p.path,...id(p)});return raw;
}
async function carrier(IO,c,path,limit,reads,J){
 id(c.identity);need(c.identity.bytes<=limit,"whole carrier resource bound");
 if(c.storage==="whole-file"){
  need(keys(c,["identity","storage","pin"])&&c.pin.path===path&&eq(c.pin,c.identity),"original whole-file carrier");
  return await whole(IO,c.pin,reads,limit);
 }
 need(c.storage==="complete-UTF8-parts"&&keys(c,["identity","storage","manifest","parts"])&&Array.isArray(c.parts)&&c.parts.length>0&&c.parts.length<=Math.ceil(limit/400000)+1&&c.manifest.path===path+".complete-manifest.json","complete physical parts");
 const m=J.parseBody(await whole(IO,c.manifest,reads)).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&m.logical_path===path&&eq(m.whole_identity,c.identity)&&same(m.parts,c.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"exact complete manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<c.parts.length;n++){
  const p=c.parts[n];
  need(keys(p,["ordinal","byte_offset","pin"])&&p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000&&p.pin.path===path+".parts/"+String(n).padStart(4,"0")+".txt"&&!seen.has(p.pin.path),"ordered unique full parts");
  seen.add(p.pin.path);chunks.push(await whole(IO,p.pin,reads,400000));offset+=p.pin.bytes;
 }
 const raw=chunks.join("");need(offset===c.identity.bytes&&eq(H.identity(raw),c.identity),"whole forward join");return raw;
}
function scan(raw,J,names){
 const lines=[],documents=[],errors=[],methods=[],summaries=[],oks=[],fails=[];
 let cursor=0,offset=0,depth=0,unmatched=0,excluded=0,command=false;
 for(const original of raw.match(/[^\n]*\n|[^\n]+$/g)||[]){
  const ordinal=lines.length,start=cursor,startByte=offset;
  cursor+=original.length;offset+=H.utf8(original).length;
  const eol=original.endsWith("\r\n")?"\r\n":original.endsWith("\n")?"\n":"";
  const core=eol?original.slice(0,-eol.length):original;
  const timestamp=/^(?:\ufeff)?\d{4}-\d\d-\d\dT\S+Z /.exec(core);
  const payload=core.slice(timestamp?timestamp[0].length:0),semantic=payload.replace(/\x1b\[[0-9;]*m/g,"");
  const line={ordinal,start_utf16:start,end_utf16:cursor,byte_offset:startByte,bytes:offset-startByte,original,payload,eol};
  lines.push(line);
  if(/^##\[group\]/.test(semantic)){depth++;excluded++;continue;}
  if(/^##\[endgroup\]/.test(semantic)){if(depth)depth--;else unmatched++;excluded++;continue;}
  if(depth){excluded++;if(semantic.includes("timeout --signal=TERM --kill-after=10s 120s python3.12 -I -S -B"))command=true;continue;}
  for(const name of names){
   const p=name+" (__main__.TinyFixtures."+name+") ... ";
   if(semantic.startsWith(p))methods.push({name,suffix:semantic.slice(p.length),line:ordinal});
  }
  const summary=/^Ran ([0-9]+) tests? in ([0-9]+(?:\.[0-9]+)?)s$/.exec(semantic);
  if(summary)summaries.push({tests:Number(summary[1]),elapsed_seconds_lexeme:summary[2],line:ordinal});
  if(semantic==="OK")oks.push(ordinal);
  if(/^FAILED(?: \(|$)/.test(semantic))fails.push(ordinal);
  // GitHub script/group echo is excluded BEFORE a JSON candidate is considered.
  if(payload.startsWith("{")&&payload.endsWith("}")){
   if(H.utf8(payload).length>JSON_LIMIT){errors.push({line:ordinal,kind:"OVERSIZED_JSON"});continue;}
   try{const p=J.parseBody(payload);documents.push({line:ordinal,raw:payload+eol,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
  }
 }
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return {lines,documents,errors,methods,summaries,oks,fails,open_groups:depth,unmatched_group_ends:unmatched,excluded_echo_lines:excluded,expected_command_echo_seen:command};
}
function unique(s,predicate){const all=s.documents.filter(d=>predicate(d.value));return {count:all.length,document:all.length===1?all[0]:null,lines:all.map(x=>x.line)};}
function finite(v,names,sourcePins){
 if(!object(v))return {present:false,pass:false};
 const expected=["schema","status","tests_run","expected_tests","methods","failures","errors","skipped",
  "expected_failures","unexpected_successes","source_pins","real_network_calls","real_archive_downloads",
  "real_reference_or_native_execution","old_entry_calls","production_input_remains_unbound"];
 const gates={
  exact_fields:keys(v,expected),schema:v.schema==="heptatorch.nll252.fixed-reference-artifact-return.finite.v1",
  reported_pass:v.status==="PASS_TWELVE_PRIVATE_STORAGE_FIXTURES",
  count:v.tests_run===12&&v.expected_tests===12,names:same(v.methods,names),
  source_pins:same(v.source_pins,sourcePins),
  bad_counters_zero:["failures","errors","skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  no_real_network:Object.is(v.real_network_calls,0),
  no_real_archive_download:Object.is(v.real_archive_downloads,0),
  no_reference_or_native:v.real_reference_or_native_execution===false,
  no_old_entry:Object.is(v.old_entry_calls,0),
  production_unbound:v.production_input_remains_unbound===true};
 return {present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function","only immutable caller IO; no Actions/log/artifact client");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema==="heptatorch.nll252.reference-artifact.finite-readback.input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec,"unbound preparation cannot read a capture");
 const T=I.target,S=I.capture_spec;
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===".github/workflows/hia-nll252-reference-artifact-return-finite-tests.yml"&&T.job_name==="reference-artifact-finite"&&T.workflow_name==="HIA NLL252 reference artifact twelve finite storage tests","exact fixed artifact finite-only target");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.source_runtime_file_count===4&&I.source_runtime_bytes===168160&&I.source_python_file_count===3&&I.expected_method_count===12&&I.independent_preflight_packet_expected===false&&Array.isArray(I.expected_methods)&&I.expected_methods.length===12&&new Set(I.expected_methods).size===12&&same(I.strict_json_codec,CODEC),"fixed body bounds, actual four-source population and no invented preflight packet");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema==="heptatorch.nll252-reference-artifact-return-finite.registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&R.activation.commit===T.head_sha&&same(R.source_input,I.source_candidate_input)&&same(R.source_program,I.source_program)&&same(R.finite_test_program,I.finite_tests)&&same(R.source_packet_donor,I.packet_source_program)&&R.declared_runtime_files===4&&R.declared_runtime_bytes===168160&&R.declared_Python_sources===3&&R.declared_methods===12&&R.both_run_and_job_completed_required===true&&R.preflight_has_no_separate_result_packet===true&&R.independent_process_receipt_not_emitted===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.real_consumer_still_UNBOUND===true&&R.original_reference_SOURCE_cold_native_calls===0&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable real registration, finite source authorities and once-only bounds");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 need(sp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.nll252.fixed-reference-artifact-return.v1.input"&&A.binding_status==="UNBOUND_NO_NETWORK"&&same(A.program,I.source_program)&&A.target===null&&A.artifact===null&&A.registration_source===null&&A.retention_receipt_source===null&&same(A.qualification_boundary,{storage_only:true,execute_recovered_programs:false,reference_rerun:false,native_qualification:false,numerical_comparison:false,old_Control_target_reused:false,existing_reference_budgets_changed:false}),"actual fixed consumer input remains completely unbound during private fixtures");
 const programRaw=await whole(IO,I.source_program,reads),testRaw=await whole(IO,I.finite_tests,reads),packetSourceRaw=await whole(IO,I.packet_source_program,reads);
 const methods=/^EXPECTED_METHODS = \(\n([\s\S]*?)\)\nP = None/m.exec(testRaw);
 const names=methods?[...methods[1].matchAll(/"(test_[A-Za-z0-9_]+)"/g)].map(x=>x[1]):null;
 const definitions=[...testRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 const pins=/^PINS = json\.loads\(r'''(.+)'''\)$/m.exec(testRaw);
 const sourcePins={program:I.source_program,template:I.source_candidate_input,packet_source:I.packet_source_program};
 need(pins&&same(J.parseBody(pins[1]).value,sourcePins),"three complete dependency pins in the fixed test source");
 need(same(names,I.expected_methods)&&same(definitions,I.expected_methods)&&testRaw.includes("class TinyFixtures(unittest.TestCase):")&&testRaw.includes("unittest.TestSuite(TinyFixtures(name) for name in EXPECTED_METHODS)")&&testRaw.includes("result.wasSuccessful() and result.testsRun==12 and not result.skipped")&&testRaw.includes("not result.expectedFailures and not result.unexpectedSuccesses"),"whole actual twelve-method class and non-success exit contract");
 need(programRaw.length>0&&packetSourceRaw.length>0&&I.source_program.bytes+I.source_candidate_input.bytes+I.packet_source_program.bytes+I.finite_tests.bytes===168160,"four complete fixed runtime inputs; packet donor is source text only");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete reviewed artifact finite candidate");
 const roster=/^          pins = (.+)$/m.exec(workflowRaw);
 need(roster&&same(J.parseBody(roster[1]).value,[I.source_program,I.source_candidate_input,I.packet_source_program,I.finite_tests]),"exact four pre-dispatch source pins");
 need(workflowRaw.includes("120s python3.12 -I -S -B")&&workflowRaw.includes('runpy.run_path(sys.argv[0], run_name="__main__")')&&workflowRaw.includes('assert all(observed[key] == pin[key]')&&workflowRaw.indexOf('assert all(observed[key] == pin[key]')<workflowRaw.indexOf("runpy.run_path(")&&!workflowRaw.includes("COMPLETE_FIXED_SOURCE_INPUTS_ONLY"),"finite timeout/flags, source checks before dispatch, no standalone preflight JSON");
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual complete job/run metadata and original conclusions, never inferred");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 const bodies={
  capture:rawBody(captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin),
  capture_intent:rawBody(intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent),
  tool_response:rawBody(wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper),
  registered_target:rawBody(registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",I.registered_target)};
 let terminalRaw=null,scanResult=null,result={count:0,document:null};
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J,I.expected_methods);
  result=unique(scanResult,v=>object(v)&&v.schema==="heptatorch.nll252.fixed-reference-artifact-return.finite.v1");
  for(const [role,found]of [["finite_result",result]]){
   for(let n=0;n<(found.lines||[]).length;n++){
    const d=scanResult.documents.find(x=>x.line===found.lines[n]),line=scanResult.lines[d.line];
    const name=role+(found.count===1?"":"_"+String(n).padStart(4,"0"));
    bodies[name+"_json"]=rawBody(d.raw,"EXACT_JSON_DOCUMENT_LOG_SLICE",{terminal:C.terminal.identity,line:d.line},{physical_JSON_file_observed:false,original_log_line_identity:H.identity(line.original)});
    bodies[name+"_log_line"]=rawBody(line.original,"EXACT_COMPLETE_LOG_LINE",{terminal:C.terminal.identity,line:d.line,byte_offset:line.byte_offset});
   }
  }
  const diagnosticLines=[...scanResult.methods.map(x=>x.line),...scanResult.summaries.map(x=>x.line),...scanResult.oks,...scanResult.fails];
  if(diagnosticLines.length){
   const first=Math.min(...diagnosticLines),last=Math.max(...diagnosticLines);
   bodies.unittest_diagnostic_log_span=rawBody(terminalRaw.slice(scanResult.lines[first].start_utf16,scanResult.lines[last].end_utf16),"EXACT_MERGED_TERMINAL_LOG_SPAN",{terminal:C.terminal.identity,start_line:first,end_line:last,byte_offset:scanResult.lines[first].byte_offset},{separate_physical_stderr_file_observed:false});
  }
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const finiteValue=result.document?.value;
 const finiteChecks=finite(finiteValue,I.expected_methods,sourcePins);
 const finiteStep=job.steps.filter(x=>x.name==="Verify complete pins and run twelve isolated storage fixtures");
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",
  exact_test_step_count:finiteStep.length,step_completed:finiteStep.length===1&&finiteStep[0].status==="completed",
  step_success:finiteStep.length===1&&finiteStep[0].conclusion==="success"};
 const diagnostic={original_terminal_complete:terminalRaw!==null,
  observed_methods:scanResult?.methods||[],observed_summaries:scanResult?.summaries||[],
  exact_12_methods:!!scanResult&&scanResult.methods.length===12&&scanResult.methods.every((x,i)=>x.name===I.expected_methods[i]&&x.suffix==="ok"),
  exactly_one_12_test_summary:!!scanResult&&scanResult.summaries.length===1&&scanResult.summaries[0].tests===12,
  exactly_one_OK:!!scanResult&&scanResult.oks.length===1,no_FAILED:!!scanResult&&scanResult.fails.length===0,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  expected_command_echo_seen:scanResult?.expected_command_echo_seen||false,
  separate_stdout_file_observed:false,separate_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false};
 const gates={complete_terminal:terminalRaw!==null,finite_JSON_unique:result.count===1,
  finite_JSON_complete:finiteChecks.pass,
  finite_JSON_safe_numeric_tokens:!!result.document&&result.document.unsafe.length===0,
  twelve_method_diagnostics:diagnostic.exact_12_methods,summary:diagnostic.exactly_one_12_test_summary,
  OK:diagnostic.exactly_one_OK,no_failed_diagnostic:diagnostic.no_FAILED,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success,
  exactly_one_finite_step:metadata.exact_test_step_count===1,completed_finite_step:metadata.step_completed,
  successful_finite_step:metadata.step_success};
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&
  (run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_ONLY":
  completeNonSuccess?"COMPLETE_CAPTURED_NLL_REFERENCE_ARTIFACT_FINITE_CI_NON_SUCCESS":"INCOMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_READBACK";
 const finding={
  schema:"heptatorch.nll252.reference-artifact.finite-readback.finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,finite_step:finiteStep,
  source_authorities:{source_input:I.source_candidate_input,source_program:I.source_program,
    packet_source_program:I.packet_source_program,tests:I.finite_tests,workflow:I.workflow,workflow_source:I.workflow_source},
  declared_input_count:4,declared_runtime_bytes:168160,declared_Python_count:3,declared_method_count:12,
  source_gate_evidence:{fixed_four_input_pin_set_and_complete_code_verified:true,
    checks_precede_test_dispatch_in_fixed_workflow:true,
    independent_preflight_JSON_expected:false,independent_preflight_JSON_observed:false,
    actual_CPython312_field_expected_in_result:false,
    actual_completed_test_step_evidence:metadata.step_completed&&metadata.step_success,
    per_file_physical_preflight_receipts_available:false},
  finite_JSON:{count:result.count,checks:finiteChecks,value:finiteValue??null,
    unsafe_integer_lexemes:result.document?.unsafe||[]},
  diagnostics:diagnostic,gates,complete_finite_source_validation:passed,
  missing_or_failed_gates:Object.keys(gates).filter(x=>!gates[x]),
  original_body_availability:Object.fromEntries(Object.entries(bodies).map(([name,b])=>[name,
    {availability:b.availability,kind:b.kind,identity:b.identity,source:b.source}])),
  merged_Actions_terminal_is_not_separate_streams:true,
  S_execute_or_independent_process_receipt_not_present:true,
  no_original_file_identity_inferred_from_JSON_log_slice:true,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  real_network_calls_reported:typeof finiteValue?.real_network_calls==="number"?finiteValue.real_network_calls:null,
  real_archive_downloads_reported:typeof finiteValue?.real_archive_downloads==="number"?finiteValue.real_archive_downloads:null,
  real_reference_or_native_execution_reported:typeof finiteValue?.real_reference_or_native_execution==="boolean"?finiteValue.real_reference_or_native_execution:null,
  old_entry_calls_reported:typeof finiteValue?.old_entry_calls==="number"?finiteValue.old_entry_calls:null,
  production_input_remains_unbound_reported:typeof finiteValue?.production_input_remains_unbound==="boolean"?finiteValue.production_input_remains_unbound:null,
  absence_claim_scope:"Only the fixed twelve private artifact-storage fixture methods and their full result. No real archive download, reference worker, production SOURCE, native or numerical execution result is claimed.",
  production_SOURCE_result_available:false,performance_attribution:false,
  native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:"heptatorch.nll252.reference-artifact.finite-readback.plain-result.v1",finding,
  complete_run_metadata:run,complete_job_metadata:job,complete_capture:C,
  complete_capture_intent:intent,complete_registered_target:R,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
    intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes},
  original_raw_bodies:bodies,complete_fixed_input:I,complete_input_raw:inputRaw,physical_reads:reads,
  actual_reader_invocations_claimed:1,native_qualification:false,qualification_transferred:false};
}
return Object.freeze({read});
}
