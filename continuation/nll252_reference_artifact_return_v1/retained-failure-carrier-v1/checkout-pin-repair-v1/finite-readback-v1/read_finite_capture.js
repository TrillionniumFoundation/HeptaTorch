function createRetainedCarrierFiniteReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const CONTRACT={"workflow_path":".github/workflows/hia-nll252-retained-carrier-finite.yml","job_name":"retained-carrier-finite","workflow_name":"HIA NLL252 retained failure carrier finite tests","steps":{"preflight":"Verify complete fixed finite SOURCE identities","finite":"Run twelve retained carrier contract tests"},"schemas":{"preflight":"heptatorch.nll252.retained-failure-carrier.finite-preflight.v1","finite":"heptatorch.nll252.retained-failure-carrier.finite-result.v1"},"preflight_fields":["schema","status","roster_identity","files","bytes","Python_inventory","JavaScript_inventory","actual_Python","fixture_executed","production_consumer_executed","archive_or_network_accessed"],"finite_fields":["schema","status","tests_run","expected_methods","failures","errors","skipped","expected_failures","unexpected_successes","source_files_verified","full_source_bytes","input_identity","elapsed_seconds","only_private_tiny_ZIP_fixtures","production_consumer_executed","hosted_reader_executed","actual_network_or_archive_accessed","actual_retained_members_observed","native_or_numerical_qualification"],"methods":["test_01_unbound_before_network_timer_and_output","test_02_three_raw_carrier_registration_projection","test_03_fixed_failure_members_and_exact_integer_lexemes","test_04_original_artifact_raw_span_admission","test_05_nine_tiny_members_stored_and_deflated","test_06_exact_names_duplicates_paths_and_regular_files","test_07_declared_size_three_identities_and_CRC","test_08_ZIP_EOF_prefix_flags_and_method","test_09_recovered_original_three_member_ZIP","test_10_partial_writes_and_failure_are_not_promoted","test_11_empty_binary_and_multibyte_local_parts","test_12_preserved_sources_caps_and_one_new_download"],"runtime":{"files":12,"bytes":271171,"python_files":3,"javascript_files":0,"result_source_files":11,"result_source_bytes":264520,"separate_input_bytes":6651},"timeouts":{"preflight_seconds":30,"preflight_cleanup":5,"finite_seconds":120,"finite_cleanup":10,"job_minutes":6}};
const SOURCES={"finite_input":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-tests/input.json","blob_sha":"fd4b09891c417ed92a9e071fe3240b89415f3a15","bytes":6651,"sha256":"643204e47140e193283be10160c3c8ed9037867c48c322924c57fec08f96a95c"},"runtime_roster":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-tests/runtime-roster.json","blob_sha":"8ed9b4935c91e4427acfe6c04d81d6c0577db264","bytes":6037,"sha256":"340c3899d1278998b490a47849e7753d42203f97385e97668bf6dd2487870b2c"},"finite_test":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-tests/test_retained_carrier.py","blob_sha":"b6f7ddb45c4f1a8715452b4282f769fbb96bbc25","bytes":25986,"sha256":"974a4ba412b2b19aa32222750dd56e904b0101a5e12531c4b931721a7893f6bd"},"workflow_candidate":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/checkout-pin-repair-v1/workflow-candidate.yml","blob_sha":"3d1cd27691f79ae145d241695af9fe33258bf673","bytes":10063,"sha256":"1747666ba8961f720822929251eaedba33a7d831e2614c36e680b398eb8cdbf0"},"consumer_program":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/recover_retained_artifact.py","blob_sha":"348aed13f2647f9db3f0661895ae68ab2d1d1eaf","bytes":115451,"sha256":"65d3358718ead9270de18939bda277b81d399aa56197b7add598adc19d163d49"},"consumer_template":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/input-unbound-template.json","blob_sha":"8e7dc99f9e1d22b4585584d8d426117a63920831","bytes":16345,"sha256":"99385115cb44788b9066314bb6a7cc1d228b4f4a94fc8aa8b4326dc27445c453"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"mandatory_bare_IO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"}};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("retained-carrier-finite-readback: "+m);}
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
 const lines=[],documents=[],errors=[],pythonMethods=[],pythonSummaries=[],pythonOK=[],pythonFAILED=[];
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
  const py=/^(test_[A-Za-z0-9_]+) \(__main__\.RetainedCarrierTinyFixtures\.(test_[A-Za-z0-9_]+)\) \.\.\. (.*)$/.exec(semantic);
  if(py)pythonMethods.push({name:py[1],qualified_name:py[2],suffix:py[3],line:ordinal});
  const summary=/^Ran ([0-9]+) tests? in ([0-9]+(?:\.[0-9]+)?)s$/.exec(semantic);
  if(summary)pythonSummaries.push({tests_lexeme:summary[1],elapsed_seconds_lexeme:summary[2],line:ordinal});
  if(semantic==="OK")pythonOK.push(ordinal);
  if(/^FAILED(?: \(|$)/.test(semantic))pythonFAILED.push(ordinal);
  // Complete Actions script/group echoes were excluded before recognizing results.
  if(payload.startsWith("{")&&payload.endsWith("}")){
   if(H.utf8(payload).length>JSON_LIMIT){errors.push({line:ordinal,kind:"OVERSIZED_JSON"});continue;}
   try{const p=J.parseBody(payload);documents.push({line:ordinal,raw:payload+eol,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
  }
 }
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return{lines,documents,errors,pythonMethods,pythonSummaries,pythonOK,pythonFAILED,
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
  runtime_files:v.files===12,runtime_bytes:v.bytes===271171,Python_inventory:v.Python_inventory===3,JavaScript_inventory:Object.is(v.JavaScript_inventory,0),
  actual_Python_fields:keys(a,["implementation","version","isolated","no_site","optimize"]),
  actual_CPython312:a.implementation==="cpython"&&Array.isArray(a.version)&&a.version.length===3&&a.version[0]===3&&a.version[1]===12&&Number.isSafeInteger(a.version[2])&&a.version[2]>=0&&!Object.is(a.version[2],-0),
  actual_isolation:a.isolated===1&&a.no_site===1&&Object.is(a.optimize,0),
  no_fixture:v.fixture_executed===false,no_consumer:v.production_consumer_executed===false,no_archive_network:v.archive_or_network_accessed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function finite(v,inputPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.finite_fields),schema:v.schema===CONTRACT.schemas.finite,
  reported_pass:v.status==="PASS",count:v.tests_run===12,names:same(v.expected_methods,CONTRACT.methods),
  input_identity:keys(v.input_identity,IDS)&&eq(v.input_identity,inputPin),
  source_file_count:v.source_files_verified===11,source_bytes:v.full_source_bytes===264520,
  elapsed:elapsed(v.elapsed_seconds),
  failures_zero:Object.is(v.failures,0),errors_zero:Object.is(v.errors,0),
  remaining_counters_zero:["skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  private_tiny_ZIP_fixtures_only:v.only_private_tiny_ZIP_fixtures===true,
  no_consumer:v.production_consumer_executed===false,no_HOSTED_reader:v.hosted_reader_executed===false,
  no_actual_archive_network:v.actual_network_or_archive_accessed===false,no_actual_retained_members:v.actual_retained_members_observed===false,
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
 need(I.schema==="heptatorch.nll252.retained-carrier.finite-readback.input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec&&I.root_metadata_observation&&I.root_activation_release,"unbound preparation cannot read a capture");
 const T=I.target,S=I.capture_spec;
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===CONTRACT.workflow_path&&T.job_name===CONTRACT.job_name&&T.workflow_name===CONTRACT.workflow_name,"exact fixed retained-carrier finite-only target");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(same(I.contract,CONTRACT)&&same(I.source_candidate_input,SOURCES.finite_input)&&same(I.source_runtime_roster,SOURCES.runtime_roster)&&same(I.finite_tests,SOURCES.finite_test)&&same(I.workflow_source,SOURCES.workflow_candidate)&&same(I.source_programs,{consumer:SOURCES.consumer_program})&&same(I.capture_helper_source,SOURCES.capture_helper)&&same(I.mandatory_bare_IO,SOURCES.mandatory_bare_IO)&&same(I.strict_json_codec,CODEC),"fixed complete finite source and output contracts");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.physical_part_bytes===400000,"unchanged body and physical part limits");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema==="heptatorch.nll252.retained-carrier-finite.registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&R.activation.commit===T.head_sha&&same(R.source_input,I.source_candidate_input)&&same(R.source_programs,I.source_programs)&&same(R.finite_test_program,I.finite_tests)&&same(R.source_runtime_roster,I.source_runtime_roster)&&same(R.step_contract,CONTRACT.steps)&&same(R.result_contract,CONTRACT)&&same(R.root_metadata_observation,I.root_metadata_observation)&&same(R.root_activation_release,I.root_activation_release)&&R.both_run_and_job_completed_required===true&&R.independent_process_receipt_not_emitted===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.production_SOURCE_and_native_result_claimed===false&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable registration, exact finite authorities and once-only bounds");
 const observationRaw=await whole(IO,I.root_metadata_observation,reads),op=J.parseBody(observationRaw),O=op.value;
 const releaseRaw=await whole(IO,I.root_activation_release,reads),lp=J.parseBody(releaseRaw),L=lp.value;
 const observedJobs=Array.isArray(O.jobs?.jobs)?O.jobs.jobs:[],selectedObservedJobs=observedJobs.filter(x=>x.id===T.job_id);
 need(op.unsafe_integer_lexemes.length===0&&O.schema==="heptatorch.new-NLL-checkout-target.complete-metadata-observation.v1"&&O.status==="GENUINE_NEW_TARGET_METADATA_ONLY"&&same(O.target,T)&&same(O.spec,S)&&same(O.root_activation_release,I.root_activation_release)&&same(R.observed_run_metadata,O.run)&&same(R.observed_jobs_metadata,O.jobs)&&selectedObservedJobs.length===1&&same(O.selected_job,selectedObservedJobs[0])&&same(R.observed_selected_job,selectedObservedJobs[0]),"complete new checkout observation; selected job is a projection of complete parsed jobs metadata, not an independent raw API response");
 need(O.run.id===T.run_id&&O.run.head_sha===T.head_sha&&O.run.path===T.workflow_path&&O.run.name===T.workflow_name&&O.run.event==="push"&&O.run.head_branch===T.ref.slice("refs/heads/".length)&&O.run.run_attempt===T.run_attempt&&selectedObservedJobs[0].run_id===T.run_id&&selectedObservedJobs[0].head_sha===T.head_sha&&selectedObservedJobs[0].run_attempt===T.run_attempt&&selectedObservedJobs[0].name===T.job_name&&selectedObservedJobs[0].workflow_name===T.workflow_name&&keys(O.activation_publication,["commit","tree"])&&O.activation_publication.commit===T.head_sha&&/^[a-f0-9]{40}$/.test(O.activation_publication.tree)&&O.run.head_commit.id===T.head_sha&&O.run.head_commit.tree_id===O.activation_publication.tree,"exact genuine new run/job/head/attempt/workflow and publication tree");
 need(same(O.previous_target,{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51924662846,"run_attempt":1,"job_id":160539776748,"head_sha":"84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d","workflow_path":".github/workflows/hia-nll252-retained-carrier-finite.yml","job_name":"retained-carrier-finite","workflow_name":"HIA NLL252 retained failure carrier finite tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/finite-actual-run51924662846-job160539776748/capture/84f9f7f479c2d838ac8e92fb559cebd8c8e5f12d/160539776748/"})&&T.run_id!==O.previous_target.run_id&&T.job_id!==O.previous_target.job_id&&same(O.previous_reserved_target_original_counts_unchanged,{original_GETs:0,entry_calls:0})&&Object.is(O.new_target_original_GETs,0)&&Object.is(O.new_target_entry_calls,0)&&O.original_log_or_entry_not_called===true&&O.source_binding_pending===true&&O.actual_finite_result===null&&O.native_qualification===false&&O.numerical_qualification===false&&O.formal_acceptance==="HOLD0/17","historical queued binding only; previous unconsumed reservation is neither reused nor reset; no actual finite PASS");
 const selectedRepairs=Array.isArray(L.repairs)?L.repairs.filter(x=>x.name==="carrier"):[],repair=selectedRepairs.length===1?selectedRepairs[0]:null;
 need(lp.unsafe_integer_lexemes.length===0&&L.schema==="heptatorch.nll252.two-finite-checkout-pin-root-activation.v1"&&L.status==="APPROVED_EXACT_TWO_CANONICAL_ONE_LINE_REPAIRS_AFTER_FRESH_REF_CAS"&&Array.isArray(L.repairs)&&same(L.repairs.map(x=>x.name),["carrier","node"])&&repair!==null&&same(repair.canonical_before,{"path":".github/workflows/hia-nll252-retained-carrier-finite.yml","blob_sha":"3fbf953935c2b97e6c4b13b4bcf9f4a71fcef8e3","bytes":10063,"sha256":"f298c7bb6c712a7cff312a8b1f560c7ed948f9be80ddb8b4f87c94ec55416f6c"})&&same(repair.canonical_after,I.workflow)&&same(repair.candidate,I.workflow_source)&&same(repair.complete_runtime_roster,I.source_runtime_roster)&&same(repair.old_actual_counters,{log_GETs:0,entry_calls:0})&&repair.old_actual_reservation_preserved===true&&repair.new_target_must_be_separately_registered===true&&L.activation_changes_only_two_canonical_checkout_literals===true&&L.old_actual_causes_not_inferred===true&&L.new_actual_targets===null&&L.new_actual_results===null&&L.source_body_readback_required_before_tree_create===true&&L.fresh_ref_recheck_required_before_commit_and_update===true&&L.native_qualification===false&&L.numerical_qualification===false&&L.formal_acceptance==="HOLD0/17","whole checkout-only release for this workflow; original SOURCE/runtime/result/limit predicates below remain mandatory, with no old or new actual qualification transfer");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 need(sp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.nll252.retained-failure-carrier.finite-input.v1"&&keys(A.sources,["program","input_template","base_consumer","failure","retention","original_input","original_registry","artifact_list","projection","artifact_object"])&&same(A.test,I.finite_tests)&&same(A.sources.program,I.source_programs.consumer)&&same(A.sources.input_template,SOURCES.consumer_template)&&same(A.methods,CONTRACT.methods)&&["fixture_network_allowed","production_main_imported","production_bind_imported","production_preserve_imported","actual_archive_read_allowed","original_closed_entries_allowed"].every(k=>A[k]===false)&&same(A.qualification,{finite_only:true,retained_carrier_members_observed:false,native:false,numerical:false}),"complete fixed finite input, eleven source authorities and no actual execution authority");
 const rosterRaw=await whole(IO,I.source_runtime_roster,reads),rrp=J.parseBody(rosterRaw),X=rrp.value;
 const declared=[...Object.values(A.sources),A.test,I.source_candidate_input],byPath=new Map();
 for(const pin of declared){id(pin);need(typeof pin.path==="string"&&!byPath.has(pin.path),"twelve unique fixed source paths");byPath.set(pin.path,pin);}
 const finiteLimits={timeout_seconds:120,cleanup_seconds:10,job_minutes:6};
 const finiteArgv=["python3.12","-I","-S","-B",I.finite_tests.path,"--repository","$"+"{REPOSITORY_ROOT}","--input",I.source_candidate_input.path,"--input-sha256",I.source_candidate_input.sha256];
 need(rrp.unsafe_integer_lexemes.length===0&&X.schema==="heptatorch.nll252.retained-failure-carrier.finite-roster.v1"&&Array.isArray(X.files)&&X.files.length===12&&new Set(X.files.map(x=>x.path)).size===12&&X.files.every(pin=>same(pin,byPath.get(pin.path)))&&X.file_count===12&&X.bytes===271171&&X.python_files===3&&X.sources_checked_by_test===11&&X.source_bytes_checked_by_test===264520&&same(X.test_input,I.source_candidate_input)&&X.files.reduce((n,x)=>n+x.bytes,0)===271171&&X.files.filter(x=>x.path.endsWith(".py")).length===3&&X.files.filter(x=>x.path.endsWith(".js")).length===0&&same(X.methods,CONTRACT.methods)&&same(X.argv,finiteArgv)&&X.workflow_candidate===null&&X.actual_execution===false&&X.activation_by_root_only===true&&same(X.limits,finiteLimits)&&same(A.finite_limits,finiteLimits),"complete twelve-input roster, inventory is not a compile count, unchanged finite limits");
 need(Object.values(A.sources).concat([A.test]).reduce((n,x)=>n+x.bytes,0)===264520&&I.source_candidate_input.bytes===6651,"result reports eleven source files plus a separately identified finite input");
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
 const pythonRaw=runtimeRaw.get(I.finite_tests.path);
 const pythonNames=[...pythonRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 need(same(pythonNames,CONTRACT.methods)&&pythonRaw.includes("class RetainedCarrierTinyFixtures(unittest.TestCase):")&&pythonRaw.includes("result.testsRun==12 and result.wasSuccessful() and not result.skipped")&&pythonRaw.includes("and not result.expectedFailures and not result.unexpectedSuccesses")&&pythonRaw.includes("return 0 if complete else 1")&&pythonRaw.includes("raise SystemExit(main())")&&pythonRaw.includes(CONTRACT.schemas.finite),"whole actual twelve-method Python class and failure-preserving exit");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete reviewed finite candidate");
 fixedBodies.fixed_canonical_workflow=rawBody(workflowRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow,{execution_output_observed:false});
 fixedBodies.fixed_workflow_candidate=rawBody(candidateRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow_source,{execution_output_observed:false});
 const roster=/^          roster_pin = (.+)$/m.exec(workflowRaw);
 need(roster&&same(J.parseBody(roster[1]).value,I.source_runtime_roster)&&workflowRaw.includes('whole(roster_pin, 65536)')&&workflowRaw.includes('bodies = {p["path"]: whole(p, 1000000) for p in files}')&&workflowRaw.includes(CONTRACT.schemas.preflight)&&workflowRaw.includes("PASS_COMPLETE_FIXED_SOURCE_IDENTITIES"),"complete preflight source checks and actual eleven-field JSON");
 need(Object.values(CONTRACT.steps).every(name=>workflowRaw.includes("      - name: "+name))&&workflowRaw.includes("        id: preflight")&&workflowRaw.includes("30s python3.12 -I -S -B")&&workflowRaw.includes("--kill-after=5s 30s")&&workflowRaw.includes("--kill-after=10s 120s python3.12 -I -S -B")&&workflowRaw.includes("    timeout-minutes: 6")&&workflowRaw.includes(I.finite_tests.path)&&workflowRaw.includes(I.source_candidate_input.sha256)&&!workflowRaw.includes("continue-on-error"),"two exact steps and unchanged timeouts, original nonzero failure propagation");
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
 const results={preflight:{count:0,document:null,lines:[]},finite:{count:0,document:null,lines:[]}};
 const jsonObservations=[];
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J);
  for(const role of ["preflight","finite"])results[role]=unique(scanResult,v=>object(v)&&v.schema===CONTRACT.schemas[role]);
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
  const minLine=xs=>xs.reduce((a,b)=>Math.min(a,b),Infinity),maxLine=xs=>xs.reduce((a,b)=>Math.max(a,b),-Infinity);
  function span(role,first,last,meaning){
   if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last<first||last>=scanResult.lines.length)return;
   const a=scanResult.lines[first],b=scanResult.lines[last];
   bodies[role]=rawBody(terminalRaw.slice(a.start_utf16,b.end_utf16),"EXACT_MERGED_TERMINAL_LOG_SPAN",{terminal:C.terminal.identity,start_line:first,end_line:last,byte_offset:a.byte_offset},
    {scope:meaning,separate_physical_stderr_file_observed:false,separate_physical_stdout_file_observed:false});
  }
  const pySignals=[...scanResult.pythonMethods.map(x=>x.line),...scanResult.pythonSummaries.map(x=>x.line),...scanResult.pythonOK,...scanResult.pythonFAILED,...results.finite.lines];
  if(pySignals.length)span("finite_python_diagnostic_log_span",minLine(pySignals),results.finite.lines.length?maxLine(pySignals):scanResult.lines.length-1,"Original merged terminal from first Python diagnostic/result through full result, or through terminal end if no result; not an independent stderr file.");
  else if(results.preflight.document&&stepState(job,CONTRACT.steps.finite).records.some(s=>s.conclusion==="failure"))
   span("finite_early_failure_adjacent_log_span",results.preflight.document.line+1,scanResult.lines.length-1,"Original phase-adjacent merged terminal after preflight through terminal end; no Python diagnostic or independent stream is synthesized.");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const checks={
  preflight:preflight(results.preflight.document?.value,I.source_runtime_roster),
  finite:finite(results.finite.document?.value,I.source_candidate_input)
 };
 const steps=Object.fromEntries(Object.entries(CONTRACT.steps).map(([role,name])=>[role,stepState(job,name)]));
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",steps};
 const py=scanResult?.pythonMethods||[],summaries=scanResult?.pythonSummaries||[],oks=scanResult?.pythonOK||[],fails=scanResult?.pythonFAILED||[];
 const pythonExact=py.length===12&&py.every((x,n)=>x.name===CONTRACT.methods[n]&&x.qualified_name===x.name&&x.suffix==="ok");
 const summaryExact=summaries.length===1&&summaries[0].tests_lexeme==="12",okExact=oks.length===1;
 const pythonOrder=pythonExact&&summaryExact&&okExact&&results.finite.document!==null&&
  py.every(x=>x.line<summaries[0].line)&&summaries[0].line<oks[0]&&oks[0]<results.finite.document.line;
 const originalStepOutputOrder=results.preflight.document!==null&&results.finite.document!==null&&
  py.length>0&&results.preflight.document.line<py[0].line&&pythonOrder;
 const diagnostic={
  original_terminal_complete:terminalRaw!==null,
  Python:{observed_methods:py,observed_summaries:summaries,observed_OK_lines:oks,observed_FAILED_lines:fails,
   exact_twelve_methods:pythonExact,exactly_one_twelve_test_summary:summaryExact,exactly_one_OK:okExact,no_FAILED:fails.length===0,original_output_order:pythonOrder},
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  separate_stdout_file_observed:false,separate_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false
 };
 const localComponents={};
 for(const role of ["preflight","finite"]){
  const bodyGates={JSON_unique:results[role].count===1,JSON_complete:checks[role].pass,
   JSON_safe_numeric_tokens:!!results[role].document&&results[role].document.unsafe.length===0,
   exactly_one_step:steps[role].count===1,step_completed:steps[role].completed,step_success:steps[role].success};
  if(role==="finite")Object.assign(bodyGates,{twelve_methods:pythonExact,summary:summaryExact,OK:okExact,no_FAILED:fails.length===0,output_order:pythonOrder});
  localComponents[role]={checks:bodyGates,complete_component_observed:Object.values(bodyGates).every(x=>x===true),not_an_overall_or_native_qualification:true};
 }
 const gates={
  complete_terminal:terminalRaw!==null,
  preflight_complete:localComponents.preflight.complete_component_observed,
  Python_twelve_complete:localComponents.finite.complete_component_observed,
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success
 };
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&(run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_RETAINED_CARRIER_PYTHON12_FINITE_ONLY":
  completeNonSuccess?"COMPLETE_CAPTURED_RETAINED_CARRIER_FINITE_CI_NON_SUCCESS":"INCOMPLETE_RETAINED_CARRIER_FINITE_READBACK";
 const finding={
  schema:"heptatorch.nll252.retained-carrier.finite-readback.finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,step_contract:CONTRACT.steps,complete_step_metadata:steps,
  source_authorities:{source_input:I.source_candidate_input,source_programs:I.source_programs,
   runtime_roster:I.source_runtime_roster,runtime_sources:X.files,finite_tests:I.finite_tests,
   workflow:I.workflow,workflow_source:I.workflow_source,root_metadata_observation:I.root_metadata_observation,
   root_activation_release:I.root_activation_release,mandatory_bare_IO:I.mandatory_bare_IO},
  declared_input_count:12,declared_runtime_bytes:271171,declared_Python_inventory:3,declared_JavaScript_inventory:0,
  declared_method_counts:{python:12},declared_schema_field_counts:{preflight:11,finite:19},
  reported_source_count_contract:{source_files_verified:11,full_source_bytes:264520,separate_input_bytes:6651},
  source_gate_evidence:{fixed_twelve_input_pin_set_and_complete_source_verified:true,
   checks_precede_test_dispatch_in_fixed_workflow:true,
   actual_preflight_JSON_expected:true,actual_preflight_unique_complete:localComponents.preflight.complete_component_observed,
   per_file_physical_preflight_receipts_available:false,
   source_inventory_is_not_a_compile_test_count:true,
   fixed_source_bodies_are_not_execution_output:true,
   preregistration_observation_is_not_original_API_serialization:true},
  result_JSONs:Object.fromEntries(["preflight","finite"].map(role=>[role,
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
  absence_claim_scope:"Only the twelve fixed private tiny retained-carrier fixtures and their complete original reports. Source absence flags are checked against fixed code, not independent process receipts. Fixed historical FAILURE/RETENTION/API source bodies are inputs, not new archive observations. No real carrier retrieval, production consumer, HOSTED reader, network, reference, native or numerical qualification is transferred.",
  production_consumer_result_available:false,original_reference_result_available:false,actual_retained_carrier_retrieval_claimed:false,
  performance_attribution:false,native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:"heptatorch.nll252.retained-carrier.finite-readback.plain-result.v1",finding,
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
