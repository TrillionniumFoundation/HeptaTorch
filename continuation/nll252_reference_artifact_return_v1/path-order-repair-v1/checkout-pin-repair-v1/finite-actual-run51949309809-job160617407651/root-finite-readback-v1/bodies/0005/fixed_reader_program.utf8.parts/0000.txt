function createPathOrderFiniteReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const CONTRACT={"workflow_path":".github/workflows/hia-nll252-path-order-finite.yml","job_name":"path-order-finite","workflow_name":"HIA NLL252 POSIX path-order finite tests","steps":{"preflight":"Verify complete fixed finite SOURCE identities","python":"Run eight Python path-order contract tests","javascript":"Run eight JavaScript path-order contract tests"},"schemas":{"preflight":"heptatorch.nll252.path-order-repair.finite-preflight.v1","python":"heptatorch.nll252.path-order-repair.finite-python-result.v1","javascript":"heptatorch.nll252.path-order-repair.finite-javascript-result.v1"},"preflight_fields":["schema","status","roster_identity","files","bytes","Python_inventory","JavaScript_inventory","actual_Python","fixture_executed","production_consumer_executed","archive_or_network_accessed"],"python_fields":["schema","status","tests_run","expected_methods","failures","errors","skipped","expected_failures","unexpected_successes","source_files_verified","full_source_bytes","input_identity","elapsed_seconds","production_consumer_executed","hosted_factory_executed","network_or_archive_accessed","actual_INDEX_observed","native_or_numerical_qualification"],"javascript_fields":["schema","status","tests_run","expected_methods","failures","skipped","expected_failures","unexpected_successes","source_files_verified","full_source_bytes","input_identity","elapsed_seconds","production_consumer_executed","hosted_factory_executed","network_or_archive_accessed","actual_INDEX_observed","native_or_numerical_qualification"],"methods":{"python":["test_01_component_vectors","test_02_original_retainer_physical_order","test_03_index_accepts_retainer_order_and_old_rejects","test_04_runtime_string_sort_still_rejected","test_05_snapshot_string_sort_still_rejected","test_06_source_order_and_duplicates_still_rejected","test_07_path_and_ancestor_guards_unchanged","test_08_inverse_caps_unbound_and_incomplete_preserved"],"javascript":["test_01_component_vectors","test_02_unicode_codepoint_and_tuple_order_laws","test_03_index_accepts_retainer_order_and_old_rejects","test_04_runtime_string_sort_still_rejected","test_05_snapshot_string_sort_still_rejected","test_06_source_order_and_duplicates_still_rejected","test_07_path_and_ancestor_guards_unchanged","test_08_inverse_caps_unbound_and_incomplete_preserved"]},"runtime":{"files":11,"bytes":422508,"python_files":4,"javascript_files":3,"result_source_files":10,"result_source_bytes":410816,"separate_input_bytes":11692},"timeouts":{"preflight_seconds":30,"preflight_cleanup":5,"python_seconds":120,"python_cleanup":10,"node_version_seconds":5,"node_version_cleanup":2,"javascript_seconds":120,"javascript_cleanup":10,"job_minutes":6}};
const SOURCES={"finite_input":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-tests/input.json","blob_sha":"b322b2ff00796539044eb50495eed3aa1ce897d4","bytes":11692,"sha256":"404b09b77c9f1e269addf93310c1089efc5a0aa8eec7613019ee67949148838f"},"runtime_roster":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-tests/runtime-roster.json","blob_sha":"ad4f292204ad4b6db277a40c34de839ff68a9374","bytes":7561,"sha256":"6de1a1c6bc01cbbc16a83adbc7f30aa920fc02d91e819649d3605d11c244ef2d"},"python_test":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-tests/test_path_order.py","blob_sha":"c3465e1d2bd739345dbe67ba85c21ae860f87596","bytes":16225,"sha256":"7a83d880a6260e7b449d64bc8c60eb2b7e5f239e3622250e56a19677ce5ce500"},"javascript_test":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/finite-tests/test_path_order.js","blob_sha":"355ae38c02a1137f09f4590d519cd689157da75a","bytes":13574,"sha256":"2c298103959b53ab7410d688236393216c2e33d6cb2861bb83c55858dd016d02"},"workflow_candidate":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/checkout-pin-repair-v1/workflow-candidate.yml","blob_sha":"5be34cbb83e915dc2b332f4e5191f818233c418e","bytes":9781,"sha256":"5852ddf6af024df488d8dafea96fb37aeefb3a6e7604546b293bd918dcc3b9a7"},"consumer_program":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/return_artifact.py","blob_sha":"1707e548196abc887608e093544e0f83500af7ef","bytes":84646,"sha256":"8ced2aa4ecf01729c5db2b637b1727180eba367b2167fef52ed73be43f832a1f"},"hosted_program":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/hosted-readback-v1/read_and_save.js","blob_sha":"2928938f73d70b3fd06b6a59e52be47dcc856666","bytes":86702,"sha256":"5bc90f92fdde7514a200efc9d4fb0d08ca3cbba03d60a1b8c409f5b08ec43c9d"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"mandatory_bare_IO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"}};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("path-order-finite-readback: "+m);}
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
function scan(raw,J){
 const lines=[],documents=[],errors=[],pythonMethods=[],pythonSummaries=[],pythonOK=[],pythonFAILED=[],javascriptMethods=[],nodeVersions=[];
 let cursor=0,offset=0,depth=0,unmatched=0,excluded=0;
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
  if(depth){excluded++;continue;}
  const py=/^(test_[A-Za-z0-9_]+) \(__main__\.PathOrderPythonFixtures\.(test_[A-Za-z0-9_]+)\) \.\.\. (.*)$/.exec(semantic);
  if(py)pythonMethods.push({name:py[1],qualified_name:py[2],suffix:py[3],line:ordinal});
  const summary=/^Ran ([0-9]+) tests? in ([0-9]+(?:\.[0-9]+)?)s$/.exec(semantic);
  if(summary)pythonSummaries.push({tests_lexeme:summary[1],elapsed_seconds_lexeme:summary[2],line:ordinal});
  if(semantic==="OK")pythonOK.push(ordinal);
  if(/^FAILED(?: \(|$)/.test(semantic))pythonFAILED.push(ordinal);
  const js=/^(ok|FAIL) (test_[A-Za-z0-9_]+)$/.exec(semantic);
  if(js)javascriptMethods.push({name:js[2],status:js[1],line:ordinal});
  if(/^v[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?$/.test(semantic))nodeVersions.push({value:semantic,line:ordinal});
  // Exclude complete Actions script/group echoes before considering any result.
  if(payload.startsWith("{")&&payload.endsWith("}")){
   if(H.utf8(payload).length>JSON_LIMIT){errors.push({line:ordinal,kind:"OVERSIZED_JSON"});continue;}
   try{const p=J.parseBody(payload);documents.push({line:ordinal,raw:payload+eol,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
  }
 }
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return{lines,documents,errors,pythonMethods,pythonSummaries,pythonOK,pythonFAILED,javascriptMethods,nodeVersions,
  open_groups:depth,unmatched_group_ends:unmatched,excluded_echo_lines:excluded};
}
function unique(s,predicate){const all=s.documents.filter(d=>predicate(d.value));return {count:all.length,document:all.length===1?all[0]:null,lines:all.map(x=>x.line)};}
function elapsed(v){return typeof v==="number"&&Number.isFinite(v)&&v>=0&&!Object.is(v,-0);}
function preflight(v,rosterPin){
 if(!object(v))return{present:false,pass:false};
 const a=object(v.actual_Python)?v.actual_Python:{};
 const gates={
  exact_fields:keys(v,CONTRACT.preflight_fields),schema:v.schema===CONTRACT.schemas.preflight,
  reported_pass:v.status==="PASS_COMPLETE_FIXED_SOURCE_IDENTITIES",
  roster_identity:keys(v.roster_identity,IDS)&&eq(v.roster_identity,rosterPin),
  runtime_files:v.files===11,runtime_bytes:v.bytes===422508,Python_inventory:v.Python_inventory===4,JavaScript_inventory:v.JavaScript_inventory===3,
  actual_Python_fields:keys(a,["implementation","version","isolated","no_site","optimize"]),
  actual_CPython312:a.implementation==="cpython"&&Array.isArray(a.version)&&a.version.length===3&&a.version[0]===3&&a.version[1]===12&&Number.isSafeInteger(a.version[2])&&a.version[2]>=0&&!Object.is(a.version[2],-0),
  actual_isolation:a.isolated===1&&a.no_site===1&&Object.is(a.optimize,0),
  no_fixture:v.fixture_executed===false,no_consumer:v.production_consumer_executed===false,no_archive_network:v.archive_or_network_accessed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function finite(v,language,inputPin){
 if(!object(v))return{present:false,pass:false};
 const isPython=language==="python",names=CONTRACT.methods[language];
 const gates={
  exact_fields:keys(v,isPython?CONTRACT.python_fields:CONTRACT.javascript_fields),schema:v.schema===CONTRACT.schemas[language],
  reported_pass:v.status==="PASS",count:v.tests_run===8,names:same(v.expected_methods,names),
  input_identity:keys(v.input_identity,IDS)&&eq(v.input_identity,inputPin),
  source_file_count:v.source_files_verified===10,source_bytes:v.full_source_bytes===410816,
  elapsed:elapsed(v.elapsed_seconds),
  failures_zero:isPython?Object.is(v.failures,0):Array.isArray(v.failures)&&v.failures.length===0,
  errors_zero_or_not_a_JS_field:isPython?Object.is(v.errors,0):!Object.prototype.hasOwnProperty.call(v,"errors"),
  remaining_counters_zero:["skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  no_consumer:v.production_consumer_executed===false,no_HOSTED_factory:v.hosted_factory_executed===false,
  no_archive_network:v.network_or_archive_accessed===false,no_actual_INDEX:v.actual_INDEX_observed===false,
  no_native_numerical:v.native_or_numerical_qualification===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function stepState(job,name){
 const matches=job.steps.filter(x=>x.name===name);
 return{name,count:matches.length,records:matches,completed:matches.length===1&&matches[0].status==="completed",
  success:matches.length===1&&matches[0].conclusion==="success"};
}
async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof IO.forCapture==="function"&&typeof IO.stats==="function"&&same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}),"fixed 71a bareIO required; caller must construct it from the whole verified source, not a global body cache");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema==="heptatorch.nll252.path-order.finite-readback.input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec&&I.root_metadata_observation&&I.root_activation_release,"unbound preparation cannot read a capture");
 const T=I.target,S=I.capture_spec;
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===CONTRACT.workflow_path&&T.job_name===CONTRACT.job_name&&T.workflow_name===CONTRACT.workflow_name,"exact fixed path-order finite-only target");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(same(I.contract,CONTRACT)&&same(I.source_candidate_input,SOURCES.finite_input)&&same(I.source_runtime_roster,SOURCES.runtime_roster)&&same(I.python_tests,SOURCES.python_test)&&same(I.javascript_tests,SOURCES.javascript_test)&&same(I.workflow_source,SOURCES.workflow_candidate)&&same(I.source_programs,{consumer:SOURCES.consumer_program,hosted:SOURCES.hosted_program})&&same(I.capture_helper_source,SOURCES.capture_helper)&&same(I.mandatory_bare_IO,SOURCES.mandatory_bare_IO)&&same(I.strict_json_codec,CODEC),"fixed complete finite source and output contracts");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.physical_part_bytes===400000,"unchanged body and physical part limits");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema==="heptatorch.nll252.path-order-finite.registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&R.activation.commit===T.head_sha&&same(R.source_input,I.source_candidate_input)&&same(R.source_programs,I.source_programs)&&same(R.finite_test_programs,{python:I.python_tests,javascript:I.javascript_tests})&&same(R.source_runtime_roster,I.source_runtime_roster)&&same(R.step_contract,CONTRACT.steps)&&same(R.result_contract,CONTRACT)&&same(R.root_metadata_observation,I.root_metadata_observation)&&same(R.root_activation_release,I.root_activation_release)&&R.both_run_and_job_completed_required===true&&R.independent_process_receipt_not_emitted===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.production_SOURCE_and_native_result_claimed===false&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable registration, exact finite authorities and once-only bounds");
 const observationRaw=await whole(IO,I.root_metadata_observation,reads),op=J.parseBody(observationRaw),O=op.value;
 const releaseRaw=await whole(IO,I.root_activation_release,reads),lp=J.parseBody(releaseRaw),L=lp.value;
 const observedJobs=Array.isArray(O.jobs?.jobs)?O.jobs.jobs:[],selectedObservedJobs=observedJobs.filter(x=>x.id===T.job_id);
 need(op.unsafe_integer_lexemes.length===0&&O.schema==="heptatorch.nll-path-checkout.root-new-target-observation.v1"&&same(O.target,T)&&same(O.spec,S)&&same(O.activation_release,I.root_activation_release)&&same(R.observed_run_metadata,O.run)&&same(R.observed_jobs_metadata,O.jobs)&&selectedObservedJobs.length===1&&same(O.selected_job,selectedObservedJobs[0])&&same(R.observed_selected_job,selectedObservedJobs[0]),"complete observed registration sources, selected job is a projection of the complete jobs metadata");
 need(O.run.id===T.run_id&&O.run.head_sha===T.head_sha&&O.run.path===T.workflow_path&&O.run.run_attempt===T.run_attempt&&O.run.head_branch===T.ref.slice("refs/heads/".length)&&selectedObservedJobs[0].run_id===T.run_id&&selectedObservedJobs[0].head_sha===T.head_sha&&selectedObservedJobs[0].run_attempt===T.run_attempt&&selectedObservedJobs[0].name===T.job_name&&Object.is(O.new_original_log_GETs,0)&&Object.is(O.new_entry_calls,0)&&O.original_API_raw_reconstructed===false&&O.old_original_target_remains_CLOSED===true&&O.activation_publication.commit===T.head_sha&&O.run.head_commit.id===T.head_sha&&O.run.head_commit.tree_id===O.activation_publication.tree&&O.activation_publication.parent===L.base.head,"queued observation is SOURCE binding only, not actual finite PASS");
 need(lp.unsafe_integer_lexemes.length===0&&L.schema==="heptatorch.nll-path-checkout.root-source-review-and-activation.v1"&&L.status==="APPROVE_EXACT_SINGLE_LINE_CHECKOUT_ACTIVATION_NEW_TARGET_PENDING"&&same(L.canonical_after,I.workflow)&&same(L.candidate,I.workflow_source)&&same(L.complete_runtime_roster,I.source_runtime_roster)&&L.new_target===null&&L.actual_finite_result===null&&L.native_qualification===false&&L.numerical_qualification===false&&same(L.original_calls,{log_GETs:1,bound_entry_calls:1,status:"CLOSED_RETURNED_NO_REPLAY"})&&L.original_failed_target.run_id===51921494413&&L.original_failed_target.job_id===160529536075&&L.original_failed_target.head_sha==="f9f662a476e5b29945ebe7f174bb282793c3cb10"&&T.run_id!==L.original_failed_target.run_id&&T.job_id!==L.original_failed_target.job_id,"whole checkout-only activation release, genuinely new target, old invocation remains CLOSED 1/1 without qualification transfer");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 need(sp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.nll252.path-order-repair.finite-input.v1"&&A.binding_status==="SYNTHETIC_SOURCE_ONLY_NO_ACTUAL_TARGET"&&keys(A.sources,["retainer_before","consumer_before","consumer_after","hosted_before","hosted_after","consumer_template","hosted_template","fixtures"])&&same(A.tests,{python_test:I.python_tests,javascript_test:I.javascript_tests})&&same(A.sources.consumer_after,I.source_programs.consumer)&&same(A.sources.hosted_after,I.source_programs.hosted)&&same(A.python_methods,CONTRACT.methods.python)&&same(A.javascript_methods,CONTRACT.methods.javascript)&&same(A.original_programs_executed,[])&&same(A.qualification_boundary,{production_consumer:false,hosted_factory:false,archive:false,network:false,actual_INDEX:false,worker_or_native:false,numerical:false})&&A.execution_status==="NOT_RUN","complete fixed finite input, ten source authorities and no actual execution authority");
 const rosterRaw=await whole(IO,I.source_runtime_roster,reads),rrp=J.parseBody(rosterRaw),X=rrp.value;
 const declared=[...Object.values(A.sources),...Object.values(A.tests),I.source_candidate_input],byPath=new Map();
 for(const pin of declared){id(pin);need(typeof pin.path==="string"&&!byPath.has(pin.path),"eleven unique fixed source paths");byPath.set(pin.path,pin);}
 const finiteLimits={per_command_seconds:120,cleanup_seconds:10,job_minutes:6,source_file_bytes:1000000,input_bytes:65536,temporary_files:15,temporary_payload_bytes:70,archive_bytes:0,network_requests:0};
 need(rrp.unsafe_integer_lexemes.length===0&&X.schema==="heptatorch.nll252.path-order-repair.finite-runtime-roster.v1"&&X.status==="SOURCE_PREPARED_NOT_EXECUTED"&&Array.isArray(X.files)&&X.files.length===11&&new Set(X.files.map(x=>x.path)).size===11&&X.files.every(pin=>same(pin,byPath.get(pin.path)))&&X.files_count===11&&X.total_bytes===422508&&X.python_files===4&&X.javascript_files===3&&X.files.reduce((n,x)=>n+x.bytes,0)===422508&&X.files.filter(x=>x.path.endsWith(".py")).length===4&&X.files.filter(x=>x.path.endsWith(".js")).length===3&&same(X.fixed_method_counts,{python:8,javascript:8})&&same(X.methods,CONTRACT.methods)&&X.canonical_workflow===null&&X.actual_target===null&&same(X.finite_resource_bounds,finiteLimits)&&same(A.future_test_limits,finiteLimits),"complete eleven-input roster, inventory is not a compile count, unchanged finite limits");
 need(Object.values(A.sources).concat(Object.values(A.tests)).reduce((n,x)=>n+x.bytes,0)===410816&&I.source_candidate_input.bytes===11692,"each result reports ten source files plus a separately identified finite input");
 const fixedBodies={
  fixed_readback_input:rawBody(inputRaw,"FIXED_READER_INPUT_UTF8",inputPin,{execution_output_observed:false}),
  fixed_strict_json_codec:rawBody(codecRaw,"FIXED_READER_SOURCE_UTF8",CODEC,{execution_output_observed:false}),
  fixed_runtime_roster:rawBody(rosterRaw,"FIXED_SOURCE_AUTHORITY_UTF8",I.source_runtime_roster,{execution_output_observed:false}),
  fixed_root_metadata_observation:rawBody(observationRaw,"FIXED_PARSED_METADATA_OBSERVATION_UTF8",I.root_metadata_observation,{execution_output_observed:false,original_API_response_serialization_claimed:false}),
  fixed_root_activation_release:rawBody(releaseRaw,"FIXED_ACTIVATION_RELEASE_UTF8",I.root_activation_release,{execution_output_observed:false})
 };
 for(const [role,pin]of [["fixed_reader_program",I.program],["fixed_saver_program",I.saver],["fixed_capture_helper_source",I.capture_helper_source],["fixed_mandatory_bare_IO",I.mandatory_bare_IO]]){
  fixedBodies[role]=rawBody(await whole(IO,pin,reads),"FIXED_READER_SOURCE_UTF8",pin,{execution_output_observed:false});
 }
 const runtimeRaw=new Map();
 for(let ordinal=0;ordinal<X.files.length;ordinal++){
  const pin=X.files[ordinal],body=pin.path===I.source_candidate_input.path?sourceRaw:await whole(IO,pin,reads);
  need(eq(H.identity(body),pin),"whole declared runtime source before source-contract inspection");
  runtimeRaw.set(pin.path,body);
  fixedBodies["fixed_runtime_source_"+String(ordinal).padStart(4,"0")]=rawBody(body,"FIXED_SOURCE_AUTHORITY_UTF8",pin,{execution_output_observed:false});
 }
 const pythonRaw=runtimeRaw.get(I.python_tests.path),javascriptRaw=runtimeRaw.get(I.javascript_tests.path);
 const pythonNames=[...pythonRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 const javascriptNames=[...javascriptRaw.matchAll(/^  (test_[A-Za-z0-9_]+)\(\)\{/gm)].map(x=>x[1]);
 need(same(pythonNames,CONTRACT.methods.python)&&pythonRaw.includes("class PathOrderPythonFixtures(unittest.TestCase):")&&pythonRaw.includes("result.testsRun == 8 and result.wasSuccessful() and not result.skipped")&&pythonRaw.includes("and not result.expectedFailures and not result.unexpectedSuccesses")&&pythonRaw.includes("return 0 if complete else 1")&&pythonRaw.includes("raise SystemExit(main())"),"whole actual eight-method Python class and failure-preserving exit");
 need(same(javascriptNames,CONTRACT.methods.javascript)&&javascriptRaw.includes("assert.deepEqual(Object.keys(tests),METHODS);")&&javascriptRaw.includes("for(const name of METHODS){")&&javascriptRaw.includes('process.stderr.write("ok "+name+"\\n");')&&javascriptRaw.includes('process.stderr.write("FAIL "+name+"\\n"+String(error.stack||error)+"\\n");')&&javascriptRaw.includes("testsRun===8&&failures.length===0")&&javascriptRaw.includes("process.exitCode=complete?0:1;"),"whole actual eight-method JavaScript object, complete diagnostics and failure-preserving exit");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete reviewed finite candidate");
 fixedBodies.fixed_canonical_workflow=rawBody(workflowRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow,{execution_output_observed:false});
 fixedBodies.fixed_workflow_candidate=rawBody(candidateRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow_source,{execution_output_observed:false});
 const roster=/^          roster_pin = (.+)$/m.exec(workflowRaw);
 need(roster&&same(J.parseBody(roster[1]).value,I.source_runtime_roster)&&workflowRaw.includes('whole(roster_pin, 65536)')&&workflowRaw.includes('bodies = {p["path"]: whole(p, 1000000) for p in files}')&&workflowRaw.includes(CONTRACT.schemas.preflight)&&workflowRaw.includes("PASS_COMPLETE_FIXED_SOURCE_IDENTITIES"),"complete preflight source checks and actual eleven-field JSON");
 need(Object.values(CONTRACT.steps).every(name=>workflowRaw.includes("      - name: "+name))&&workflowRaw.includes("        id: preflight")&&workflowRaw.includes("30s python3.12 -I -S -B")&&workflowRaw.includes("--kill-after=5s 30s")&&workflowRaw.includes("--kill-after=10s 120s python3.12 -I -S -B")&&workflowRaw.includes("--kill-after=2s 5s env -u NODE_OPTIONS -u NODE_PATH node --version")&&workflowRaw.includes("--kill-after=10s 120s env -u NODE_OPTIONS -u NODE_PATH node")&&workflowRaw.includes(I.python_tests.path)&&workflowRaw.includes(I.javascript_tests.path)&&workflowRaw.includes(I.source_candidate_input.sha256)&&workflowRaw.includes("if: "+"\x24"+"{{ always() && !cancelled() && steps.preflight.outcome == 'success' }}")&&!workflowRaw.includes("continue-on-error"),"three exact steps and unchanged timeouts, independent JavaScript step after a Python failure");
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual complete job/run metadata and original conclusions, never inferred");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 const bodies={...fixedBodies,
  capture:rawBody(captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin),
  capture_intent:rawBody(intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent),
  tool_response:rawBody(wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper),
  registered_target:rawBody(registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",I.registered_target,{execution_output_observed:false})};
 let terminalRaw=null,scanResult=null;
 const results={preflight:{count:0,document:null,lines:[]},python:{count:0,document:null,lines:[]},javascript:{count:0,document:null,lines:[]}};
 const jsonObservations=[];
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J);
  for(const role of ["preflight","python","javascript"])results[role]=unique(scanResult,v=>object(v)&&v.schema===CONTRACT.schemas[role]);
  // Every complete outside-echo JSON is preserved, including duplicate and failed results.
  for(let n=0;n<scanResult.documents.length;n++){
   const d=scanResult.documents[n],line=scanResult.lines[d.line],suffix=String(n).padStart(4,"0");
   const role="json_document_"+suffix,logRole="json_log_line_"+suffix;
   const semanticRole=Object.keys(CONTRACT.schemas).find(k=>object(d.value)&&d.value.schema===CONTRACT.schemas[k])||"other";
   bodies[role]=rawBody(d.raw,"EXACT_JSON_DOCUMENT_LOG_SLICE",{terminal:C.terminal.identity,line:d.line},{physical_JSON_file_observed:false,original_log_line_identity:H.identity(line.original),semantic_role:semanticRole});
   bodies[logRole]=rawBody(line.original,"EXACT_COMPLETE_LOG_LINE",{terminal:C.terminal.identity,line:d.line,byte_offset:line.byte_offset});
   jsonObservations.push({body_role:role,log_line_role:logRole,semantic_role:semanticRole,line:d.line,
    raw_identity:H.identity(d.raw),original_log_line_identity:H.identity(line.original),value:d.value,unsafe_integer_lexemes:d.unsafe});
  }
  for(let n=0;n<scanResult.errors.length;n++){
   const error=scanResult.errors[n],line=scanResult.lines[error.line];
   bodies["invalid_JSON_log_line_"+String(n).padStart(4,"0")]=rawBody(line.original,"EXACT_INVALID_OR_OVERSIZED_JSON_LOG_LINE",{terminal:C.terminal.identity,line:error.line,byte_offset:line.byte_offset},{parse_error:error});
  }
  for(let n=0;n<scanResult.nodeVersions.length;n++){
   const v=scanResult.nodeVersions[n],line=scanResult.lines[v.line];
   bodies["node_version_log_line_"+String(n).padStart(4,"0")]=rawBody(line.original,"EXACT_NODE_VERSION_LOG_LINE",{terminal:C.terminal.identity,line:v.line,byte_offset:line.byte_offset},{observed_version:v.value,separate_physical_stdout_file_observed:false});
  }
  const minLine=xs=>xs.reduce((a,b)=>Math.min(a,b),Infinity),maxLine=xs=>xs.reduce((a,b)=>Math.max(a,b),-Infinity);
  function span(role,first,last,meaning){
   if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last<first||last>=scanResult.lines.length)return;
   const a=scanResult.lines[first],b=scanResult.lines[last];
   bodies[role]=rawBody(terminalRaw.slice(a.start_utf16,b.end_utf16),"EXACT_MERGED_TERMINAL_LOG_SPAN",{terminal:C.terminal.identity,start_line:first,end_line:last,byte_offset:a.byte_offset},
    {scope:meaning,separate_physical_stderr_file_observed:false,separate_physical_stdout_file_observed:false});
  }
  const pySignals=[...scanResult.pythonMethods.map(x=>x.line),...scanResult.pythonSummaries.map(x=>x.line),...scanResult.pythonOK,...scanResult.pythonFAILED,...results.python.lines];
  const jsSignals=[...scanResult.nodeVersions.map(x=>x.line),...scanResult.javascriptMethods.map(x=>x.line),...results.javascript.lines];
  if(pySignals.length){
   const first=minLine(pySignals),jsAfter=jsSignals.filter(n=>n>first),last=results.python.lines.length?maxLine(pySignals):jsAfter.length?minLine(jsAfter)-1:scanResult.lines.length-1;
   span("python_diagnostic_log_span",first,last,"Original merged terminal from first Python diagnostic/result through full result, or to next JavaScript signal/end if no result; not an independent stderr file.");
  }else if(results.preflight.document&&stepState(job,CONTRACT.steps.python).records.some(s=>s.conclusion==="failure")){
   const first=results.preflight.document.line+1,jsAfter=jsSignals.filter(n=>n>=first);
   span("python_early_failure_adjacent_log_span",first,jsAfter.length?minLine(jsAfter)-1:scanResult.lines.length-1,"Original phase-adjacent merged terminal after preflight through next JavaScript signal/end; no Python diagnostic or independent stream is synthesized.");
  }
  if(jsSignals.length)span("javascript_diagnostic_log_span",minLine(jsSignals),results.javascript.lines.length?maxLine(jsSignals):scanResult.lines.length-1,"Original merged terminal from first Node/JavaScript signal through full result/end; not an independent stderr file.");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const checks={
  preflight:preflight(results.preflight.document?.value,I.source_runtime_roster),
  python:finite(results.python.document?.value,"python",I.source_candidate_input),
  javascript:finite(results.javascript.document?.value,"javascript",I.source_candidate_input)
 };
 const steps=Object.fromEntries(Object.entries(CONTRACT.steps).map(([role,name])=>[role,stepState(job,name)]));
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",steps};
 const py=scanResult?.pythonMethods||[],summaries=scanResult?.pythonSummaries||[],oks=scanResult?.pythonOK||[],fails=scanResult?.pythonFAILED||[];
 const js=scanResult?.javascriptMethods||[],versions=scanResult?.nodeVersions||[];
 const pythonExact=py.length===8&&py.every((x,n)=>x.name===CONTRACT.methods.python[n]&&x.qualified_name===x.name&&x.suffix==="ok");
 const javascriptExact=js.length===8&&js.every((x,n)=>x.name===CONTRACT.methods.javascript[n]&&x.status==="ok");
 const summaryExact=summaries.length===1&&summaries[0].tests_lexeme==="8",okExact=oks.length===1;
 const pythonOrder=pythonExact&&summaryExact&&okExact&&results.python.document!==null&&
  py.every(x=>x.line<summaries[0].line)&&summaries[0].line<oks[0]&&oks[0]<results.python.document.line;
 const javascriptOrder=javascriptExact&&versions.length===1&&results.javascript.document!==null&&
  js.every(x=>versions[0].line<x.line&&x.line<results.javascript.document.line);
 const originalStepOutputOrder=results.preflight.document!==null&&results.python.document!==null&&results.javascript.document!==null&&
  py.length>0&&versions.length===1&&results.preflight.document.line<py[0].line&&
  results.python.document.line<versions[0].line&&versions[0].line<results.javascript.document.line;
 const diagnostic={
  original_terminal_complete:terminalRaw!==null,
  Python:{observed_methods:py,observed_summaries:summaries,observed_OK_lines:oks,observed_FAILED_lines:fails,
   exact_eight_methods:pythonExact,exactly_one_eight_test_summary:summaryExact,exactly_one_OK:okExact,no_FAILED:fails.length===0,original_output_order:pythonOrder},
  JavaScript:{observed_methods:js,observed_Node_version_lines:versions,exact_eight_methods:javascriptExact,
   exactly_one_Node_version:versions.length===1,original_output_order:javascriptOrder},
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  separate_stdout_file_observed:false,separate_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false
 };
 const localComponents={};
 for(const role of ["preflight","python","javascript"]){
  const bodyGates={JSON_unique:results[role].count===1,JSON_complete:checks[role].pass,
   JSON_safe_numeric_tokens:!!results[role].document&&results[role].document.unsafe.length===0,
   exactly_one_step:steps[role].count===1,step_completed:steps[role].completed,step_success:steps[role].success};
  if(role==="python")Object.assign(bodyGates,{eight_methods:pythonExact,summary:summaryExact,OK:okExact,no_FAILED:fails.length===0,output_order:pythonOrder});
  if(role==="javascript")Object.assign(bodyGates,{eight_methods:javascriptExact,Node_version:versions.length===1,output_order:javascriptOrder});
  localComponents[role]={checks:bodyGates,complete_component_observed:Object.values(bodyGates).every(x=>x===true),not_an_overall_or_native_qualification:true};
 }
 const gates={
  complete_terminal:terminalRaw!==null,
  preflight_complete:localComponents.preflight.complete_component_observed,
  Python_eight_complete:localComponents.python.complete_component_observed,
  JavaScript_eight_complete:localComponents.javascript.complete_component_observed,
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success
 };
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&(run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_PATH_ORDER_PYTHON8_JAVASCRIPT8_FINITE_ONLY":
  completeNonSuccess?"COMPLETE_CAPTURED_PATH_ORDER_FINITE_CI_NON_SUCCESS":"INCOMPLETE_PATH_ORDER_FINITE_READBACK";
 const finding={
  schema:"heptatorch.nll252.path-order.finite-readback.finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,step_contract:CONTRACT.steps,complete_step_metadata:steps,
  source_authorities:{source_input:I.source_candidate_input,source_programs:I.source_programs,
   runtime_roster:I.source_runtime_roster,runtime_sources:X.files,python_tests:I.python_tests,javascript_tests:I.javascript_tests,
   workflow:I.workflow,workflow_source:I.workflow_source,root_metadata_observation:I.root_metadata_observation,
   root_activation_release:I.root_activation_release,mandatory_bare_IO:I.mandatory_bare_IO},
  declared_input_count:11,declared_runtime_bytes:422508,declared_Python_inventory:4,declared_JavaScript_inventory:3,
  declared_method_counts:{python:8,javascript:8},declared_schema_field_counts:{preflight:11,python:18,javascript:17},
  reported_source_count_contract:{source_files_verified:10,full_source_bytes:410816,separate_input_bytes:11692},
  source_gate_evidence:{fixed_eleven_input_pin_set_and_complete_source_verified:true,
   checks_precede_test_dispatch_in_fixed_workflow:true,
   actual_preflight_JSON_expected:true,actual_preflight_unique_complete:localComponents.preflight.complete_component_observed,
   per_file_physical_preflight_receipts_available:false,
   source_inventory_is_not_a_compile_test_count:true,
   fixed_source_bodies_are_not_execution_output:true,
   preregistration_observation_is_not_original_API_serialization:true},
  result_JSONs:Object.fromEntries(["preflight","python","javascript"].map(role=>[role,
   {count:results[role].count,lines:results[role].lines,checks:checks[role],value:results[role].document?.value??null,
    unsafe_integer_lexemes:results[role].document?.unsafe||[]}])),
  complete_outside_echo_JSON_observations:jsonObservations,local_components:localComponents,
  diagnostics:diagnostic,gates,complete_finite_source_validation:passed,
  missing_or_failed_gates:Object.keys(gates).filter(x=>!gates[x]),
  original_body_availability:Object.fromEntries(Object.entries(bodies).map(([name,b])=>[name,
   {availability:b.availability,kind:b.kind,identity:b.identity,source:b.source,
    ...(Object.prototype.hasOwnProperty.call(b,"execution_output_observed")?{execution_output_observed:b.execution_output_observed}:{})}])),
  merged_Actions_terminal_is_not_separate_streams:true,
  S_execute_or_independent_process_receipt_not_present:true,
  no_original_file_identity_inferred_from_JSON_log_slice:true,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  absence_claim_scope:"Only the two fixed eight-method finite groups and their complete original reports; source absence flags are reported assertions checked against fixed code, not independent process receipts. No production consumer, HOSTED factory, actual INDEX, archive, network, native, VM or numerical qualification is transferred.",
  production_consumer_result_available:false,original_reference_result_available:false,
  performance_attribution:false,native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:"heptatorch.nll252.path-order.finite-readback.plain-result.v1",finding,
  complete_run_metadata:run,complete_job_metadata:job,complete_capture:C,complete_capture_intent:intent,
  complete_registered_target:R,complete_root_metadata_observation:O,complete_root_activation_release:L,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes,
   root_metadata_observation:op.unsafe_integer_lexemes,root_activation_release:lp.unsafe_integer_lexemes},
  original_raw_bodies:bodies,complete_fixed_input:I,complete_input_raw:inputRaw,physical_reads:reads,
  actual_reader_invocations_claimed:1,native_qualification:false,qualification_transferred:false};
}
return Object.freeze({read});
}
