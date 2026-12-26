"use strict";
const FIXED = {"program":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/read_and_preserve.js","blob_sha":"d71b888b31d6efef5b81a30f74469c1681a24d2f","bytes":17861,"sha256":"ac8d0bb7908a0e8fc92fd73525d375f2c29f2d89d4a327ce4bc397dcd3a7111c"},"preservationInput":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/preservation-input.json","blob_sha":"e7901dbc2935c4c3330b5adbb9bc6dca82cfb602","bytes":5525,"sha256":"0cf7083e0bc550b1fcfe3422c3abb34c1c1c63f1e87d7e638fc2875f6b8dc2b3"},"readerInput":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/input-pending-capture.json","blob_sha":"811419b95deb1e44e1b26f1608cab21148b409ec","bytes":53789,"sha256":"87e6329d95bcb7e3b65da8cf9860f4c98b38478f5a30b7eb9eca016caa68549e"},"registered":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/registered-target.json","blob_sha":"fb0678eba5b7a3e108a8a4a788501b8e05cc1402","bytes":23805,"sha256":"bf98996c72a4bf72cc3026cd7450f30bf6e2598d069ed079874b30fa13a9109e"},"observation":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-initial-metadata-observation.json","blob_sha":"08a5712478f073650b882b7da45a17f91d7f907c","bytes":19969,"sha256":"d48bf1e2a412c9457c275ac72ee18b8936afceb05681661b1895699296019f8a"},"activationRelease":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/root-canonical-activation-v1/root-activation-release.json","blob_sha":"8aec638dc3a7df6d68b172be9da7ea3fb300539a","bytes":37992,"sha256":"7c33855f865b8c6385ee03b3de58f34c67162bb12e2dfeddb51571cf0064ecee"},"codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"workflow":{"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"e57ebb87e3d7fde6374c54cc4459ab45886064f9","bytes":309476,"sha256":"092418588291187720945c45a83ccdae86b882b5acbcfd3e5514ed340d7c489b"},"sourceHANDOFF":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/HANDOFF.json","blob_sha":"2bd12bd0d3a363839ad38fb90aaf5dd004e3caf0","bytes":33400,"sha256":"0405df9e9f467ba29875923e4ca8f2c9c192ebe1a97cbe1550b348e195ac790a"},"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"captureCallerContract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"13e553e2907d6ddac4e0b8566451588dd48b0bd5","bytes":7851,"sha256":"a974c05d45f23c4e04b5b6c12fb5ba1e1a67c05331d09dab095dce7d390257d4"}};
const TARGET = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":52004996885,"run_attempt":1,"job_id":160793790061,"head_sha":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"};
const SPEC = {"run":52004996885,"job":160793790061,"head":"1c6ae7a147e267c12eaf71cb7cf7d611dcb25851","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/capture/1c6ae7a147e267c12eaf71cb7cf7d611dcb25851/160793790061/"};
let attempted = false;
return async function readAndPreserveFixedSavedMain4403DiagnosticCapture(IO,H,capturePin,onSeal) {
  function need(ok,message) { if(!ok) throw Error("fixed-main-thread-diagnostic-entry: "+message); }
  need(!attempted,"this entry instance is CLOSED; no retry");
  attempted=true;
  need(capturePin && capturePin.path===TARGET.capture_prefix+"capture.json" &&
    /^[0-9a-f]{40}$/.test(capturePin.blob_sha) &&
    /^[0-9a-f]{64}$/.test(capturePin.sha256) &&
    Number.isSafeInteger(capturePin.bytes) && capturePin.bytes>0,
    "exact new completed immutable capture before any read");
  need(IO && typeof IO.read==="function" && typeof IO.put==="function" &&
    typeof IO.forCapture==="function" && typeof IO.stats==="function" &&
    same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}) &&
    H && typeof H.identity==="function" && typeof onSeal==="function",
    "explicit bare no-cache IO and per-pin awaited durable journal");
  function same(a,b) {
    if(typeof a!==typeof b)return false;
    if(Object.is(a,b))return true;
    if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((key,n)=>key===bk[n]&&same(a[key],b[key]));
  }
  async function whole(pin) {
    const raw=await IO.read(pin),id=H.identity(raw);
    need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),
      "whole fixed source "+pin.path);
    return raw;
  }
  const [programRaw,bindingRaw,registryRaw,observationRaw,releaseRaw,codecRaw,callerContractRaw]=await Promise.all([
    whole(FIXED.program),whole(FIXED.preservationInput),whole(FIXED.registered),
    whole(FIXED.observation),whole(FIXED.activationRelease),whole(FIXED.codec),
    whole(FIXED.captureCallerContract)
  ]);
  await whole(FIXED.noCacheIO);
  const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  function parsed(raw,label) {
    const p=codec.parseBody(raw);
    need(p.unsafe_integer_lexemes.length===0,"safe complete binding metadata "+label);
    return p.value;
  }
  const B=parsed(bindingRaw,"preservation input"),R=parsed(registryRaw,"registration");
  const O=parsed(observationRaw,"original observation"),A=parsed(releaseRaw,"root activation release");
  const K=parsed(callerContractRaw,"formal original capture-only contract");
  need(B.schema==="heptatorch.main-thread-diagnostic.reader-preservation-binding.v1" &&
    B.state==="BOUND_SAVED_CAPTURE_CONSUMER_AWAITING_SEPARATE_ROOT_RELEASE" &&
    B.binding_complete===true && B.capture===null && B.actual_execution_claimed===false &&
    same(B.program,FIXED.program) && same(B.reader_input,FIXED.readerInput) &&
    same(B.registered_target,FIXED.registered) && same(B.target,TARGET) &&
    same(B.capture_spec,SPEC) && same(B.capture_caller_contract,FIXED.captureCallerContract),
    "whole fixed saved-capture preservation binding; no original invocation authority");
  need(R.schema==="heptatorch.actual-main4403-main-thread-diagnostic-target.v1" &&
    R.status==="REGISTERED_REAL_TARGET_CAPTURE_ONLY_THEN_REVIEWED_SAVED_CONSUMER" &&
    same(R.target,TARGET) && same(R.spec,SPEC) &&
    same(R.metadata_observation,FIXED.observation) &&
    same(R.fixed_reader,B.reader) && same(R.fixed_reader_template,B.reader_input_template) &&
    same(R.preservation_program,FIXED.program) && R.preservation_input_template===null &&
    same(R.complete_preparation,B.binding_plan) &&
    Object.is(R.capture_requests,0) && Object.is(R.reader_invocations,0) &&
    same(R.limits,{"maximum_original_log_requests":1,"maximum_original_bound_entry_calls":0,"maximum_original_saver_calls":0,"maximum_separately_authorized_saved_capture_consumer_calls":1,"on_lost_return":"CLOSED_NO_RETRY","completed_run_and_job_required":true}) &&
    R.registered_status_is_historical_not_actual_completion===true &&
    R.all_original_prior_targets_remain_closed===true &&
    R.actual_read_publication_peer_and_release_required===true &&
    R.execution_or_qualification_claimed===false,
    "genuine historical target registry with separate original and saved-consumer scopes");
  need(K.schema==="heptatorch.scalar-identity-reuse.production-capture-caller-state-contract.v1" &&
    K.status==="GENUINE_NEW_TARGET_REGISTERED_COUNTERS_UNINITIALIZED_NO_CALL_AUTHORITY" &&
    same(K.target,TARGET) && same(K.spec,SPEC) &&
    same(K.activation_release,FIXED.activationRelease) &&
    same(K.initial_metadata_observation,FIXED.observation) &&
    same(K.future_binding_plan,B.binding_plan) &&
    K.controller_mode==="CAPTURE_ONLY_NO_ENTRY" &&
    same(K.fixed_state_keys,{"original_log_GETs":"ScalarIdentityReuseProduction:52004996885:160793790061:original_log_GETs","entry_calls":"ScalarIdentityReuseProduction:52004996885:160793790061:entry_calls","capture_attempt":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-attempt","entry_attempt":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-attempt","capture_pin_journal":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-pin-journal","reader_pin_journal":"ScalarIdentityReuseProduction:52004996885:160793790061:reader-pin-journal","capture_return":"ScalarIdentityReuseProduction:52004996885:160793790061:capture-return","entry_intent":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-intent","entry_return":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-return","entry_return_pin":"ScalarIdentityReuseProduction:52004996885:160793790061:entry-return-pin","closure":"ScalarIdentityReuseProduction:52004996885:160793790061:closure","closure_pin":"ScalarIdentityReuseProduction:52004996885:160793790061:closure-pin","reservation_publication":"ScalarIdentityReuseProduction:52004996885:160793790061:reservation-publication"}) &&
    K.counters_initialized===false && Object.is(K.original_log_GETs,0) &&
    Object.is(K.entry_calls,0) && K.maximum_original_job_log_GETs===1 &&
    Object.is(K.maximum_combined_entry_calls,0) && Object.is(K.maximum_saver_calls,0) &&
    K.parent_invocation_release===null && K.supersedes_unentered_parent_intent===null &&
    K.invocation_release===null && K.actual_once_intent===null &&
    K.original_raw_evidence_persistence_required===true &&
    K.production_getters_once_and_complete_original_preservation_obligations_unchanged===true,
    "fixed historical thirteen-key capture-only contract is not a saved-consumer permit");
  need(O.schema==="heptatorch.scalar-identity-reuse.actual-initial-metadata-observation.v1" &&
    same(O.target,TARGET) && same(O.spec,SPEC) &&
    same(O.activation_release,FIXED.activationRelease) &&
    O.activation_commit===TARGET.head_sha &&
    same(R.workflow,FIXED.workflow) &&
    same(R.observed_metadata,{run:O.run,jobs:O.jobs,job:O.selected_job}) &&
    same(R.original_metadata_source_endpoints,[O.run.url,O.run.jobs_url+"?per_page=100"]) &&
    R.metadata_representation==="Complete parsed GitHub API objects for target registration, not claimed to preserve raw original API serialization." &&
    Object.is(O.original_log_GETs,0) && Object.is(O.original_entry_calls,0) &&
    O.original_counters_initialized===false && O.actual_finite_or_production_result===null &&
    O.metadata_only_observation===true && O.success_metadata_is_not_qualification===true,
    "whole initial parsed run/jobs observation, never raw API serialization or actual result");
  const run=O.run,job=O.selected_job;
  need(run.id===TARGET.run_id && run.run_attempt===TARGET.run_attempt &&
    run.head_sha===TARGET.head_sha && run.path===TARGET.workflow_path &&
    run.name===TARGET.workflow_name && run.head_branch==="hia/continuation-20261215" &&
    run.event==="push" && job.id===TARGET.job_id && job.run_id===TARGET.run_id &&
    job.run_attempt===TARGET.run_attempt && job.head_sha===TARGET.head_sha &&
    job.name===TARGET.job_name && job.workflow_name===TARGET.workflow_name &&
    Array.isArray(O.jobs.jobs) && O.jobs.total_count===O.jobs.jobs.length &&
    O.jobs.jobs.filter(row=>row.id===TARGET.job_id).length===1 &&
    same(O.jobs.jobs.find(row=>row.id===TARGET.job_id),job) &&
    O.observed_run_status===run.status && O.observed_job_status===job.status &&
    O.activation_tree===run.head_commit.tree_id,
    "exact genuine target and unique complete jobs projection; initial status stays historical");
  need(A.schema==="heptatorch.scalar-identity-reuse.root-canonical-activation-release.v1" &&
    A.status==="ROOT_APPROVE_EXACT_REVIEWED_CANONICAL_ACTIVATION" &&
    A.branch==="hia/continuation-20261215" &&
    same(A.canonical_after,FIXED.workflow) && same(A.outer_HANDOFF,FIXED.sourceHANDOFF) &&
    same(A.core_HANDOFF,{"path":"continuation/main64_scalar_identity_reuse_source_v1/HANDOFF.json","blob_sha":"dab25bdd69bd680ec90647830f50f316c297150c","bytes":31316,"sha256":"21784a039d5ba4ab5966ad451bb092719c6e4de999fc05ffaf208d7b31fc4f28"}) &&
    same(A.contract,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/contract.json","blob_sha":"80bc9118e04eb5eb73f896ca5a03ebd2538c96a3","bytes":20333,"sha256":"6351a9d24a7f84789d6cf3e6156c9a500db103858e365857b09496dea570d50f"}) &&
    same(A.complete_placement,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/complete-placement.json","blob_sha":"dc36ea7953af5831a0d606c710e1e0a644e8aec2","bytes":398634,"sha256":"af914f4a7e7c0e8c19ecd280aa273d78ecb592fb9432ec12c6482d69659a33d5"}) &&
    same(A.root_core_review,{"path":"continuation/main64_scalar_identity_reuse_source_v1/binding-v1/root-complete-source-review.json","blob_sha":"148d5ab546b684a997b008a4c22b0f160b18fb1a","bytes":80980,"sha256":"c4d2bc8fca8631b91c6041ef4d27bd805b9f51ad25dddfd1a839b8d507797a84"}) &&
    same(A.independent_core_review,{"path":"continuation/main64_scalar_identity_reuse_source_v1/peer-source33-complete-successor-core-source-review.json","blob_sha":"7deb8b21338b74266cebfb8b1c7a9d0906041e0b","bytes":142530,"sha256":"3eab33ee8941777d67a79754ebbc4530da82e23feb7b470f2be8599a0af55b52"}) &&
    same(A.root_outer_review,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/root-complete-outer-source-review.json","blob_sha":"983803cbc26c829e56c31718d639f19b53d7e36f","bytes":61272,"sha256":"a1c0687eab2a9c92420804710f5ce6544de4c262541cbc7dc1a060b3487d2079"}) &&
    same(A.independent_outer_review,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/peer-source33-complete-outer-source-review.json","blob_sha":"361814a5744f9d47cb3504c45e78612eff52dab7","bytes":63377,"sha256":"04caa31c07653e202c26f391c8d9f05926bc613d345eb7cd4dc9458aaff38860"}) &&
    same(A.path_lease,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/root-canonical-activation-v1/root-current-source-path-lease.json","blob_sha":"7e3789cb0732a331e8fb4e33b96d96e43fa58dc3","bytes":624390,"sha256":"bff52ab3f69028e5928d84b48ad2d31202de777a072315afd4517138534e194e"}) &&
    same(A.accepted_C4_admission,{"path":"continuation/main64_int_scalar_admission_v1/collector-ge-boundary-source-v1/root-corrected-original-admission-review.json","blob_sha":"182c7be06c6c6a6d8c4a1127cc58081184eb0c0c","bytes":17003,"sha256":"152436144b4fc809a785b4371678a1d1f45f4805d6eab22ae023c54993771b47"}) &&
    same(A.CALL_finite_original_summary,{"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/root-once-v1/root-post-save-summary.json","blob_sha":"fb05dc7da3855840f8a3439f0c7f05f70506c381","bytes":9174,"sha256":"8d1b8e0b231caa3812fc1bdf69aac492fa1d18f268fc141fcdfd024c59a21d0a"}) &&
    same(A.primary8_complete_saved_original_assessment,{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/actual-run51977981631-job160707657683/saved-capture-reference-v1/root-complete-saved-capture-reference-assessment.json","blob_sha":"3035bf90a92784e5a62b3766bdc3bf251ddcf67c","bytes":30732,"sha256":"dc36b16327e0b19d0030e78ccd6e00f7d1720f51373bc0973219b70a66a2ff48"}) &&
    same(A.secondary12_complete_saved_original_assessment,{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/saved-capture-reference-bound-v1/root-complete-saved-capture-reference-assessment.json","blob_sha":"a30f8bbe8217c99bc4809dc6d49149b805d322fd","bytes":43442,"sha256":"ea58129011c1eb35d2d02887940ccfc3af82606c774b2554d440cc06f8f59039"}) &&
    same(A.primary8_interrupted_original_entry_preserved,{"run_id":51977981631,"job_id":160707657683,"status":"CLOSED_UNKNOWN_NO_REPLAY","original_log_GETs":1,"entry_calls":1,"closure":{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/actual-run51977981631-job160707657683/root-runtime-interruption-v1/closure.json","blob_sha":"38bacc821780e08ff5e07aeafb81fa855f90ed26","bytes":5440,"sha256":"2f0ad3d3462f0c1799eab18f47df54b8d5ab91e619357dd285eecfac6dafb79e"},"publication":"d066c1e10a9e0b5af79b1d3337179f3e8d789161"}) &&
    A.canonical_mutation_authorized===true &&
    same(A.execution_sources.Reader,B.reader) &&
    same(A.execution_sources.CollectorInput,B.reader_input_template) &&
    same(A.execution_sources.FutureBinding,B.binding_plan) &&
    same(A.execution_sources.W,R.workflow_input) &&
    same(A.canonical_candidate_source,{"path":"continuation/main64_scalar_identity_reuse_cold_v1/workflow-binding-v1/workflow-candidate.yml","blob_sha":"e57ebb87e3d7fde6374c54cc4459ab45886064f9","bytes":309476,"sha256":"092418588291187720945c45a83ccdae86b882b5acbcfd3e5514ed340d7c489b"}) &&
    same(R.activation,{commit:TARGET.head_sha,tree:O.activation_tree,event:"push",
      root_activation_release:FIXED.activationRelease,original_capture_only_contract:FIXED.captureCallerContract}) &&
    A.genuine_future_binding.target===null &&
    A.genuine_future_binding.registered_target===null &&
    A.genuine_future_binding.capture===null && A.genuine_future_binding.actual_entry===null &&
    A.genuine_future_binding.require_original_run_and_job_head_at_this_activation===true &&
    A.genuine_future_binding.existing_CLOSED_runs_not_rebound===true &&
    A.PS5_required_for_this_successor===false &&
    A.source_review_prerequisites_closed===true && A.fixed_finite_prerequisites_closed===true &&
    A.root_activation_check_count===24 &&
    Array.isArray(A.root_activation_checks) && A.root_activation_checks.length===24 &&
    A.root_activation_checks.every(row=>row.passed===true) &&
    A.native_qualification===false && A.numerical_qualification===false &&
    A.SOURCE600_passed===false && A.two_cold_passed===false &&
    A.production_SOURCE_qualification===false && A.formal_acceptance==="HOLD0/17",
    "exact released identity-reuse SOURCE and finite prerequisites; no current production success inferred");
  // Root must first publish and close the original capture-only invocation.
  // Then root must separately publish/review/release this exact saved-capture
  // consumer and durably reserve one consumption call. The original thirteen
  // capture keys and original combined entry/saver counters are not reused or
  // written here. This local guard is not a persistent ledger or a closure
  // publication check. Fresh completed run/job and intent gates are in wrapper.
  const factory=Function(programRaw+";return createMainThreadDiagnosticPreservation;")()(H);
  return await factory.readAndPreserve(IO,FIXED.preservationInput,capturePin,onSeal);
};
