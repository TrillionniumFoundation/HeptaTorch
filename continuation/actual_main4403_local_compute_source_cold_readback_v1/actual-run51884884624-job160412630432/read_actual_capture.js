"use strict";
return async function readFixedActualMain4403LocalComputationCapture(IO, H, capturePin) {
  const program = {"path":"continuation/main64_recovery_archive_provider_v1/collector-readback-v1/read_capture.js","blob_sha":"bb0b473898e3c9a1e69eff4add91527138218063","bytes":63998,"sha256":"5ffdc74f8f1327ed51410b8d0ff2e3e4fb5dfe29fcdcb616893a7025a66e0ebd"};
  const input = {"path":"continuation/actual_main4403_local_compute_source_cold_readback_v1/actual-run51884884624-job160412630432/input-pending-capture.json","blob_sha":"10add7c90c0724fe663562d5e4a4c0f0608b9d32","bytes":34585,"sha256":"1dda4c439dd5bf6d1b7bd39b115e9c2fae7049082019541b1ec3d4bf4aed24e1"};
  const target = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51884884624,"run_attempt":1,"job_id":160412630432,"head_sha":"3f8544d65b88276fab4abdd1356b85eeaa947068","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","capture_prefix":"continuation/actual_main4403_local_compute_source_cold_readback_v1/actual-run51884884624-job160412630432/capture/3f8544d65b88276fab4abdd1356b85eeaa947068/160412630432/","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds"};
  const registeredPin = {"path":"continuation/actual_main4403_local_compute_source_cold_readback_v1/actual-run51884884624-job160412630432/registered-target.json","blob_sha":"d1e48ba6061321dc5bd0363e2afd69b4f2328dc5","bytes":21934,"sha256":"d97dbbfc5278f9405aa8f1d22a524f182224940ffc9e249e4a67b9749fb551d9"};
  const codecPin = {"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
  const keys = ["blob_sha", "bytes", "sha256"];
  function need(ok, message) {
    if (!ok) throw Error("fixed-main4403-entry: " + message);
  }
  need(capturePin && typeof capturePin.path === "string" &&
       capturePin.path === target.capture_prefix + "capture.json" &&
       /^[0-9a-f]{40}$/.test(capturePin.blob_sha) &&
       /^[0-9a-f]{64}$/.test(capturePin.sha256) &&
       Number.isSafeInteger(capturePin.bytes) && capturePin.bytes > 0,
       "a new root-supplied immutable completed capture pin is required before any read");
  need(IO && typeof IO.read === "function" && H && typeof H.identity === "function",
       "explicit complete immutable IO and identity helper");
  function same(a,b) {
    if (typeof a !== typeof b) return false;
    if (Object.is(a,b)) return true;
    if (a === null || b === null || typeof a !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((k,n)=>k===bk[n] && same(a[k],b[k]));
  }
  async function whole(pin) {
    const body=await IO.read(pin);
    need(typeof body==="string" &&
      keys.every(key=>H.identity(body)[key]===pin[key]),"complete immutable "+pin.path);
    return body;
  }
  const [raw,inputRaw,registeredRaw,codecRaw]=await Promise.all([
    whole(program),whole(input),whole(registeredPin),whole(codecPin)
  ]);
  const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  const parsedInput=codec.parseBody(inputRaw),parsedRegistered=codec.parseBody(registeredRaw);
  need(parsedInput.unsafe_integer_lexemes.length===0 &&
       parsedRegistered.unsafe_integer_lexemes.length===0,
       "fixed numeric metadata has exact safe representation");
  const I=parsedInput.value,R=parsedRegistered.value;
  need(I.schema==="heptatorch.fixed-main4403-archive-capture-readback.input.v1" &&
       I.binding_complete===true && I.capture===null && I.actual_execution_claimed===false &&
       same(I.reader,program) && same(I.target,target) &&
       same(I.registered_target,registeredPin) &&
       same(I.post_capture.strict_integer_codec,codecPin),"complete new bound archive reader input");
  need(R.schema==="heptatorch.actual-main4403-local-computation-source-cold-target.v1" &&
       R.status==="REGISTERED_REAL_TARGET" && same(R.target,target) &&
       R.capture_requests===0 && R.actual_reader_invocations===0 &&
       R.maximum_log_GETs===1 && R.maximum_original_reader_invocations===1 &&
       R.actual_SOURCE_or_native_qualification===false &&
       R.formal_acceptance_status==="HOLD0/17" &&
       R.previous_actual_targets_not_rebound===true &&
       R.capture_and_reader_root_exclusive===true &&
       R.on_failure_or_lost_return==="CLOSED_NO_RETRY",
       "original exact archive registration before capture; not a live queued-status requirement");
  need(same(R.spec,I.capture_spec) &&
       same(R.spec,{run:target.run_id,job:target.job_id,head:target.head_sha,
         workflow_path:target.workflow_path,job_name:target.job_name,prefix:target.capture_prefix}),
       "complete six-field sole new capture specification");
  const A=I.activation_binding;
  need(A.schema==="heptatorch.fixed-main4403-archive-capture.activation-binding.v1" &&
       same(R.workflow,I.workflow) &&
       same(R.materializer_cold_READY,A.materializer_cold_READY) &&
       same(R.workflow_READY,A.workflow_READY) && same(R.collector_READY,A.collector_READY) &&
       same(R.release,A.root_release) && same(R.root_reviews,A.root_reviews) &&
       same(R.independent_peers,A.independent_peers) &&
       same(R.activation_publication,A.activation_publication) &&
       R.activation_publication.commit===target.head_sha &&
       R.activation_publication.tree===A.tree_sha && A.head_sha===target.head_sha &&
       same(A.registered_target,registeredPin) && A.event==="push" &&
       same(A.census_source.pin,I.inspected_interfaces.materializer_input) &&
       A.census_source.field==="final_census" &&
       same(I.expected_census,{functions:4403,blocks:44563,instructions:207897,units:64,external_calls:24137}) &&
       A.capture_available===false && A.reader_invocations===0 &&
       A.previous_actual_targets_not_rebound===true &&
       A.registration_is_historical_not_live_status===true &&
       A.capture_and_reader_root_exclusive===true && A.on_failure_or_lost_return==="CLOSED_NO_RETRY",
       "registered exact archive activation and real READY fields; unchanged reader checks all current SOURCE and archive authorities");
  need(I.roles_contract.roles===536 && I.roles_contract.priorities===209 &&
       I.roles_contract.required_whole===25 && I.phases.length===16 &&
       I.budget.phase_count===16 && I.batch.stage_order.length===9 &&
       I.batch.seconds_each===600 && I.build_scope.tool_processes_per_build===65 &&
       I.build_scope.units===64 && I.original14_limits.objects===64 &&
       I.report_limits.per_emitted_original_file_bytes===2097152 &&
       I.report_limits.shared_emitted_console_bytes===2097152,
       "unchanged cold transport and original role/phase boundaries");
  const run=R.observed_run_metadata,job=R.observed_job_metadata;
  need(run.id===target.run_id && run.run_attempt===target.run_attempt &&
       run.head_sha===target.head_sha && run.path===target.workflow_path &&
       run.name===target.workflow_name && run.event==="push" &&
       run.head_branch==="hia/continuation-20261215" &&
       job.id===target.job_id && job.run_id===target.run_id &&
       job.head_sha===target.head_sha && job.run_attempt===target.run_attempt &&
       job.name===target.job_name && job.workflow_name===target.workflow_name &&
       job.head_branch==="hia/continuation-20261215",
       "complete saved run and job metadata match this exact new target");
  const create = Function(raw + ";return createArchiveMain4403Readback;")();
  const reader = create(H);
  // The reader verifies the exact new input and run/job/head/attempt.
  // Return the original whole-body accessors as well as the finite finding.
  // Root must durably register/close this one actual invocation before calling.
  // This entry contains no retry, Actions, log or artifact acquisition fallback.
  const result=await reader.read(IO,input,capturePin);
  result.finding.registered_target=registeredPin;
  result.finding.registered_capture_spec=I.capture_spec;
  result.finding.actual_entry_binding={
    original_registered_status_is_historical:true,exact_new_target_only:true,
    old_CLOSED_entry_called:false,source_control_8MiB_limit_imported:false,
    unchanged_archive_reader:true,archive_schema_not_old_physical5771:true,
    saved_reports_not_independent_STOPPED_read:true,root_owns_durable_once_control:true
  };
  return result;
}
