"use strict";
const FIXED = {"program":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/read_and_preserve.js","blob_sha":"1913f4de42aa96885c37a26010692ae1afced732","bytes":16071,"sha256":"dae6b9de92377320a4ee6ffc04671137be7c0bbe98555a374f5264eafda057ec"},"preservationInput":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/preservation-input.json","blob_sha":"6771a76846f7e351166e8c39fecda9d630aa14c3","bytes":4396,"sha256":"c71dcc164b2b80e424a0d6cc24e77b60e64ac00562ff5d93f20c4b10222cf280"},"readerInput":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/input-pending-capture.json","blob_sha":"0226fe3565e564c634382f1e7c7610caa195e65b","bytes":49511,"sha256":"6a15b7d0acb0972858d634e2518b0c9b0054ffb05eead762843587c009005ba3"},"registered":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/registered-target.json","blob_sha":"61cd46fb980f793d6430521563f862fd231695d6","bytes":23278,"sha256":"f38fa1b72765f480d5983c0b6cc4d3fef06d810b92a678e4fbfd529b902649b9"},"observation":{"path":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/root-activation-metadata-observation.json","blob_sha":"aac0fdf7c6ed0914db856c911741903fa236b2c1","bytes":20398,"sha256":"defc1b5476919a154d798da5019d3320145f52109b50f663681af872d9ec8d45"},"activationRelease":{"path":"continuation/main64_scalar_frontend_cold_v1/root-canonical-activation-v1/root-activation-release.json","blob_sha":"ac9efb642628afc0af2d96c1339eddd28734cb52","bytes":11283,"sha256":"c613978ad2570496066b7f0ecf64df77ec09b265468e9dd78a51fdb5396c3991"},"codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"workflow":{"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"4517af780cd21df793c8e80fa0b8e967c6e00ae4","bytes":307418,"sha256":"5ce20db11276ad55cd46a67c36dea4425af47e74e0f3a5ac85b8cb44ab1dc832"},"sourceHANDOFF":{"path":"continuation/main64_scalar_frontend_cold_v1/HANDOFF.json","blob_sha":"8dc11a7e90b14d7eebf4e6cde9a2a5a6ce41e4fe","bytes":30992,"sha256":"d67d99afcd9d66fdab06cf06e50a548af56e3bb683eaa535b38efae77eda0e3a"},"noCacheIO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"}};
const TARGET = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51944837061,"run_attempt":1,"job_id":160603345579,"head_sha":"cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/capture/cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f/160603345579/"};
const SPEC = {"run":51944837061,"job":160603345579,"head":"cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_scalar_frontend_cold_v1/actual-run51944837061-job160603345579/capture/cd6e63cdfc7c0be4e16fd76a1aa898ab4389b46f/160603345579/"};
let attempted = false;
return async function readAndPreserveFixedMain4403DiagnosticCapture(IO,H,capturePin,onSeal) {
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
  const [programRaw,bindingRaw,registryRaw,observationRaw,releaseRaw,codecRaw]=await Promise.all([
    whole(FIXED.program),whole(FIXED.preservationInput),whole(FIXED.registered),
    whole(FIXED.observation),whole(FIXED.activationRelease),whole(FIXED.codec)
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
  need(B.schema==="heptatorch.main-thread-diagnostic.reader-preservation-binding.v1" &&
    B.state==="BOUND_AWAITING_CAPTURE_ROOT_ONLY" && B.binding_complete===true &&
    B.capture===null && B.actual_execution_claimed===false &&
    same(B.program,FIXED.program) && same(B.reader_input,FIXED.readerInput) &&
    same(B.registered_target,FIXED.registered) && same(B.target,TARGET) &&
    same(B.capture_spec,SPEC), "whole fixed new preservation binding");
  need(R.schema==="heptatorch.actual-main4403-main-thread-diagnostic-target.v1" &&
    R.status==="REGISTERED_REAL_TARGET_AWAITING_REVIEWED_ENTRY_AND_COMPLETION" &&
    same(R.target,TARGET) && same(R.spec,SPEC) &&
    same(R.metadata_observation,FIXED.observation) &&
    same(R.fixed_reader,B.reader) && same(R.fixed_reader_template,B.reader_input_template) &&
    same(R.preservation_program,FIXED.program) && R.preservation_input_template===null &&
    same(R.complete_preparation,B.binding_plan) &&
    R.capture_requests===0 && R.reader_invocations===0 &&
    same(R.limits,{maximum_original_log_requests:1,maximum_original_bound_entry_calls:1,
      on_lost_return:"CLOSED_NO_RETRY",completed_run_and_job_required:true}) &&
    R.registered_status_is_historical_not_actual_completion===true &&
    R.all_original_prior_targets_remain_closed===true &&
    R.actual_read_publication_peer_and_release_required===true &&
    R.execution_or_qualification_claimed===false,
    "genuine historical target registry and one new root-controlled invocation");
  need(O.schema==="heptatorch.root-scalar-cold-activation-metadata-observation.v1" &&
    O.source_kind==="complete parsed GitHub run and jobs API metadata" &&
    same(O.target,TARGET) && same(O.spec,SPEC) &&
    same(O.activation_release,FIXED.activationRelease) &&
    same(O.canonical_source,FIXED.workflow) && same(R.workflow,FIXED.workflow) &&
    same(R.observed_metadata,{run:O.run_response,jobs:O.jobs_response,job:O.selected_job}) &&
    same(R.original_metadata_source_endpoints,O.source_urls) &&
    R.metadata_representation==="Complete parsed GitHub API objects for target registration, not claimed to preserve raw original API serialization." &&
    O.original_log_GETs===0 && O.bound_entry_calls===0 &&
    O.actual_qualification_claimed===false && O.original_API_raw_bytes_not_reconstructed===true,
    "complete root scalar run/jobs observation; no reconstructed original API serialization");
  const run=O.run_response,job=O.selected_job;
  need(run.id===TARGET.run_id && run.run_attempt===TARGET.run_attempt &&
    run.head_sha===TARGET.head_sha && run.path===TARGET.workflow_path &&
    run.name===TARGET.workflow_name && run.head_branch==="hia/continuation-20261215" &&
    run.event==="push" && job.id===TARGET.job_id && job.run_id===TARGET.run_id &&
    job.run_attempt===TARGET.run_attempt && job.head_sha===TARGET.head_sha &&
    job.name===TARGET.job_name && job.workflow_name===TARGET.workflow_name &&
    Array.isArray(O.jobs_response.jobs) && O.jobs_response.total_count===O.jobs_response.jobs.length &&
    O.jobs_response.jobs.filter(row=>row.id===TARGET.job_id).length===1 &&
    same(O.jobs_response.jobs.find(row=>row.id===TARGET.job_id),job),
    "exact target ten fields and unique job projection from complete parsed jobs object");
  need(A.schema==="heptatorch.root-scalar-cold-canonical-activation-release.v1" &&
    A.status==="APPROVE_EXACT_CANONICAL_ACTIVATION_AFTER_COMPLETED_PREREQUISITES" &&
    A.branch==="hia/continuation-20261215" && A.root_solo_ref_writer===true &&
    same(A.canonical_after,FIXED.workflow) && same(A.HANDOFF,FIXED.sourceHANDOFF) &&
    same(A.contract,{"path":"continuation/main64_scalar_frontend_cold_v1/contract.json","blob_sha":"2fc3e46e1126ecbd61aa946900702723624463d9","bytes":102413,"sha256":"4252da13a4f3dc2bf61e91e7d94a27330bfd6afd469de87aa10105cee4a8f3c6"}) &&
    same(A.root_prerequisite_review,{"path":"continuation/main64_scalar_frontend_cold_v1/root-canonical-activation-v1/root-prerequisite-review.json","blob_sha":"d839c55857444364566df360ae8683fa64bbf24c","bytes":9499,"sha256":"8056467e551ef4599b48c767c362dc39774a6ca3a39a0094872fe24c41dfdd4e"}) &&
    same(A.path_lease,{"path":"continuation/main64_scalar_frontend_cold_v1/root-canonical-activation-v1/root-source-lease.json","blob_sha":"d900102a839364d22c0713ccba9e304e3302ad3b","bytes":464076,"sha256":"e8671044753add754ba2da48694568bad1afd5cfedc2a113887278f528b72c9d"}) &&
    same(A.accepted_C4_admission,{"path":"continuation/main64_int_scalar_admission_v1/collector-ge-boundary-source-v1/root-corrected-original-admission-review.json","blob_sha":"182c7be06c6c6a6d8c4a1127cc58081184eb0c0c","bytes":17003,"sha256":"152436144b4fc809a785b4371678a1d1f45f4805d6eab22ae023c54993771b47"}) &&
    same(A.CALL_finite_original_summary,{"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/root-once-v1/root-post-save-summary.json","blob_sha":"fb05dc7da3855840f8a3439f0c7f05f70506c381","bytes":9174,"sha256":"8d1b8e0b231caa3812fc1bdf69aac492fa1d18f268fc141fcdfd024c59a21d0a"}) &&
    A.C4_original_entry_state_preserved==="CLOSED_FAILURE_OR_INCOMPLETE_NO_REPLAY" &&
    A.canonical_mutation_authorized===true && A.canonical_file_count===1 &&
    same(A.execution_sources.Reader,B.reader) &&
    same(A.execution_sources.CollectorInput,B.reader_input_template) &&
    same(A.execution_sources.FutureBinding,B.binding_plan) &&
    same(A.execution_sources.W,R.workflow_input) &&
    same(A.canonical_candidate_source,{"path":"continuation/main64_scalar_frontend_cold_v1/workflow-binding-v1/workflow-candidate.yml","blob_sha":"4517af780cd21df793c8e80fa0b8e967c6e00ae4","bytes":307418,"sha256":"5ce20db11276ad55cd46a67c36dea4425af47e74e0f3a5ac85b8cb44ab1dc832"}) &&
    O.activation_publication.commit===TARGET.head_sha &&
    O.activation_publication.parent===A.head_before &&
    Array.isArray(O.activation_publication.additional_parents) &&
    O.activation_publication.additional_parents.length===0 &&
    O.activation_publication.tree===run.head_commit.tree_id &&
    same(R.activation.root_activation_release,FIXED.activationRelease) &&
    R.activation.commit===TARGET.head_sha && R.activation.event==="push" &&
    R.activation.tree===run.head_commit.tree_id &&
    A.genuine_future_binding.reader_source_preserved===true &&
    A.genuine_future_binding.existing_CLOSED_runs_not_rebound===true &&
    same(A.result_claims,{new_SOURCE_or_cold_PASS:false,native:false,numerical:false,
      full_PyTorch:false,formal_acceptance:"HOLD0/17"}),
    "true scalar SOURCE activation and accepted finite prerequisites; no current SOURCE or cold success inferred");
  // Root must separately publish/review/release this exact new entry and
  // durably reserve its one call. This local guard is not a persistent ledger.
  // Fresh completed run/job and original capture-intent gates are in wrapper.
  const factory=Function(programRaw+";return createMainThreadDiagnosticPreservation;")()(H);
  return await factory.readAndPreserve(IO,FIXED.preservationInput,capturePin,onSeal);
};
