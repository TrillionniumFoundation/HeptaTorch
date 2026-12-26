"use strict";
const FIXED = {"program":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/collector-readback-v1/read_and_preserve.js","blob_sha":"dab11a7d8f7d67d5614172a287f9d23b8e39d6e5","bytes":15786,"sha256":"f3207ed85bf21fd52434bc80c779f2dbe06b6b77bc5a5bab429a67a49f6ece1a"},"preservationInput":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/preservation-input.json","blob_sha":"8d1c816f75d9944a0882131de02ac92112524c06","bytes":4560,"sha256":"d968f645fd8828ed646681b556aaf91e9778fb1602e31eb18e6f568522ea8a89"},"readerInput":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/input-pending-capture.json","blob_sha":"905c6d7466913c5b20272cb0f7fa3b54681134e9","bytes":40960,"sha256":"86145552b02f8831b549eb447c9c68e7336379d166ea73b58d6bdb7b5f47c815"},"registered":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/registered-target.json","blob_sha":"cffe0b7d4c55d390717299299c23deeeeaf51473","bytes":23725,"sha256":"9d13ec61734bedfefe95a51b72782df65c8c9226fc0c9f189dd62315759ca5d5"},"observation":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/metadata-observation.json","blob_sha":"03cb66649f2a716b8f1e1c8e57e07c3a831cadf5","bytes":20452,"sha256":"7bca43694253133d10803d519c97816dbdf8de0a85fe84f146748f077ff1c8c4"},"activationRelease":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/root-production-activation-release.json","blob_sha":"6fc917be8f7dcecdc115d0f0b3317fce349b1225","bytes":7941,"sha256":"3f5c74fa0c97f0dce95785d3031bffbc0687191ae069c2a3d38b0756eab45a37"},"codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"workflow":{"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"30bbf8dbf0829bfceb825581b9b8a3f40a11a74f","bytes":300018,"sha256":"b9b81a2a458291df547f6fef62468d142ed6e69225ceefd14f28c46dae208cbb"},"sourceHANDOFF":{"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/HANDOFF.json","blob_sha":"998e43da2f23ec007aa43913324a3c5b4442d3bf","bytes":29824,"sha256":"e87d78403341de87ed4ad55e7193906c1230915d3f49056087c5c9573fd6a808"}};
const TARGET = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51903631958,"run_attempt":1,"job_id":160472624066,"head_sha":"e913639af70d2adc07fe858d303ed75d68acc874","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds","capture_prefix":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/capture/e913639af70d2adc07fe858d303ed75d68acc874/160472624066/"};
const SPEC = {"run":51903631958,"job":160472624066,"head":"e913639af70d2adc07fe858d303ed75d68acc874","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","prefix":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/actual-run51903631958-job160472624066/capture/e913639af70d2adc07fe858d303ed75d68acc874/160472624066/"};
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
    H && typeof H.identity==="function" && typeof onSeal==="function",
    "explicit complete immutable IO and per-pin awaited durable journal");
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
    R.capture_requests===0 && R.reader_invocations===0 &&
    same(R.limits,{maximum_original_log_requests:1,maximum_original_bound_entry_calls:1,
      on_lost_return:"CLOSED_NO_RETRY",completed_run_and_job_required:true}) &&
    R.registered_status_is_historical_not_actual_completion===true &&
    R.all_original_prior_targets_remain_closed===true &&
    R.actual_read_publication_peer_and_release_required===true &&
    R.execution_or_qualification_claimed===false,
    "genuine historical target registry and one new root-controlled invocation");
  need(O.schema==="heptatorch.main-thread-diagnostic.actual-metadata-observation.v1" &&
    O.status==="REAL_NEW_TARGET_OBSERVED" && same(O.target,TARGET) && same(O.spec,SPEC) &&
    O.activation_commit===TARGET.head_sha && same(O.activation_release,FIXED.activationRelease) &&
    same(O.canonical,FIXED.workflow) && same(R.workflow,FIXED.workflow) &&
    same(R.observed_metadata,{run:O.run_metadata,jobs:O.jobs_metadata,job:O.job_metadata}) &&
    R.metadata_representation===O.metadata_representation &&
    O.maximum_original_log_GETs===1 && O.maximum_original_entry_calls===1 &&
    O.actual_log_GETs===0 && O.actual_entry_calls===0 &&
    O.on_lost_return==="CLOSED_NO_RETRY" && O.qualification_claimed===false,
    "complete saved parsed run/jobs observation; no invented original API serialization");
  const run=O.run_metadata,job=O.job_metadata;
  need(run.id===TARGET.run_id && run.run_attempt===TARGET.run_attempt &&
    run.head_sha===TARGET.head_sha && run.path===TARGET.workflow_path &&
    run.name===TARGET.workflow_name && run.head_branch==="hia/continuation-20261215" &&
    run.event==="push" && job.id===TARGET.job_id && job.run_id===TARGET.run_id &&
    job.run_attempt===TARGET.run_attempt && job.head_sha===TARGET.head_sha &&
    job.name===TARGET.job_name && job.workflow_name===TARGET.workflow_name &&
    Array.isArray(O.jobs_metadata.jobs) &&
    O.jobs_metadata.jobs.filter(row=>row.id===TARGET.job_id).length===1 &&
    same(O.jobs_metadata.jobs.find(row=>row.id===TARGET.job_id),job),
    "exact target ten fields and unique job projection from complete original jobs object");
  need(A.schema==="heptatorch.main-thread-diagnostic.root-production-activation-release.v1" &&
    A.status==="READY_FOR_EXACT_CANONICAL_SOURCE_DIAGNOSTIC_ACTIVATION" &&
    A.branch==="hia/continuation-20261215" &&
    same(A.canonical_after,FIXED.workflow) && same(A.source.HANDOFF,FIXED.sourceHANDOFF) &&
    ["actual_diagnostic15_PASS","complete_source_root_review","independent_integration_review",
      "complete_saved_finite_peer","fresh_placement_lease"].every(key=>A.preconditions[key]===true) &&
    same(R.activation.root_activation_release,FIXED.activationRelease) &&
    R.activation.commit===TARGET.head_sha && R.activation.event==="push" &&
    R.activation.tree===run.head_commit.tree_id,
    "true production activation source release; no SOURCE or native success inferred");
  // Root must separately publish/review/release this exact new entry and
  // durably reserve its one call. This local guard is not a persistent ledger.
  // Fresh completed run/job and original capture-intent gates are in wrapper.
  const factory=Function(programRaw+";return createMainThreadDiagnosticPreservation;")()(H);
  return await factory.readAndPreserve(IO,FIXED.preservationInput,capturePin,onSeal);
};
