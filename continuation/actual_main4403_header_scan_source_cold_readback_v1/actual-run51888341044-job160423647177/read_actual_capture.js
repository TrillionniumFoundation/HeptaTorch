"use strict";
return async function readFixedActualMain4403HeaderScanCapture(IO, H, capturePin) {
  const program = {"path":"continuation/main64_recovery_archive_provider_v1/collector-readback-v1/read_capture.js","blob_sha":"bb0b473898e3c9a1e69eff4add91527138218063","bytes":63998,"sha256":"5ffdc74f8f1327ed51410b8d0ff2e3e4fb5dfe29fcdcb616893a7025a66e0ebd"};
  const input = {"path":"continuation/actual_main4403_header_scan_source_cold_readback_v1/actual-run51888341044-job160423647177/input-pending-capture.json","blob_sha":"b0f1b2133c10d09c6e4221df9c04e06a8a7f89c8","bytes":36758,"sha256":"f7e371a97457e094d5fdc4fba52d2f96ca79d56887ca79885cdfe922eecde2f5"};
  const target = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51888341044,"run_attempt":1,"job_id":160423647177,"head_sha":"1efed4b529c00c40b242cc143365bba8a44beabd","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","capture_prefix":"continuation/actual_main4403_header_scan_source_cold_readback_v1/actual-run51888341044-job160423647177/capture/1efed4b529c00c40b242cc143365bba8a44beabd/160423647177/","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds"};
  const registeredPin = {"path":"continuation/actual_main4403_header_scan_source_cold_readback_v1/actual-run51888341044-job160423647177/registered-target.json","blob_sha":"f20fc102c4e1a6c239d7720e1690b6cf39d2a737","bytes":2644,"sha256":"209896a560706c21b3ad7db3e7ff850ca9212d37387253edc975b6c03d02d21c"};
  const sourceLocatorPin = {"path":"continuation/actual_main4403_header_scan_source_cold_readback_v1/actual-run51888341044-job160423647177/complete-source-locator.json","blob_sha":"7c99a37dd2ae395348430362526d196f68c33d66","bytes":5373,"sha256":"de58c88f4c8540b1cfa5ff8fee7545967216ae64ce308d9d448197055c8b42d3"};
  const externalSourcePeerPin = {"path":"continuation/main64_source_batch_header_scan_reuse_v1/peer-source33-static-review.json","blob_sha":"7f654800c8b1a4b83885fac7fd4402758b7e7405","bytes":195126,"sha256":"b7fb89759deff3d2c1482946ccb8c36098f6d7f44fad30ef25f36977144295b6"};
  const expectedActivation = {"commit":"1efed4b529c00c40b242cc143365bba8a44beabd","tree":"4115601601e7293e017f1a136e3d989ac3b600e6","event":"push","kind":"externally_published_direct_successor"};
  const codecPin = {"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
  const keys = ["blob_sha", "bytes", "sha256"];
  function need(ok, message) {
    if (!ok) throw Error("fixed-main4403-header-entry: " + message);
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
  const [raw,inputRaw,registeredRaw,codecRaw,locatorRaw]=await Promise.all([
    whole(program),whole(input),whole(registeredPin),whole(codecPin),whole(sourceLocatorPin)
  ]);
  const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  const parsedInput=codec.parseBody(inputRaw),parsedRegistered=codec.parseBody(registeredRaw);
  const parsedLocator=codec.parseBody(locatorRaw);
  need(parsedInput.unsafe_integer_lexemes.length===0 &&
       parsedRegistered.unsafe_integer_lexemes.length===0 &&
       parsedLocator.unsafe_integer_lexemes.length===0,
       "fixed numeric metadata has exact safe representation");
  const I=parsedInput.value,R=parsedRegistered.value,L=parsedLocator.value;
  need(I.schema==="heptatorch.fixed-main4403-archive-capture-readback.input.v1" &&
       I.binding_complete===true && I.capture===null && I.actual_execution_claimed===false &&
       same(I.reader,program) && same(I.target,target) &&
       same(I.registered_target,registeredPin) &&
       same(I.post_capture.strict_integer_codec,codecPin),"complete new bound archive reader input");
  need(R.schema==="heptatorch.actual-main4403-header-scan-source-cold-target.v1" &&
       R.status==="REGISTERED_REAL_TARGET_AWAITING_REVIEWED_READER_AND_COMPLETION" &&
       same(R.target,target) && R.capture_requests===0 && R.reader_invocations===0 &&
       same(R.limits,{maximum_original_log_requests:1,maximum_original_bound_entry_calls:1,
         on_lost_return:"CLOSED_NO_RETRY",completed_run_and_job_required:true}) &&
       R.all_original_prior_targets_remain_closed===true &&
       R.execution_or_qualification_claimed===false,
       "exact original observed external registration; queued status is historical, not a live gate");
  need(same(R.spec,I.capture_spec) &&
       same(R.spec,{run:target.run_id,job:target.job_id,head:target.head_sha,
         workflow_path:target.workflow_path,job_name:target.job_name,prefix:target.capture_prefix}),
       "complete six-field sole new capture specification");
  const A=I.activation_binding;
  need(A.schema==="heptatorch.fixed-main4403-header-scan-capture.observed-external-activation-binding.v1" &&
       same(R.workflow,I.workflow) && same(R.activation,expectedActivation) &&
       same(A.observed_activation,R.activation) &&
       A.head_sha===target.head_sha && A.tree_sha===expectedActivation.tree &&
       A.event==="push" && expectedActivation.commit===target.head_sha &&
       expectedActivation.kind==="externally_published_direct_successor" &&
       same(A.registered_target,registeredPin) &&
       same(A.complete_source_locator,sourceLocatorPin) &&
       same(A.external_source_static_peer,externalSourcePeerPin) &&
       A.external_source_static_status==="NO_DEFINITE_BLOCKER_IN_DIRECT_STATIC_SCOPE" &&
       A.external_source_review_is_not_runtime_qualification===true &&
       A.old_READY_or_root_release_fabricated===false &&
       ["root_release","materializer_cold_READY","workflow_READY","collector_READY"].every(
         key=>!Object.prototype.hasOwnProperty.call(A,key)) &&
       same(A.census_source.pin,I.inspected_interfaces.materializer_input) &&
       A.census_source.field==="final_census" &&
       same(I.expected_census,{functions:4403,blocks:44563,instructions:207897,units:64,external_calls:24137}) &&
       A.capture_available===false && A.reader_invocations===0 &&
       A.previous_actual_targets_not_rebound===true &&
       A.registration_is_historical_not_live_status===true &&
       A.capture_and_reader_root_exclusive===true && A.on_failure_or_lost_return==="CLOSED_NO_RETRY",
       "genuine external activation and actual source pins; no fabricated historical READY or release");
  need(L.schema==="heptatorch.header-scan-successor.complete-source-locator.v1" &&
       L.commit===target.head_sha && L.tree===expectedActivation.tree &&
       L.parent==="e28061fcc0d075a80fdf7b5c0fce6d2e65358bca" &&
       same(L.registered_target,registeredPin) && same(L.unchanged_reader,program) &&
       Array.isArray(L.sources) && L.sources.length===12 &&
       new Set(L.sources.map(pin=>pin.path)).size===12 &&
       same(L.sources,A.actual_source_pins) &&
       same(L.old_closed_input_source_only,I.preparation_sources.old_closed_input_source_only) &&
       same(L.old_closed_entry_source_only,I.preparation_sources.old_closed_entry_source_only) &&
       same(L.old_derivation_source_only,I.preparation_sources.old_derivation_source_only),
       "whole immutable locator binds all twelve observed external sources and source-only predecessor roles");
  for (const pin of [I.workflow,I.workflow_input,I.inspected_interfaces.Q,
      I.inspected_interfaces.Q_input,I.inspected_interfaces.outer,I.inspected_interfaces.preflight,
      I.inspected_interfaces.materializer,I.inspected_interfaces.materializer_input,
      I.batch.program,I.batch.input,A.header_finite_source.program]) {
    need(L.sources.some(row=>same(row,pin)),"complete actual external source descriptor "+pin.path);
  }
  need(A.header_finite_source.methods===10 && A.header_finite_source.complete_units===64 &&
       A.header_finite_source.actual_result===null &&
       I.batch.source_union_header_scan_reuse.actual_test_result_claimed===false &&
       I.batch.source_union_header_scan_reuse.actual_cache_hits_or_speedup_claimed===false,
       "HEADER finite-test declarations do not stand for whole actual test results or speedup");
  need(I.roles_contract.roles===536 && I.roles_contract.priorities===209 &&
       I.roles_contract.required_whole===25 && I.phases.length===16 &&
       I.budget.phase_count===16 && I.batch.stage_order.length===9 &&
       I.batch.seconds_each===600 && I.build_scope.tool_processes_per_build===65 &&
       I.build_scope.units===64 && I.original14_limits.objects===64 &&
       I.report_limits.per_emitted_original_file_bytes===2097152 &&
       I.report_limits.shared_emitted_console_bytes===2097152,
       "unchanged cold transport and original role/phase boundaries");
  const run=R.observed_metadata.run,job=R.observed_metadata.job;
  need(run.id===target.run_id && run.run_attempt===target.run_attempt &&
       run.head_sha===target.head_sha && run.path===target.workflow_path &&
       run.event==="push" && run.head_branch==="hia/continuation-20261215" &&
       job.id===target.job_id && job.head_sha===target.head_sha &&
       job.run_attempt===target.run_attempt && job.name===target.job_name &&
       target.ref==="refs/heads/"+run.head_branch,
       "complete available observed run/job metadata exactly binds the new target without invented fields");
  const create = Function(raw + ";return createArchiveMain4403Readback;")();
  const reader = create(H);
  // The reader verifies the exact new input and run/job/head/attempt.
  // Return the original whole-body accessors as well as the finite finding.
  // Root must durably register/close this one actual invocation before calling.
  // This entry contains no retry, Actions, log or artifact acquisition fallback.
  const result=await reader.read(IO,input,capturePin);
  result.finding.registered_target=registeredPin;
  result.finding.registered_capture_spec=I.capture_spec;
  result.finding.observed_external_source_locator=sourceLocatorPin;
  result.finding.external_source_static_peer=externalSourcePeerPin;
  result.finding.header_finite_source_contract=A.header_finite_source;
  result.finding.actual_entry_binding={
    original_registered_status_is_historical:true,exact_new_target_only:true,
    old_CLOSED_entry_called:false,source_control_8MiB_limit_imported:false,
    unchanged_archive_reader:true,archive_schema_not_old_physical5771:true,
    saved_reports_not_independent_STOPPED_read:true,root_owns_durable_once_control:true,
    observed_external_successor_only:true,no_fabricated_activation_READY:true,
    header_tests_require_whole_preflight_and_streams:true,
    preflight_extra_fields_not_summarized_by_unchanged_reader:true,
    no_cache_hit_speedup_or_SOURCE600_fit_inferred:true
  };
  return result;
}
