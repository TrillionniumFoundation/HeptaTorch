"use strict";
return async function readFixedActualMain4403StdoutSummaryCapture(IO, H, capturePin) {
  const program = {"path":"continuation/actual_main4403_nll_stdout_summary_readback_v1/read_capture.js","blob_sha":"820acc69368f13a1e9a07bca4396419859fa35b0","bytes":35837,"sha256":"33e4db3b42354b6ae4c9e7b05c0dc7bac0a29ee14c0b1dfee1ecbeb5dc12e016"};
  const input = {"path":"continuation/actual_main4403_nll_stdout_summary_readback_v1/actual-run51866652503-job160353863986/input-pending-capture.json","blob_sha":"e3c46488306dae30b963e1f9fe264041910fe2d5","bytes":22240,"sha256":"e3207b509e035125163fe584e5d1bd203ccd15d0327e78c38a7d2a11dae3d1c9"};
  const target = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51866652503,"run_attempt":1,"job_id":160353863986,"head_sha":"7eab8c9b4137a0e13903ef9f2d36b0f47a3737c6","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","capture_prefix":"continuation/actual_main4403_nll_stdout_summary_readback_v1/actual-run51866652503-job160353863986/capture/7eab8c9b4137a0e13903ef9f2d36b0f47a3737c6/160353863986/","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds"};
  const registeredPin = {"path":"continuation/actual_main4403_nll_stdout_summary_readback_v1/actual-run51866652503-job160353863986/registered-target.json","blob_sha":"a8b1e9550aa23774c420c9de8286485b04e568f9","bytes":21904,"sha256":"c371077cbc71b5ecc014cfbbf235929feefa5df8ee836459011d16ab875e1ff6"};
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
  const registryTarget={...target}; delete registryTarget.workflow_name;
  need(I.schema==="heptatorch.fixed-main4403-capture-readback.input.v1" &&
       I.binding_complete===true && I.capture===null && I.actual_execution_claimed===false &&
       same(I.reader,program) && same(I.target,target) &&
       same(I.registered_target,registeredPin) &&
       same(I.post_capture.strict_integer_codec,codecPin),"complete new bound reader input");
  need(R.schema==="heptatorch.actual-main4403-nll-stdout-summary-target.v1" &&
       R.status==="REGISTERED_REAL_QUEUED_TARGET" &&
       same(R.target,registryTarget) && R.capture_requests===0 &&
       R.actual_reader_invocations===0 && R.actual_native_qualification===false &&
       R.formal_acceptance_status==="HOLD0/17" &&
       R.run_attempt===target.run_attempt && R.event==="push" &&
       R.workflow_name===target.workflow_name &&
       same(R.original_targets_unchanged,I.activation_binding.original_targets_unchanged),
       "original exact registration before capture; not a live queued-status requirement");
  need(same(R.spec,I.capture_spec) &&
       same(R.spec,{run:target.run_id,job:target.job_id,head:target.head_sha,
         workflow_path:target.workflow_path,job_name:target.job_name,prefix:target.capture_prefix}),
       "complete six-field sole new capture specification");
  const A=I.activation_binding;
  need(same(R.workflow,I.workflow) &&
       same(R.production_READY,I.source_authorities.ready) &&
       same(R.production_READY,A.production_READY) && same(R.workflow_READY,A.workflow_READY) &&
       same(R.release,A.root_release) && same(R.root_review,A.root_review) &&
       same(R.activation_publication,A.activation_publication) &&
       R.activation_publication.commit===target.head_sha &&
       R.activation_publication.tree===A.tree_sha && A.head_sha===target.head_sha &&
       same(A.registered_target,registeredPin) && A.event==="push" &&
       same(R.independent_peer,A.independent_peer) &&
       R.finite_tests_status==="NOT_RUN_QUEUED" &&
       A.finite_tests_status_at_binding===R.finite_tests_status &&
       A.capture_available===false && A.reader_invocations===0 &&
       A.previous4400_target_not_rebound===true && A.previous4403_target_not_rebound===true &&
       A.previous_projection_reuse_target_not_rebound===true,
       "registered exact activation and source/workflow READY; unchanged reader checks every fixed W/ABI/profile/census authority");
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
  const create = Function(raw + ";return createFixedMain4403Readback;")();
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
    old_CLOSED_entry_called:false,source_control_8MiB_limit_imported:false
  };
  return result;
}
